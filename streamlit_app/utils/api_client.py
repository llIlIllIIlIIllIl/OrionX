"""
API 客户端工具
API Client for Streamlit Frontend
"""

import requests
import time
from typing import Dict, Any, Optional, List
from loguru import logger
import yaml
from pathlib import Path


class APIClient:
    """OrionX API 客户端"""
    
    def __init__(self, base_url: Optional[str] = None):
        """
        初始化 API 客户端
        
        Args:
            base_url: API 基础 URL，如果为 None 则从配置读取
        """
        if base_url is None:
            # 从配置文件读取
            config_path = Path(__file__).parent.parent.parent / "config" / "config.yaml"
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
                base_url = config.get('frontend', {}).get('streamlit', {}).get('api_base_url', 'http://localhost:8000/api/v1')
        
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        # 禁用从环境变量继承代理，避免本机代理拦截导致 127.0.0.1:xxxx 超时
        self.session.trust_env = False
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
    
    def _request(
        self,
        method: str,
        endpoint: str,
        **kwargs
    ) -> Dict[str, Any]:
        """
        发送 HTTP 请求
        
        Args:
            method: HTTP 方法
            endpoint: API 端点
            **kwargs: requests 参数
        
        Returns:
            响应数据
        """
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        
        # 轻量重试：针对后端冷启动/瞬时 5xx
        last_exc: Optional[Exception] = None
        # 支持可配置超时，默认10秒；允许较长任务覆盖
        request_timeout: float = float(kwargs.pop('timeout', 10))
        for attempt in range(5):
            try:
                response = self.session.request(
                    method, url, timeout=request_timeout, proxies={"http": None, "https": None}, **kwargs
                )
                response.raise_for_status()
                return response.json()
            except requests.exceptions.HTTPError as e:
                status = e.response.status_code if e.response is not None else None
                logger.error(f"HTTP错误: {e}")
                # 对 502/503/504/429 做指数退避重试
                if status in (429, 502, 503, 504) and attempt < 4:
                    time.sleep(0.5 * (2 ** attempt))
                    continue
                if e.response is not None:
                    try:
                        error_data = e.response.json()
                        # 统一提取 message/detail
                        detail = error_data.get('message') or error_data.get('detail') or str(e)
                        # 针对常见状态码分流文案
                        if status == 400:
                            raise Exception(f"请求无效(400): {detail}")
                        if status == 401:
                            raise Exception(f"未授权(401): {detail}")
                        if status == 403:
                            raise Exception(f"禁止访问(403): {detail}")
                        if status == 404:
                            raise Exception(f"未找到(404): {detail}")
                        if status == 409:
                            raise Exception(f"资源冲突(409): {detail}")
                        if status == 422:
                            raise Exception(f"验证失败(422): {detail}")
                        if status == 429:
                            raise Exception(f"请求过多(429): 请稍后再试")
                        if status and 500 <= status < 600:
                            raise Exception(f"服务器错误({status}): {detail}")
                        raise Exception(detail)
                    except Exception:
                        raise Exception(str(e))
                raise
            except Exception as e:
                last_exc = e
                # 连接/超时错误做指数退避重试
                if attempt < 4:
                    time.sleep(0.5 * (2 ** attempt))
                    continue
                logger.error(f"请求失败: {e}")
                raise
        # 理论到不了这里，保险返回
        if last_exc:
            raise last_exc
        raise Exception("请求失败")
    
    # ============================================================================
    # OFAC API
    # ============================================================================
    
    def download_ofac_data(
        self,
        data_type: str,
        validate: bool = True,
        auto_load: bool = True,
        timeout: float = 60.0
    ) -> Dict[str, Any]:
        """下载 OFAC 数据"""
        return self._request(
            'POST',
            '/ofac/download',
            json={
                'data_type': data_type,
                'validate': validate,
                'auto_load': auto_load
            },
            timeout=timeout
        )
    
    def get_download_history(
        self, 
        page: int = 1, 
        limit: int = 20
    ) -> Dict[str, Any]:
        """获取下载历史"""
        return self._request(
            'GET',
            '/ofac/downloads',
            params={'page': page, 'limit': limit}
        )

    def get_overview(
        self,
        page: int = 1,
        limit: int = 20,
        keyword: Optional[str] = None,
        sdn_type: Optional[str] = None,
        program: Optional[str] = None,
        country: Optional[str] = None,
    ) -> Dict[str, Any]:
        """获取 ofac_sdn_overview 视图数据"""
        params: Dict[str, Any] = {'page': page, 'limit': limit}
        if keyword:
            params['keyword'] = keyword
        if sdn_type:
            params['sdn_type'] = sdn_type
        if program:
            params['program'] = program
        if country:
            params['country'] = country
        return self._request('GET', '/ofac/overview', params=params)

    def run_ofac_import(self) -> Dict[str, Any]:
        """触发后端导入工作流"""
        return self._request('POST', '/ofac/import/run')
    
    def validate_ofac_data(
        self, 
        file_path: str, 
        validation_type: str = 'both'
    ) -> Dict[str, Any]:
        """验证 OFAC 数据"""
        return self._request(
            'POST',
            '/ofac/validate',
            json={
                'file_path': file_path,
                'validation_type': validation_type
            }
        )
    
    def ingest_ofac_data(
        self, 
        file_path: str, 
        clear_existing: bool = False
    ) -> Dict[str, Any]:
        """解析并入库 OFAC 数据"""
        return self._request(
            'POST',
            '/ofac/ingest',
            json={
                'file_path': file_path,
                'clear_existing': clear_existing
            }
        )
    
    # ============================================================================
    # 筛查 API
    # ============================================================================
    
    def perform_screening(
        self,
        customer: Dict[str, Any],
        screening_config: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """执行筛查"""
        payload = {'customer': customer}
        if screening_config:
            payload['screening_config'] = screening_config
        
        return self._request(
            'POST',
            '/screening/check',
            json=payload
        )
    
    def batch_screening(
        self,
        customers: List[Dict[str, Any]],
        screening_config: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """批量筛查"""
        payload = {'customers': customers}
        if screening_config:
            payload['screening_config'] = screening_config
        
        return self._request(
            'POST',
            '/screening/batch',
            json=payload
        )
    
    def get_screening_history(
        self,
        page: int = 1,
        limit: int = 20,
        risk_level: Optional[str] = None
    ) -> Dict[str, Any]:
        """获取筛查历史"""
        params = {'page': page, 'limit': limit}
        if risk_level:
            params['risk_level'] = risk_level
        
        return self._request(
            'GET',
            '/screening/history',
            params=params
        )
    
    # ============================================================================
    # SDN API
    # ============================================================================
    
    def get_sdn_entries(
        self,
        page: int = 1,
        limit: int = 20,
        search: Optional[str] = None,
        sdn_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """获取 SDN 条目列表"""
        params = {'page': page, 'limit': limit}
        if search:
            params['search'] = search
        if sdn_type:
            params['type'] = sdn_type
        
        return self._request(
            'GET',
            '/sdn/entries',
            params=params
        )
    
    def get_sdn_detail(self, uid: int) -> Dict[str, Any]:
        """获取 SDN 详情"""
        return self._request(
            'GET',
            f'/sdn/entries/{uid}'
        )
    
    # ============================================================================
    # Parties 搜索 API
    # ============================================================================
    
    def search_parties(
        self,
        query: str,
        data_source: Optional[str] = None,
        list_type: Optional[str] = None,
        party_type: Optional[str] = None,
        limit: int = 20,
        offset: int = 0
    ) -> Dict[str, Any]:
        """
        全文搜索 Parties
        
        Args:
            query: 搜索关键词
            data_source: 数据源过滤 (SDN_ENHANCED/SDN_ADVANCED/CONSOLIDATED)
            list_type: 列表类型过滤 (SDN/CONSOLIDATED)
            party_type: 实体类型过滤 (individual/entity/vessel)
            limit: 返回结果数量
            offset: 结果偏移量
        
        Returns:
            搜索结果
        """
        payload = {
            'query': query,
            'limit': limit,
            'offset': offset
        }
        
        if data_source:
            payload['data_source'] = data_source
        if list_type:
            payload['list_type'] = list_type
        if party_type:
            payload['party_type'] = party_type
        
        return self._request(
            'POST',
            '/ofac/parties/search',
            json=payload
        )
    
    def get_party_detail(self, party_id: int) -> Dict[str, Any]:
        """
        获取 Party 详情
        
        Args:
            party_id: Party ID
        
        Returns:
            详情数据（包括基本信息、地点、证件、关系等）
        """
        return self._request(
            'GET',
            f'/ofac/parties/{party_id}'
        )
    
    # ============================================================================
    # 系统 API
    # ============================================================================
    
    def get_database_stats(self) -> Dict[str, Any]:
        """获取数据库统计"""
        return self._request(
            'GET',
            '/database/stats'
        )
    
    def health_check(self) -> Dict[str, Any]:
        """健康检查"""
        return self._request(
            'GET',
            '/health'
        )
    
    # ============================================================================
    # 50%规则检查 API
    # ============================================================================
    
    def check_fifty_percent_rule(
        self,
        entity_name: str,
        entity_type: str = "entity"
    ) -> Dict[str, Any]:
        """
        50%规则检查
        
        Args:
            entity_name: 实体名称
            entity_type: 实体类型 (entity/individual)
        
        Returns:
            50%规则检查结果
        """
        return self._request(
            'POST',
            '/screening/fifty-percent-rule',
            params={
                'entity_name': entity_name,
                'entity_type': entity_type
            }
        )
    
    def batch_check_fifty_percent_rule(
        self,
        entities: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        批量50%规则检查
        
        Args:
            entities: 实体列表，每个实体包含 name 和 type 字段
        
        Returns:
            批量检查结果
        """
        return self._request(
            'POST',
            '/screening/fifty-percent-rule/batch',
            json=entities
        )


# 全局 API 客户端实例
api_client = APIClient()

