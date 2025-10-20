"""
50%规则检查模块
OFAC 50% Rule Compliance Checker

50%规则说明：
- 如果实体被SDN名单上的个人或实体直接或间接拥有50%或以上的所有权
- 则该实体也被视为被制裁，即使其本身不在SDN名单上
"""

from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from loguru import logger
from backend.database.connection import db_manager


@dataclass
class OwnershipInfo:
    """所有权信息"""
    owner_name: str
    owner_uid: str
    ownership_percentage: float
    ownership_type: str  # 'direct' 或 'indirect'
    ownership_path: List[str]  # 所有权路径


@dataclass
class FiftyPercentResult:
    """50%规则检查结果"""
    is_applicable: bool
    is_blocked: bool
    blocked_owners: List[OwnershipInfo]
    total_ownership: float
    ownership_chain: List[Dict[str, Any]]


class FiftyPercentRuleChecker:
    """50%规则检查器"""
    
    def __init__(self):
        """初始化检查器"""
        self.db = db_manager
    
    def check_entity_ownership(self, entity_name: str, entity_type: str = "entity") -> FiftyPercentResult:
        """
        检查实体的50%规则合规性
        
        Args:
            entity_name: 实体名称
            entity_type: 实体类型 ('entity' 或 'individual')
            
        Returns:
            FiftyPercentResult: 检查结果
        """
        logger.info(f"开始50%规则检查: {entity_name}")
        
        try:
            # 1. 检查实体是否直接为SDN
            if self._is_direct_sdn(entity_name):
                logger.info(f"实体 {entity_name} 直接为SDN")
                return FiftyPercentResult(
                    is_applicable=True,
                    is_blocked=True,
                    blocked_owners=[],
                    total_ownership=100.0,
                    ownership_chain=[]
                )
            
            # 2. 查找所有权信息
            ownership_info = self._find_ownership_info(entity_name, entity_type)
            
            if not ownership_info:
                logger.info(f"未找到 {entity_name} 的所有权信息")
                return FiftyPercentResult(
                    is_applicable=False,
                    is_blocked=False,
                    blocked_owners=[],
                    total_ownership=0.0,
                    ownership_chain=[]
                )
            
            # 3. 分析所有权链
            blocked_owners = []
            total_sdn_ownership = 0.0
            ownership_chain = []
            
            for owner in ownership_info:
                # 检查所有者是否为SDN
                if self._is_sdn_owner(owner['owner_name']):
                    blocked_owners.append(OwnershipInfo(
                        owner_name=owner['owner_name'],
                        owner_uid=owner['owner_uid'],
                        ownership_percentage=owner['percentage'],
                        ownership_type=owner['type'],
                        ownership_path=owner['path']
                    ))
                    total_sdn_ownership += owner['percentage']
                
                ownership_chain.append({
                    'owner': owner['owner_name'],
                    'percentage': owner['percentage'],
                    'type': owner['type'],
                    'is_sdn': self._is_sdn_owner(owner['owner_name'])
                })
            
            # 4. 判断是否被阻断
            is_blocked = total_sdn_ownership >= 50.0
            
            logger.info(f"50%规则检查完成: {entity_name}, SDN所有权: {total_sdn_ownership}%, 阻断: {is_blocked}")
            
            return FiftyPercentResult(
                is_applicable=True,
                is_blocked=is_blocked,
                blocked_owners=blocked_owners,
                total_ownership=total_sdn_ownership,
                ownership_chain=ownership_chain
            )
            
        except Exception as e:
            logger.error(f"50%规则检查失败: {e}")
            return FiftyPercentResult(
                is_applicable=False,
                is_blocked=False,
                blocked_owners=[],
                total_ownership=0.0,
                ownership_chain=[]
            )
    
    def _is_direct_sdn(self, entity_name: str) -> bool:
        """检查实体是否直接为SDN"""
        try:
            with self.db.get_cursor() as cur:
                cur.execute("""
                    SELECT COUNT(*) as count 
                    FROM ofac_parties 
                    WHERE LOWER(primary_name) = LOWER(%s)
                    AND data_source = 'SDN'
                """, (entity_name,))
                result = cur.fetchone()
                return result['count'] > 0 if result else False
        except Exception as e:
            logger.error(f"检查直接SDN失败: {e}")
            return False
    
    def _is_sdn_owner(self, owner_name: str) -> bool:
        """检查所有者是否为SDN"""
        try:
            with self.db.get_cursor() as cur:
                cur.execute("""
                    SELECT COUNT(*) as count 
                    FROM ofac_parties 
                    WHERE LOWER(primary_name) = LOWER(%s)
                    AND data_source = 'SDN'
                """, (owner_name,))
                result = cur.fetchone()
                return result['count'] > 0 if result else False
        except Exception as e:
            logger.error(f"检查SDN所有者失败: {e}")
            return False
    
    def _find_ownership_info(self, entity_name: str, entity_type: str) -> List[Dict[str, Any]]:
        """
        查找实体的所有权信息
        
        注意：这是一个简化实现，实际应用中需要从外部数据源获取所有权信息
        如公司注册信息、股东信息等
        """
        # 这里应该从实际的所有权数据源获取信息
        # 为了演示，我们返回一些模拟数据
        
        # 模拟所有权信息
        mock_ownership = [
            {
                'owner_name': 'John Smith',
                'owner_uid': '12345',
                'percentage': 30.0,
                'type': 'direct',
                'path': [entity_name]
            },
            {
                'owner_name': 'ABC Corporation',
                'owner_uid': '67890',
                'percentage': 25.0,
                'type': 'direct',
                'path': [entity_name]
            },
            {
                'owner_name': 'XYZ Holdings',
                'owner_uid': '11111',
                'percentage': 45.0,
                'type': 'indirect',
                'path': [entity_name, 'Intermediate Corp']
            }
        ]
        
        return mock_ownership
    
    def check_batch_entities(self, entities: List[Dict[str, Any]]) -> List[FiftyPercentResult]:
        """
        批量检查多个实体的50%规则
        
        Args:
            entities: 实体列表，每个实体包含 name 和 type 字段
            
        Returns:
            List[FiftyPercentResult]: 检查结果列表
        """
        results = []
        
        for entity in entities:
            result = self.check_entity_ownership(
                entity.get('name', ''),
                entity.get('type', 'entity')
            )
            results.append(result)
        
        return results
    
    def generate_compliance_report(self, results: List[FiftyPercentResult]) -> Dict[str, Any]:
        """
        生成合规报告
        
        Args:
            results: 50%规则检查结果列表
            
        Returns:
            Dict: 合规报告
        """
        total_entities = len(results)
        blocked_entities = sum(1 for r in results if r.is_blocked)
        applicable_entities = sum(1 for r in results if r.is_applicable)
        
        report = {
            'summary': {
                'total_entities': total_entities,
                'blocked_entities': blocked_entities,
                'applicable_entities': applicable_entities,
                'blocked_percentage': (blocked_entities / total_entities * 100) if total_entities > 0 else 0
            },
            'blocked_entities': [
                {
                    'entity_name': 'Unknown',  # 需要从原始数据获取
                    'total_ownership': r.total_ownership,
                    'blocked_owners': [
                        {
                            'name': owner.owner_name,
                            'percentage': owner.ownership_percentage,
                            'type': owner.ownership_type
                        } for owner in r.blocked_owners
                    ]
                } for r in results if r.is_blocked
            ],
            'recommendations': self._generate_recommendations(results)
        }
        
        return report
    
    def _generate_recommendations(self, results: List[FiftyPercentResult]) -> List[str]:
        """生成合规建议"""
        recommendations = []
        
        blocked_count = sum(1 for r in results if r.is_blocked)
        if blocked_count > 0:
            recommendations.append(f"发现 {blocked_count} 个实体被50%规则阻断，需要立即冻结相关资产")
            recommendations.append("建议联系合规部门进行进一步调查")
        
        high_risk_count = sum(1 for r in results if 30 <= r.total_ownership < 50)
        if high_risk_count > 0:
            recommendations.append(f"发现 {high_risk_count} 个实体接近50%阈值，需要持续监控")
        
        return recommendations


# 便捷函数
def check_fifty_percent_rule(entity_name: str, entity_type: str = "entity") -> FiftyPercentResult:
    """
    便捷函数：检查单个实体的50%规则
    
    Args:
        entity_name: 实体名称
        entity_type: 实体类型
        
    Returns:
        FiftyPercentResult: 检查结果
    """
    checker = FiftyPercentRuleChecker()
    return checker.check_entity_ownership(entity_name, entity_type)


def batch_check_fifty_percent_rule(entities: List[Dict[str, Any]]) -> List[FiftyPercentResult]:
    """
    便捷函数：批量检查50%规则
    
    Args:
        entities: 实体列表
        
    Returns:
        List[FiftyPercentResult]: 检查结果列表
    """
    checker = FiftyPercentRuleChecker()
    return checker.check_batch_entities(entities)
