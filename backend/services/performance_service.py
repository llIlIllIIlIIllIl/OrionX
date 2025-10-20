"""
性能监控服务
Performance Monitoring Service
"""

import time
import psutil
import threading
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from loguru import logger
from backend.database.connection import db_manager


@dataclass
class PerformanceMetrics:
    """性能指标"""
    timestamp: datetime
    cpu_percent: float
    memory_percent: float
    memory_used_mb: float
    memory_available_mb: float
    disk_usage_percent: float
    disk_free_gb: float
    active_connections: int
    response_time_ms: float
    requests_per_minute: float
    error_rate: float


@dataclass
class DatabaseMetrics:
    """数据库性能指标"""
    timestamp: datetime
    total_connections: int
    active_connections: int
    idle_connections: int
    database_size_mb: float
    table_count: int
    index_count: int
    slow_queries: int
    deadlocks: int


class PerformanceMonitor:
    """性能监控器"""
    
    def __init__(self):
        """初始化性能监控器"""
        self.db = db_manager
        self.metrics_history: List[PerformanceMetrics] = []
        self.db_metrics_history: List[DatabaseMetrics] = []
        self.monitoring = False
        self.monitor_thread: Optional[threading.Thread] = None
        self.start_time = datetime.now()
        self.request_count = 0
        self.error_count = 0
        self.response_times: List[float] = []
        
    def start_monitoring(self, interval: int = 60):
        """
        开始性能监控
        
        Args:
            interval: 监控间隔（秒）
        """
        if self.monitoring:
            logger.warning("性能监控已在运行")
            return
        
        self.monitoring = True
        self.monitor_thread = threading.Thread(
            target=self._monitor_loop,
            args=(interval,),
            daemon=True
        )
        self.monitor_thread.start()
        logger.info(f"性能监控已启动，间隔: {interval}秒")
    
    def stop_monitoring(self):
        """停止性能监控"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join()
        logger.info("性能监控已停止")
    
    def _monitor_loop(self, interval: int):
        """监控循环"""
        while self.monitoring:
            try:
                # 收集系统指标
                system_metrics = self._collect_system_metrics()
                self.metrics_history.append(system_metrics)
                
                # 收集数据库指标
                db_metrics = self._collect_database_metrics()
                self.db_metrics_history.append(db_metrics)
                
                # 保存到数据库
                self._save_metrics_to_db(system_metrics, db_metrics)
                
                # 清理历史数据（保留最近24小时）
                self._cleanup_old_metrics()
                
                time.sleep(interval)
                
            except Exception as e:
                logger.error(f"性能监控错误: {e}")
                time.sleep(interval)
    
    def _collect_system_metrics(self) -> PerformanceMetrics:
        """收集系统性能指标"""
        # CPU使用率
        cpu_percent = psutil.cpu_percent(interval=1)
        
        # 内存使用情况
        memory = psutil.virtual_memory()
        memory_percent = memory.percent
        memory_used_mb = memory.used / 1024 / 1024
        memory_available_mb = memory.available / 1024 / 1024
        
        # 磁盘使用情况
        disk = psutil.disk_usage('/')
        disk_usage_percent = (disk.used / disk.total) * 100
        disk_free_gb = disk.free / 1024 / 1024 / 1024
        
        # 数据库连接数
        active_connections = self._get_active_connections()
        
        # 响应时间（最近1分钟的平均值）
        response_time_ms = self._calculate_average_response_time()
        
        # 请求频率
        requests_per_minute = self._calculate_requests_per_minute()
        
        # 错误率
        error_rate = self._calculate_error_rate()
        
        return PerformanceMetrics(
            timestamp=datetime.now(),
            cpu_percent=cpu_percent,
            memory_percent=memory_percent,
            memory_used_mb=memory_used_mb,
            memory_available_mb=memory_available_mb,
            disk_usage_percent=disk_usage_percent,
            disk_free_gb=disk_free_gb,
            active_connections=active_connections,
            response_time_ms=response_time_ms,
            requests_per_minute=requests_per_minute,
            error_rate=error_rate
        )
    
    def _collect_database_metrics(self) -> DatabaseMetrics:
        """收集数据库性能指标"""
        try:
            with self.db.get_cursor() as cur:
                # 连接统计
                cur.execute("""
                    SELECT 
                        count(*) as total_connections,
                        count(*) FILTER (WHERE state = 'active') as active_connections,
                        count(*) FILTER (WHERE state = 'idle') as idle_connections
                    FROM pg_stat_activity 
                    WHERE datname = current_database()
                """)
                conn_stats = cur.fetchone()
                
                # 数据库大小
                cur.execute("""
                    SELECT pg_size_pretty(pg_database_size(current_database())) as size
                """)
                size_result = cur.fetchone()
                database_size_mb = self._parse_size_to_mb(size_result['size']) if size_result else 0
                
                # 表数量
                cur.execute("""
                    SELECT count(*) as table_count 
                    FROM information_schema.tables 
                    WHERE table_schema = 'public'
                """)
                table_count = cur.fetchone()['table_count']
                
                # 索引数量
                cur.execute("""
                    SELECT count(*) as index_count 
                    FROM pg_indexes 
                    WHERE schemaname = 'public'
                """)
                index_count = cur.fetchone()['index_count']
                
                # 慢查询（超过1秒的查询）
                cur.execute("""
                    SELECT count(*) as slow_queries
                    FROM pg_stat_statements 
                    WHERE mean_time > 1000
                """)
                slow_row = cur.fetchone()
                slow_queries = slow_row['slow_queries'] if slow_row else 0
                
                # 死锁数
                cur.execute("""
                    SELECT COALESCE(sum(conflicts), 0) as deadlocks
                    FROM pg_stat_database 
                    WHERE datname = current_database()
                """)
                dead_row = cur.fetchone()
                deadlocks = dead_row['deadlocks'] if dead_row else 0
                
                return DatabaseMetrics(
                    timestamp=datetime.now(),
                    total_connections=conn_stats['total_connections'],
                    active_connections=conn_stats['active_connections'],
                    idle_connections=conn_stats['idle_connections'],
                    database_size_mb=database_size_mb,
                    table_count=table_count,
                    index_count=index_count,
                    slow_queries=slow_queries,
                    deadlocks=deadlocks
                )
                
        except Exception as e:
            logger.error(f"收集数据库指标失败: {e}")
            return DatabaseMetrics(
                timestamp=datetime.now(),
                total_connections=0,
                active_connections=0,
                idle_connections=0,
                database_size_mb=0,
                table_count=0,
                index_count=0,
                slow_queries=0,
                deadlocks=0
            )
    
    def _get_active_connections(self) -> int:
        """获取活跃连接数"""
        try:
            with self.db.get_cursor() as cur:
                cur.execute("""
                    SELECT count(*) as count 
                    FROM pg_stat_activity 
                    WHERE state = 'active' AND datname = current_database()
                """)
                result = cur.fetchone()
                return result['count'] if result else 0
        except Exception:
            return 0
    
    def _calculate_average_response_time(self) -> float:
        """计算平均响应时间"""
        if not self.response_times:
            return 0.0
        
        # 只计算最近1分钟的数据
        cutoff_time = datetime.now() - timedelta(minutes=1)
        recent_times = [t for t in self.response_times if t > 0]
        
        if not recent_times:
            return 0.0
        
        return sum(recent_times) / len(recent_times)
    
    def _calculate_requests_per_minute(self) -> float:
        """计算每分钟请求数"""
        uptime_minutes = (datetime.now() - self.start_time).total_seconds() / 60
        if uptime_minutes == 0:
            return 0.0
        return self.request_count / uptime_minutes
    
    def _calculate_error_rate(self) -> float:
        """计算错误率"""
        if self.request_count == 0:
            return 0.0
        return (self.error_count / self.request_count) * 100
    
    def _parse_size_to_mb(self, size_str: str) -> float:
        """解析大小字符串为MB"""
        if not size_str:
            return 0.0
        
        size_str = size_str.upper().strip()
        if 'MB' in size_str:
            return float(size_str.replace('MB', '').strip())
        elif 'GB' in size_str:
            return float(size_str.replace('GB', '').strip()) * 1024
        elif 'KB' in size_str:
            return float(size_str.replace('KB', '').strip()) / 1024
        else:
            return 0.0
    
    def _save_metrics_to_db(self, system_metrics: PerformanceMetrics, db_metrics: DatabaseMetrics):
        """保存指标到数据库"""
        try:
            with self.db.get_cursor() as cur:
                # 保存系统指标
                cur.execute("""
                    INSERT INTO performance_metrics (
                        timestamp, cpu_percent, memory_percent, memory_used_mb,
                        memory_available_mb, disk_usage_percent, disk_free_gb,
                        active_connections, response_time_ms, requests_per_minute, error_rate
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    system_metrics.timestamp,
                    system_metrics.cpu_percent,
                    system_metrics.memory_percent,
                    system_metrics.memory_used_mb,
                    system_metrics.memory_available_mb,
                    system_metrics.disk_usage_percent,
                    system_metrics.disk_free_gb,
                    system_metrics.active_connections,
                    system_metrics.response_time_ms,
                    system_metrics.requests_per_minute,
                    system_metrics.error_rate
                ))
                
                # 保存数据库指标
                cur.execute("""
                    INSERT INTO database_metrics (
                        timestamp, total_connections, active_connections, idle_connections,
                        database_size_mb, table_count, index_count, slow_queries, deadlocks
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    db_metrics.timestamp,
                    db_metrics.total_connections,
                    db_metrics.active_connections,
                    db_metrics.idle_connections,
                    db_metrics.database_size_mb,
                    db_metrics.table_count,
                    db_metrics.index_count,
                    db_metrics.slow_queries,
                    db_metrics.deadlocks
                ))
                
        except Exception as e:
            logger.error(f"保存性能指标失败: {e}")
    
    def _cleanup_old_metrics(self):
        """清理旧的指标数据"""
        try:
            with self.db.get_cursor() as cur:
                # 删除24小时前的数据
                cutoff_time = datetime.now() - timedelta(hours=24)
                
                cur.execute("""
                    DELETE FROM performance_metrics 
                    WHERE timestamp < %s
                """, (cutoff_time,))
                
                cur.execute("""
                    DELETE FROM database_metrics 
                    WHERE timestamp < %s
                """, (cutoff_time,))
                
        except Exception as e:
            logger.error(f"清理旧指标数据失败: {e}")
    
    def record_request(self, response_time_ms: float, is_error: bool = False):
        """记录请求"""
        self.request_count += 1
        if is_error:
            self.error_count += 1
        
        # 记录响应时间（只保留最近100个）
        self.response_times.append(response_time_ms)
        if len(self.response_times) > 100:
            self.response_times.pop(0)
    
    def get_current_metrics(self) -> Dict[str, Any]:
        """获取当前性能指标"""
        if not self.metrics_history:
            return {}
        
        latest = self.metrics_history[-1]
        return asdict(latest)
    
    def get_metrics_summary(self, hours: int = 1) -> Dict[str, Any]:
        """获取性能指标摘要"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        recent_metrics = [m for m in self.metrics_history if m.timestamp >= cutoff_time]
        
        if not recent_metrics:
            return {}
        
        return {
            'period_hours': hours,
            'sample_count': len(recent_metrics),
            'avg_cpu_percent': sum(m.cpu_percent for m in recent_metrics) / len(recent_metrics),
            'max_cpu_percent': max(m.cpu_percent for m in recent_metrics),
            'avg_memory_percent': sum(m.memory_percent for m in recent_metrics) / len(recent_metrics),
            'max_memory_percent': max(m.memory_percent for m in recent_metrics),
            'avg_response_time_ms': sum(m.response_time_ms for m in recent_metrics) / len(recent_metrics),
            'max_response_time_ms': max(m.response_time_ms for m in recent_metrics),
            'avg_requests_per_minute': sum(m.requests_per_minute for m in recent_metrics) / len(recent_metrics),
            'avg_error_rate': sum(m.error_rate for m in recent_metrics) / len(recent_metrics)
        }


# 全局性能监控器实例
performance_monitor = PerformanceMonitor()
