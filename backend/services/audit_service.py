"""
审计日志服务
Audit Logging Service
"""

import json
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass, asdict
from loguru import logger
from backend.database.connection import db_manager


@dataclass
class AuditLog:
    """审计日志"""
    timestamp: datetime
    user_id: Optional[str]
    action: str
    resource_type: Optional[str]
    resource_id: Optional[str]
    details: Dict[str, Any]
    ip_address: Optional[str]
    user_agent: Optional[str]
    session_id: Optional[str] = None
    risk_level: str = "LOW"


class AuditService:
    """审计服务"""
    
    def __init__(self):
        """初始化审计服务"""
        self.db = db_manager
    
    def log_action(
        self,
        action: str,
        user_id: Optional[str] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        session_id: Optional[str] = None,
        risk_level: str = "LOW"
    ) -> None:
        """
        记录审计日志
        
        Args:
            action: 操作类型
            user_id: 用户ID
            resource_type: 资源类型
            resource_id: 资源ID
            details: 详细信息
            ip_address: IP地址
            user_agent: 用户代理
            session_id: 会话ID
            risk_level: 风险等级
        """
        try:
            audit_log = AuditLog(
                timestamp=datetime.now(),
                user_id=user_id,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                details=details or {},
                ip_address=ip_address,
                user_agent=user_agent,
                session_id=session_id,
                risk_level=risk_level
            )
            
            self._save_audit_log(audit_log)
            
        except Exception as e:
            logger.error(f"记录审计日志失败: {e}")
    
    def log_screening_action(
        self,
        user_id: str,
        customer_name: str,
        screening_result: Dict[str, Any],
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> None:
        """记录筛查操作"""
        risk_level = "HIGH" if screening_result.get('matches_found', 0) > 0 else "LOW"
        
        self.log_action(
            action="SCREENING_PERFORMED",
            user_id=user_id,
            resource_type="customer",
            resource_id=customer_name,
            details={
                "customer_name": customer_name,
                "matches_found": screening_result.get('matches_found', 0),
                "risk_level": screening_result.get('risk_level', 'CLEAR'),
                "screening_time": datetime.now().isoformat()
            },
            ip_address=ip_address,
            user_agent=user_agent,
            risk_level=risk_level
        )
    
    def log_batch_screening_action(
        self,
        user_id: str,
        batch_id: str,
        customer_count: int,
        batch_result: Dict[str, Any],
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> None:
        """记录批量筛查操作"""
        risk_level = "HIGH" if batch_result.get('matches_found', 0) > 0 else "LOW"
        
        self.log_action(
            action="BATCH_SCREENING_PERFORMED",
            user_id=user_id,
            resource_type="batch_screening",
            resource_id=batch_id,
            details={
                "batch_id": batch_id,
                "customer_count": customer_count,
                "matches_found": batch_result.get('matches_found', 0),
                "blocked_entities": batch_result.get('blocked_entities', 0),
                "processing_time": batch_result.get('processing_time_seconds', 0),
                "screening_time": datetime.now().isoformat()
            },
            ip_address=ip_address,
            user_agent=user_agent,
            risk_level=risk_level
        )
    
    def log_fifty_percent_rule_check(
        self,
        user_id: str,
        entity_name: str,
        check_result: Dict[str, Any],
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> None:
        """记录50%规则检查"""
        risk_level = "CRITICAL" if check_result.get('is_blocked', False) else "LOW"
        
        self.log_action(
            action="FIFTY_PERCENT_RULE_CHECK",
            user_id=user_id,
            resource_type="entity",
            resource_id=entity_name,
            details={
                "entity_name": entity_name,
                "is_blocked": check_result.get('is_blocked', False),
                "total_ownership": check_result.get('total_ownership', 0),
                "blocked_owners": check_result.get('blocked_owners', []),
                "check_time": datetime.now().isoformat()
            },
            ip_address=ip_address,
            user_agent=user_agent,
            risk_level=risk_level
        )
    
    def log_data_import_action(
        self,
        user_id: str,
        import_type: str,
        import_result: Dict[str, Any],
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> None:
        """记录数据导入操作"""
        self.log_action(
            action="DATA_IMPORT",
            user_id=user_id,
            resource_type="data_import",
            resource_id=import_type,
            details={
                "import_type": import_type,
                "records_imported": import_result.get('records_imported', 0),
                "import_status": import_result.get('status', 'unknown'),
                "import_time": datetime.now().isoformat()
            },
            ip_address=ip_address,
            user_agent=user_agent,
            risk_level="MEDIUM"
        )
    
    def log_user_authentication(
        self,
        user_id: str,
        action: str,
        success: bool,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> None:
        """记录用户认证操作"""
        risk_level = "HIGH" if not success else "LOW"
        
        self.log_action(
            action=f"USER_{action.upper()}",
            user_id=user_id,
            resource_type="user",
            resource_id=user_id,
            details={
                "action": action,
                "success": success,
                "timestamp": datetime.now().isoformat()
            },
            ip_address=ip_address,
            user_agent=user_agent,
            risk_level=risk_level
        )
    
    def log_system_action(
        self,
        action: str,
        details: Dict[str, Any],
        user_id: Optional[str] = None,
        risk_level: str = "LOW"
    ) -> None:
        """记录系统操作"""
        self.log_action(
            action=action,
            user_id=user_id,
            resource_type="system",
            resource_id=None,
            details=details,
            risk_level=risk_level
        )
    
    def _save_audit_log(self, audit_log: AuditLog) -> None:
        """保存审计日志到数据库"""
        try:
            with self.db.get_cursor() as cur:
                cur.execute("""
                    INSERT INTO audit_logs (
                        timestamp, user_id, action, resource_type, resource_id,
                        details, ip_address, user_agent, session_id, risk_level
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    audit_log.timestamp,
                    audit_log.user_id,
                    audit_log.action,
                    audit_log.resource_type,
                    audit_log.resource_id,
                    json.dumps(audit_log.details, ensure_ascii=False),
                    audit_log.ip_address,
                    audit_log.user_agent,
                    audit_log.session_id,
                    audit_log.risk_level
                ))
                
        except Exception as e:
            logger.error(f"保存审计日志失败: {e}")
    
    def get_audit_logs(
        self,
        page: int = 1,
        limit: int = 100,
        user_id: Optional[str] = None,
        action: Optional[str] = None,
        resource_type: Optional[str] = None,
        risk_level: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        获取审计日志
        
        Args:
            page: 页码
            limit: 每页数量
            user_id: 用户ID过滤
            action: 操作类型过滤
            resource_type: 资源类型过滤
            risk_level: 风险等级过滤
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            Dict: 审计日志列表和分页信息
        """
        try:
            offset = (page - 1) * limit
            
            with self.db.get_cursor() as cur:
                # 构建查询条件
                where_conditions = []
                params = []
                
                if user_id:
                    where_conditions.append("user_id = %s")
                    params.append(user_id)
                
                if action:
                    where_conditions.append("action = %s")
                    params.append(action)
                
                if resource_type:
                    where_conditions.append("resource_type = %s")
                    params.append(resource_type)
                
                if risk_level:
                    where_conditions.append("risk_level = %s")
                    params.append(risk_level)
                
                if start_date:
                    where_conditions.append("timestamp >= %s")
                    params.append(start_date)
                
                if end_date:
                    where_conditions.append("timestamp <= %s")
                    params.append(end_date)
                
                where_clause = "WHERE " + " AND ".join(where_conditions) if where_conditions else ""
                
                # 查询总数
                cur.execute(f"""
                    SELECT COUNT(*) as total 
                    FROM audit_logs 
                    {where_clause}
                """, params)
                total = cur.fetchone()['total']
                
                # 查询记录
                cur.execute(f"""
                    SELECT 
                        id, timestamp, user_id, action, resource_type, resource_id,
                        details, ip_address, user_agent, session_id, risk_level
                    FROM audit_logs 
                    {where_clause}
                    ORDER BY timestamp DESC
                    LIMIT %s OFFSET %s
                """, params + [limit, offset])
                
                logs = cur.fetchall()
                
                return {
                    'logs': logs,
                    'total': total,
                    'page': page,
                    'limit': limit,
                    'total_pages': (total + limit - 1) // limit
                }
                
        except Exception as e:
            logger.error(f"获取审计日志失败: {e}")
            raise
    
    def get_audit_statistics(
        self,
        days: int = 30
    ) -> Dict[str, Any]:
        """
        获取审计统计信息
        
        Args:
            days: 统计天数
            
        Returns:
            Dict: 审计统计信息
        """
        try:
            start_date = datetime.now() - timedelta(days=days)
            
            with self.db.get_cursor() as cur:
                # 总日志数
                cur.execute("""
                    SELECT COUNT(*) as total_logs 
                    FROM audit_logs 
                    WHERE timestamp >= %s
                """, (start_date,))
                total_logs = cur.fetchone()['total_logs']
                
                # 按操作类型统计
                cur.execute("""
                    SELECT action, COUNT(*) as count 
                    FROM audit_logs 
                    WHERE timestamp >= %s
                    GROUP BY action
                    ORDER BY count DESC
                """, (start_date,))
                action_stats = cur.fetchall()
                
                # 按风险等级统计
                cur.execute("""
                    SELECT risk_level, COUNT(*) as count 
                    FROM audit_logs 
                    WHERE timestamp >= %s
                    GROUP BY risk_level
                    ORDER BY count DESC
                """, (start_date,))
                risk_stats = cur.fetchall()
                
                # 按用户统计
                cur.execute("""
                    SELECT user_id, COUNT(*) as count 
                    FROM audit_logs 
                    WHERE timestamp >= %s AND user_id IS NOT NULL
                    GROUP BY user_id
                    ORDER BY count DESC
                    LIMIT 10
                """, (start_date,))
                user_stats = cur.fetchall()
                
                # 高风险操作统计
                cur.execute("""
                    SELECT COUNT(*) as high_risk_count 
                    FROM audit_logs 
                    WHERE timestamp >= %s AND risk_level IN ('HIGH', 'CRITICAL')
                """, (start_date,))
                high_risk_count = cur.fetchone()['high_risk_count']
                
                return {
                    'period_days': days,
                    'total_logs': total_logs,
                    'action_statistics': action_stats,
                    'risk_level_statistics': risk_stats,
                    'top_users': user_stats,
                    'high_risk_operations': high_risk_count,
                    'high_risk_percentage': (high_risk_count / total_logs * 100) if total_logs > 0 else 0
                }
                
        except Exception as e:
            logger.error(f"获取审计统计信息失败: {e}")
            raise
    
    def cleanup_old_logs(self, days: int = 365) -> Dict[str, Any]:
        """
        清理旧审计日志
        
        Args:
            days: 保留天数
            
        Returns:
            Dict: 清理结果
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            with self.db.get_cursor() as cur:
                # 查询要删除的记录数
                cur.execute("""
                    SELECT COUNT(*) as count 
                    FROM audit_logs 
                    WHERE timestamp < %s
                """, (cutoff_date,))
                delete_count = cur.fetchone()['count']
                
                # 删除旧记录
                cur.execute("""
                    DELETE FROM audit_logs 
                    WHERE timestamp < %s
                """, (cutoff_date,))
                
                logger.info(f"清理审计日志完成: 删除{delete_count}条记录")
                
                return {
                    'deleted_count': delete_count,
                    'cutoff_date': cutoff_date.isoformat(),
                    'retention_days': days
                }
                
        except Exception as e:
            logger.error(f"清理审计日志失败: {e}")
            raise


# 全局审计服务实例
audit_service = AuditService()
