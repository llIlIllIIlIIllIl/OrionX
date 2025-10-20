"""
制裁筛查服务
Sanctions Screening Service
"""

from typing import Dict, List
from datetime import datetime
from loguru import logger
import uuid

from backend.database.connection import db_manager
from backend.models.schemas import (
    Customer,
    ScreeningConfig,
    ScreeningData,
    ScreeningMatch,
    FiftyPercentCheck,
    RiskLevel
)


class ScreeningService:
    """筛查服务"""
    
    def __init__(self):
        """初始化筛查服务"""
        self.db = db_manager
    
    async def perform_screening(
        self, 
        customer: Customer, 
        config: ScreeningConfig
    ) -> ScreeningData:
        """
        执行制裁筛查
        
        Args:
            customer: 客户信息
            config: 筛查配置
        
        Returns:
            筛查结果数据
        """
        logger.info(f"执行筛查: {customer.name}")
        
        # 生成筛查ID
        screening_id = f"SCR-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8]}"
        
        # TODO: 实现实际的筛查逻辑
        # 这里应该调用原有的 screening_engine 模块
        
        # 模拟筛查结果
        matches = await self._find_matches(customer, config)
        
        # 计算风险等级
        risk_level = self._calculate_risk_level(matches)
        
        # 50%规则检查
        fifty_percent_check = await self._check_fifty_percent_rule(customer, matches)
        
        # 保存筛查结果到数据库
        await self._save_screening_result(
            screening_id, 
            customer, 
            risk_level, 
            matches,
            fifty_percent_check
        )
        
        return ScreeningData(
            screening_id=screening_id,
            customer_name=customer.name,
            screening_time=datetime.now(),
            risk_level=risk_level,
            match_found=len(matches) > 0,
            matches=matches,
            fifty_percent_check=fifty_percent_check
        )
    
    async def _find_matches(
        self, 
        customer: Customer, 
        config: ScreeningConfig
    ) -> List[ScreeningMatch]:
        """
        查找匹配的 SDN 条目
        
        Args:
            customer: 客户信息
            config: 筛查配置
        
        Returns:
            匹配列表
        """
        matches = []
        
        # 规范化客户姓名
        normalized_name = customer.name.upper().strip()
        
        # 从数据库查询匹配
        with self.db.get_cursor() as cur:
            # 精确匹配
            cur.execute("""
                SELECT e.uid, e.first_name, e.last_name, e.sdn_type,
                       ARRAY_AGG(DISTINCT p.program_code) as programs
                FROM ofac_sdn_entries e
                LEFT JOIN ofac_sdn_programs p ON e.uid = p.sdn_uid
                WHERE UPPER(CONCAT(e.first_name, ' ', e.last_name)) = %s
                   OR e.name_tsv @@ plainto_tsquery('simple', %s)
                GROUP BY e.uid, e.first_name, e.last_name, e.sdn_type
                LIMIT 10
            """, (normalized_name, normalized_name))
            
            exact_matches = cur.fetchall()
            
            for match in exact_matches:
                sdn_name = f"{match['first_name'] or ''} {match['last_name']}".strip()
                matches.append(ScreeningMatch(
                    sdn_uid=match['uid'],
                    sdn_name=sdn_name,
                    match_score=100.0,
                    match_type='exact_name',
                    sdn_type=match['sdn_type'],
                    programs=match['programs'] or []
                ))
            
            # TODO: 实现模糊匹配、Levenshtein、Token、Phonetic 等匹配算法
        
        return matches
    
    def _calculate_risk_level(self, matches: List[ScreeningMatch]) -> RiskLevel:
        """
        计算风险等级
        
        Args:
            matches: 匹配列表
        
        Returns:
            风险等级
        """
        if not matches:
            return RiskLevel.CLEAR
        
        highest_score = max(match.match_score for match in matches)
        
        if highest_score >= 95:
            return RiskLevel.CRITICAL
        elif highest_score >= 85:
            return RiskLevel.HIGH
        elif highest_score >= 70:
            return RiskLevel.MEDIUM
        else:
            return RiskLevel.LOW
    
    async def _check_fifty_percent_rule(
        self, 
        customer: Customer, 
        matches: List[ScreeningMatch]
    ) -> FiftyPercentCheck:
        """
        检查50%规则
        
        Args:
            customer: 客户信息
            matches: 匹配列表
        
        Returns:
            50%规则检查结果
        """
        # TODO: 实现实际的50%规则检查逻辑
        
        return FiftyPercentCheck(
            applicable=False,
            blocked_ownership=[]
        )
    
    async def _save_screening_result(
        self,
        screening_id: str,
        customer: Customer,
        risk_level: RiskLevel,
        matches: List[ScreeningMatch],
        fifty_percent_check: FiftyPercentCheck
    ):
        """
        保存筛查结果到数据库
        
        Args:
            screening_id: 筛查ID
            customer: 客户信息
            risk_level: 风险等级
            matches: 匹配列表
            fifty_percent_check: 50%规则检查结果
        """
        with self.db.get_cursor() as cur:
            # 保存筛查结果
            cur.execute("""
                INSERT INTO screening_results (
                    screening_id, customer_id, customer_name, match_found,
                    match_count, highest_match_score, risk_level
                ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                screening_id,
                f"CUST-{uuid.uuid4().hex[:8]}",  # 临时客户ID
                customer.name,
                len(matches) > 0,
                len(matches),
                max([m.match_score for m in matches]) if matches else None,
                risk_level.value
            ))
            
            # 保存匹配详情
            for match in matches:
                cur.execute("""
                    INSERT INTO screening_matches (
                        screening_id, sdn_uid, sdn_name, match_score, match_type
                    ) VALUES (%s, %s, %s, %s, %s)
                """, (
                    screening_id,
                    match.sdn_uid,
                    match.sdn_name,
                    match.match_score,
                    match.match_type
                ))
    
    async def get_screening_history(
        self, 
        page: int = 1, 
        limit: int = 20, 
        risk_level: str = None
    ) -> Dict:
        """
        获取筛查历史
        
        Args:
            page: 页码
            limit: 每页数量
            risk_level: 风险等级过滤
        
        Returns:
            筛查历史数据
        """
        offset = (page - 1) * limit
        
        with self.db.get_cursor() as cur:
            # 构建查询（参数化执行，避免动态拼接变量注入）
            where_clause = ""
            params = []
            if risk_level:
                where_clause = "WHERE risk_level = %s"
                params.append(risk_level)

            # 获取总数
            count_sql = "SELECT COUNT(*) as count FROM screening_results " + where_clause
            cur.execute(count_sql, params)
            total = cur.fetchone()['count']
            
            # 获取分页数据
            params.extend([limit, offset])
            list_sql = (
                "SELECT * FROM screening_results " + where_clause +
                " ORDER BY screening_date DESC LIMIT %s OFFSET %s"
            )
            cur.execute(list_sql, params)
            
            results = cur.fetchall()
        
        return {
            'total': total,
            'page': page,
            'limit': limit,
            'results': results
        }

