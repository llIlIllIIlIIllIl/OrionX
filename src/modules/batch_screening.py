"""
批量筛查模块
Batch Screening Module
"""

import asyncio
import time
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from loguru import logger
from concurrent.futures import ThreadPoolExecutor, as_completed

from backend.database.connection import db_manager
from src.modules.screening_engine import ScreeningEngine
from src.modules.fifty_percent_rule import FiftyPercentRuleChecker


@dataclass
class BatchScreeningRequest:
    """批量筛查请求"""
    customers: List[Dict[str, Any]]
    screening_config: Optional[Dict[str, Any]] = None
    include_fifty_percent_rule: bool = True
    max_workers: int = 5
    timeout_seconds: int = 300


@dataclass
class BatchScreeningResult:
    """批量筛查结果"""
    batch_id: str
    total_customers: int
    processed_customers: int
    successful_screenings: int
    failed_screenings: int
    matches_found: int
    blocked_entities: int
    processing_time_seconds: float
    results: List[Dict[str, Any]]
    summary: Dict[str, Any]
    created_at: datetime


class BatchScreeningService:
    """批量筛查服务"""
    
    def __init__(self):
        """初始化批量筛查服务"""
        self.db = db_manager
        self.screening_engine = ScreeningEngine()
        self.fifty_percent_checker = FiftyPercentRuleChecker()
    
    async def process_batch_screening(self, request: BatchScreeningRequest) -> BatchScreeningResult:
        """
        处理批量筛查
        
        Args:
            request: 批量筛查请求
            
        Returns:
            BatchScreeningResult: 批量筛查结果
        """
        batch_id = f"batch_{int(time.time())}"
        start_time = time.time()
        
        logger.info(f"开始批量筛查: {batch_id}, 客户数量: {len(request.customers)}")
        
        try:
            # 保存批量筛查记录
            await self._save_batch_record(batch_id, request)
            
            # 并发处理筛查
            results = await self._process_customers_concurrently(
                request.customers,
                request.screening_config,
                request.include_fifty_percent_rule,
                request.max_workers,
                request.timeout_seconds
            )
            
            # 统计结果
            processed_count = len(results)
            successful_count = sum(1 for r in results if r.get('status') == 'success')
            failed_count = processed_count - successful_count
            matches_count = sum(1 for r in results if r.get('matches_found', 0) > 0)
            blocked_count = sum(1 for r in results if r.get('fifty_percent_blocked', False))
            
            processing_time = time.time() - start_time
            
            # 生成摘要
            summary = self._generate_summary(results)
            
            # 创建结果对象
            result = BatchScreeningResult(
                batch_id=batch_id,
                total_customers=len(request.customers),
                processed_customers=processed_count,
                successful_screenings=successful_count,
                failed_screenings=failed_count,
                matches_found=matches_count,
                blocked_entities=blocked_count,
                processing_time_seconds=processing_time,
                results=results,
                summary=summary,
                created_at=datetime.now()
            )
            
            # 保存结果
            await self._save_batch_results(result)
            
            logger.info(f"批量筛查完成: {batch_id}, 处理时间: {processing_time:.2f}秒")
            
            return result
            
        except Exception as e:
            logger.error(f"批量筛查失败: {batch_id} - {e}")
            raise
    
    async def _process_customers_concurrently(
        self,
        customers: List[Dict[str, Any]],
        config: Optional[Dict[str, Any]],
        include_fifty_percent: bool,
        max_workers: int,
        timeout_seconds: int
    ) -> List[Dict[str, Any]]:
        """并发处理客户筛查"""
        results = []
        
        # 使用线程池进行并发处理
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # 提交所有任务
            future_to_customer = {
                executor.submit(
                    self._process_single_customer,
                    customer,
                    config,
                    include_fifty_percent
                ): customer for customer in customers
            }
            
            # 收集结果
            for future in as_completed(future_to_customer, timeout=timeout_seconds):
                customer = future_to_customer[future]
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    logger.error(f"处理客户失败: {customer.get('name', 'Unknown')} - {e}")
                    results.append({
                        'customer': customer,
                        'status': 'error',
                        'error': str(e),
                        'matches_found': 0,
                        'fifty_percent_blocked': False
                    })
        
        return results
    
    def _process_single_customer(
        self,
        customer: Dict[str, Any],
        config: Optional[Dict[str, Any]],
        include_fifty_percent: bool
    ) -> Dict[str, Any]:
        """处理单个客户筛查"""
        try:
            customer_name = customer.get('name', '')
            customer_type = customer.get('type', 'individual')
            
            # 1. 执行制裁名单筛查
            screening_result = self.screening_engine.screen_name(customer_name)
            matches_found = len(screening_result.get('matches', []))
            
            # 2. 执行50%规则检查（如果需要）
            fifty_percent_result = None
            fifty_percent_blocked = False
            
            if include_fifty_percent:
                fifty_percent_result = self.fifty_percent_checker.check_entity_ownership(
                    customer_name, customer_type
                )
                fifty_percent_blocked = fifty_percent_result.is_blocked
            
            # 3. 生成风险等级
            risk_level = self._calculate_risk_level(
                matches_found,
                fifty_percent_blocked,
                screening_result.get('matches', [])
            )
            
            return {
                'customer': customer,
                'status': 'success',
                'matches_found': matches_found,
                'fifty_percent_blocked': fifty_percent_blocked,
                'risk_level': risk_level,
                'screening_result': screening_result,
                'fifty_percent_result': fifty_percent_result,
                'processed_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"处理客户筛查失败: {customer} - {e}")
            return {
                'customer': customer,
                'status': 'error',
                'error': str(e),
                'matches_found': 0,
                'fifty_percent_blocked': False,
                'risk_level': 'UNKNOWN'
            }
    
    def _calculate_risk_level(
        self,
        matches_found: int,
        fifty_percent_blocked: bool,
        matches: List[Dict[str, Any]]
    ) -> str:
        """计算风险等级"""
        if fifty_percent_blocked:
            return 'CRITICAL'
        
        if matches_found > 0:
            # 检查匹配分数
            max_score = max((match.get('score', 0) for match in matches), default=0)
            if max_score >= 95:
                return 'CRITICAL'
            elif max_score >= 90:
                return 'HIGH'
            elif max_score >= 80:
                return 'MEDIUM'
            else:
                return 'LOW'
        
        return 'CLEAR'
    
    def _generate_summary(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """生成筛查摘要"""
        total_customers = len(results)
        successful_screenings = sum(1 for r in results if r.get('status') == 'success')
        failed_screenings = total_customers - successful_screenings
        
        # 风险等级统计
        risk_levels = {}
        for result in results:
            if result.get('status') == 'success':
                risk_level = result.get('risk_level', 'UNKNOWN')
                risk_levels[risk_level] = risk_levels.get(risk_level, 0) + 1
        
        # 匹配统计
        total_matches = sum(r.get('matches_found', 0) for r in results)
        blocked_entities = sum(1 for r in results if r.get('fifty_percent_blocked', False))
        
        return {
            'total_customers': total_customers,
            'successful_screenings': successful_screenings,
            'failed_screenings': failed_screenings,
            'success_rate': (successful_screenings / total_customers * 100) if total_customers > 0 else 0,
            'risk_level_distribution': risk_levels,
            'total_matches': total_matches,
            'blocked_entities': blocked_entities,
            'average_matches_per_customer': total_matches / total_customers if total_customers > 0 else 0
        }
    
    async def _save_batch_record(self, batch_id: str, request: BatchScreeningRequest):
        """保存批量筛查记录"""
        try:
            with self.db.get_cursor() as cur:
                cur.execute("""
                    INSERT INTO batch_screening_records (
                        batch_id, total_customers, screening_config,
                        include_fifty_percent_rule, max_workers, timeout_seconds,
                        status, created_at
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    batch_id,
                    len(request.customers),
                    json.dumps(request.screening_config) if request.screening_config else None,
                    request.include_fifty_percent_rule,
                    request.max_workers,
                    request.timeout_seconds,
                    'processing',
                    datetime.now()
                ))
        except Exception as e:
            logger.error(f"保存批量筛查记录失败: {e}")
    
    async def _save_batch_results(self, result: BatchScreeningResult):
        """保存批量筛查结果"""
        try:
            with self.db.get_cursor() as cur:
                # 更新批量筛查记录
                cur.execute("""
                    UPDATE batch_screening_records 
                    SET status = %s, completed_at = %s, processing_time_seconds = %s,
                        successful_screenings = %s, failed_screenings = %s,
                        matches_found = %s, blocked_entities = %s
                    WHERE batch_id = %s
                """, (
                    'completed',
                    result.created_at,
                    result.processing_time_seconds,
                    result.successful_screenings,
                    result.failed_screenings,
                    result.matches_found,
                    result.blocked_entities,
                    result.batch_id
                ))
                
                # 保存详细结果
                for i, customer_result in enumerate(result.results):
                    cur.execute("""
                        INSERT INTO batch_screening_results (
                            batch_id, customer_index, customer_name, customer_type,
                            status, matches_found, fifty_percent_blocked,
                            risk_level, screening_result, fifty_percent_result,
                            processed_at
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """, (
                        result.batch_id,
                        i,
                        customer_result.get('customer', {}).get('name', ''),
                        customer_result.get('customer', {}).get('type', ''),
                        customer_result.get('status', ''),
                        customer_result.get('matches_found', 0),
                        customer_result.get('fifty_percent_blocked', False),
                        customer_result.get('risk_level', ''),
                        json.dumps(customer_result.get('screening_result', {})),
                        json.dumps(customer_result.get('fifty_percent_result', {})),
                        customer_result.get('processed_at', '')
                    ))
                    
        except Exception as e:
            logger.error(f"保存批量筛查结果失败: {e}")
    
    async def get_batch_history(
        self,
        page: int = 1,
        limit: int = 20,
        status: Optional[str] = None
    ) -> Dict[str, Any]:
        """获取批量筛查历史"""
        try:
            offset = (page - 1) * limit
            
            with self.db.get_cursor() as cur:
                # 构建查询条件
                where_clause = "WHERE 1=1"
                params = []
                
                if status:
                    where_clause += " AND status = %s"
                    params.append(status)
                
                # 查询总数
                cur.execute(f"""
                    SELECT COUNT(*) as total 
                    FROM batch_screening_records 
                    {where_clause}
                """, params)
                total = cur.fetchone()['total']
                
                # 查询记录
                cur.execute(f"""
                    SELECT 
                        batch_id, total_customers, status,
                        successful_screenings, failed_screenings,
                        matches_found, blocked_entities,
                        processing_time_seconds, created_at, completed_at
                    FROM batch_screening_records 
                    {where_clause}
                    ORDER BY created_at DESC
                    LIMIT %s OFFSET %s
                """, params + [limit, offset])
                
                records = cur.fetchall()
                
                return {
                    'records': records,
                    'total': total,
                    'page': page,
                    'limit': limit,
                    'total_pages': (total + limit - 1) // limit
                }
                
        except Exception as e:
            logger.error(f"获取批量筛查历史失败: {e}")
            raise
    
    async def get_batch_details(self, batch_id: str) -> Dict[str, Any]:
        """获取批量筛查详情"""
        try:
            with self.db.get_cursor() as cur:
                # 获取批量记录
                cur.execute("""
                    SELECT * FROM batch_screening_records 
                    WHERE batch_id = %s
                """, (batch_id,))
                batch_record = cur.fetchone()
                
                if not batch_record:
                    raise ValueError(f"批量筛查记录不存在: {batch_id}")
                
                # 获取详细结果
                cur.execute("""
                    SELECT * FROM batch_screening_results 
                    WHERE batch_id = %s
                    ORDER BY customer_index
                """, (batch_id,))
                results = cur.fetchall()
                
                return {
                    'batch_record': batch_record,
                    'results': results,
                    'result_count': len(results)
                }
                
        except Exception as e:
            logger.error(f"获取批量筛查详情失败: {e}")
            raise


# 全局批量筛查服务实例
batch_screening_service = BatchScreeningService()
