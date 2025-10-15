"""
API 客户端工具
API Client for Streamlit Frontend
"""

import requests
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
        
        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP错误: {e}")
            if e.response is not None:
                try:
                    error_data = e.response.json()
                    raise Exception(error_data.get('detail', str(e)))
                except:
                    raise Exception(str(e))
            raise
        except Exception as e:
            logger.error(f"请求失败: {e}")
            raise
    
    # ============================================================================
    # OFAC API
    # ============================================================================
    
    def download_ofac_data(
        self, 
        data_type: str, 
        validate: bool = True, 
        auto_load: bool = True
    ) -> Dict[str, Any]:
        """下载 OFAC 数据"""
        return self._request(
            'POST',
            '/ofac/download',
            json={
                'data_type': data_type,
                'validate': validate,
                'auto_load': auto_load
            }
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


# 全局 API 客户端实例
api_client = APIClient()

