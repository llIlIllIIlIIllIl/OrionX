"""
数据备份服务
Data Backup and Recovery Service
"""

import os
import shutil
import gzip
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, List, Optional
from loguru import logger
from backend.database.connection import db_manager


class BackupService:
    """数据备份服务"""
    
    def __init__(self, backup_dir: str = "data/backups"):
        """
        初始化备份服务
        
        Args:
            backup_dir: 备份目录路径
        """
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        self.db = db_manager
    
    def create_full_backup(self, backup_name: Optional[str] = None) -> Dict[str, Any]:
        """
        创建完整备份
        
        Args:
            backup_name: 备份名称，如果为None则自动生成
            
        Returns:
            Dict: 备份结果
        """
        if backup_name is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"orionx_full_backup_{timestamp}"
        
        backup_path = self.backup_dir / backup_name
        backup_path.mkdir(exist_ok=True)
        
        logger.info(f"开始创建完整备份: {backup_name}")
        
        try:
            # 1. 备份数据库
            db_backup = self._backup_database(backup_path)
            
            # 2. 备份配置文件
            config_backup = self._backup_configs(backup_path)
            
            # 3. 备份日志文件
            logs_backup = self._backup_logs(backup_path)
            
            # 4. 创建备份元数据
            metadata = self._create_backup_metadata(
                backup_name, 
                db_backup, 
                config_backup, 
                logs_backup
            )
            
            # 5. 压缩备份
            compressed_path = self._compress_backup(backup_path)
            
            # 6. 清理临时目录
            shutil.rmtree(backup_path)
            
            logger.info(f"✅ 完整备份创建成功: {compressed_path}")
            
            return {
                "status": "success",
                "backup_name": backup_name,
                "backup_path": str(compressed_path),
                "backup_size": compressed_path.stat().st_size,
                "created_at": datetime.now().isoformat(),
                "metadata": metadata
            }
            
        except Exception as e:
            logger.error(f"❌ 创建完整备份失败: {e}")
            # 清理失败的备份
            if backup_path.exists():
                shutil.rmtree(backup_path)
            raise
    
    def create_database_backup(self, backup_name: Optional[str] = None) -> Dict[str, Any]:
        """
        创建数据库备份
        
        Args:
            backup_name: 备份名称
            
        Returns:
            Dict: 备份结果
        """
        if backup_name is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"orionx_db_backup_{timestamp}"
        
        backup_path = self.backup_dir / f"{backup_name}.sql"
        
        logger.info(f"开始创建数据库备份: {backup_name}")
        
        try:
            # 使用 pg_dump 备份数据库
            import subprocess
            
            # 从环境变量或配置文件获取数据库连接信息
            db_config = self._get_database_config()
            
            cmd = [
                "pg_dump",
                "-h", db_config["host"],
                "-p", str(db_config["port"]),
                "-U", db_config["user"],
                "-d", db_config["database"],
                "-f", str(backup_path),
                "--verbose",
                "--no-password"
            ]
            
            # 设置环境变量
            env = os.environ.copy()
            env["PGPASSWORD"] = db_config["password"]
            
            result = subprocess.run(cmd, env=env, capture_output=True, text=True)
            
            if result.returncode != 0:
                raise Exception(f"pg_dump 失败: {result.stderr}")
            
            # 压缩备份文件
            compressed_path = self._compress_file(backup_path)
            
            # 删除未压缩的文件
            backup_path.unlink()
            
            logger.info(f"✅ 数据库备份创建成功: {compressed_path}")
            
            return {
                "status": "success",
                "backup_name": backup_name,
                "backup_path": str(compressed_path),
                "backup_size": compressed_path.stat().st_size,
                "created_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ 创建数据库备份失败: {e}")
            if backup_path.exists():
                backup_path.unlink()
            raise
    
    def restore_from_backup(self, backup_path: str, restore_type: str = "full") -> Dict[str, Any]:
        """
        从备份恢复数据
        
        Args:
            backup_path: 备份文件路径
            restore_type: 恢复类型 (full/database)
            
        Returns:
            Dict: 恢复结果
        """
        backup_path = Path(backup_path)
        
        if not backup_path.exists():
            raise FileNotFoundError(f"备份文件不存在: {backup_path}")
        
        logger.info(f"开始从备份恢复: {backup_path}")
        
        try:
            if restore_type == "full":
                return self._restore_full_backup(backup_path)
            elif restore_type == "database":
                return self._restore_database_backup(backup_path)
            else:
                raise ValueError(f"不支持的恢复类型: {restore_type}")
                
        except Exception as e:
            logger.error(f"❌ 从备份恢复失败: {e}")
            raise
    
    def list_backups(self) -> List[Dict[str, Any]]:
        """
        列出所有备份
        
        Returns:
            List: 备份列表
        """
        backups = []
        
        for backup_file in self.backup_dir.glob("*.gz"):
            try:
                stat = backup_file.stat()
                backups.append({
                    "name": backup_file.stem,
                    "path": str(backup_file),
                    "size": stat.st_size,
                    "created_at": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                    "modified_at": datetime.fromtimestamp(stat.st_mtime).isoformat()
                })
            except Exception as e:
                logger.warning(f"读取备份文件信息失败: {backup_file} - {e}")
        
        # 按创建时间排序
        backups.sort(key=lambda x: x["created_at"], reverse=True)
        
        return backups
    
    def cleanup_old_backups(self, days: int = 30) -> Dict[str, Any]:
        """
        清理旧备份
        
        Args:
            days: 保留天数
            
        Returns:
            Dict: 清理结果
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        deleted_count = 0
        freed_space = 0
        
        logger.info(f"开始清理{days}天前的备份文件")
        
        for backup_file in self.backup_dir.glob("*.gz"):
            try:
                file_time = datetime.fromtimestamp(backup_file.stat().st_ctime)
                if file_time < cutoff_date:
                    file_size = backup_file.stat().st_size
                    backup_file.unlink()
                    deleted_count += 1
                    freed_space += file_size
                    logger.info(f"删除旧备份: {backup_file}")
            except Exception as e:
                logger.warning(f"删除备份文件失败: {backup_file} - {e}")
        
        logger.info(f"✅ 清理完成: 删除{deleted_count}个文件，释放{freed_space/1024/1024:.2f}MB空间")
        
        return {
            "status": "success",
            "deleted_count": deleted_count,
            "freed_space_mb": freed_space / 1024 / 1024,
            "cutoff_date": cutoff_date.isoformat()
        }
    
    def _backup_database(self, backup_path: Path) -> Dict[str, Any]:
        """备份数据库"""
        db_backup_path = backup_path / "database"
        db_backup_path.mkdir(exist_ok=True)
        
        # 导出所有表的数据
        tables = self._get_all_tables()
        
        for table in tables:
            table_file = db_backup_path / f"{table}.json"
            self._export_table_to_json(table, table_file)
        
        return {
            "path": str(db_backup_path),
            "tables": tables,
            "table_count": len(tables)
        }
    
    def _backup_configs(self, backup_path: Path) -> Dict[str, Any]:
        """备份配置文件"""
        config_backup_path = backup_path / "configs"
        config_backup_path.mkdir(exist_ok=True)
        
        # 备份主配置文件
        config_files = [
            "config/config.yaml",
            "requirements.txt",
            "env.example"
        ]
        
        copied_files = []
        for config_file in config_files:
            src_path = Path(config_file)
            if src_path.exists():
                dst_path = config_backup_path / src_path.name
                shutil.copy2(src_path, dst_path)
                copied_files.append(str(dst_path))
        
        return {
            "path": str(config_backup_path),
            "files": copied_files,
            "file_count": len(copied_files)
        }
    
    def _backup_logs(self, backup_path: Path) -> Dict[str, Any]:
        """备份日志文件"""
        logs_backup_path = backup_path / "logs"
        logs_backup_path.mkdir(exist_ok=True)
        
        # 备份最近的日志文件
        log_files = list(Path("data/logs").glob("*.log")) if Path("data/logs").exists() else []
        
        copied_files = []
        for log_file in log_files[-10:]:  # 只备份最近10个日志文件
            dst_path = logs_backup_path / log_file.name
            shutil.copy2(log_file, dst_path)
            copied_files.append(str(dst_path))
        
        return {
            "path": str(logs_backup_path),
            "files": copied_files,
            "file_count": len(copied_files)
        }
    
    def _create_backup_metadata(self, backup_name: str, db_backup: Dict, config_backup: Dict, logs_backup: Dict) -> Dict[str, Any]:
        """创建备份元数据"""
        metadata = {
            "backup_name": backup_name,
            "backup_type": "full",
            "created_at": datetime.now().isoformat(),
            "database": db_backup,
            "configs": config_backup,
            "logs": logs_backup,
            "version": "1.0.0"
        }
        
        return metadata
    
    def _compress_backup(self, backup_path: Path) -> Path:
        """压缩备份目录"""
        compressed_path = self.backup_dir / f"{backup_path.name}.tar.gz"
        
        import tarfile
        with tarfile.open(compressed_path, "w:gz") as tar:
            tar.add(backup_path, arcname=backup_path.name)
        
        return compressed_path
    
    def _compress_file(self, file_path: Path) -> Path:
        """压缩单个文件"""
        compressed_path = file_path.with_suffix(file_path.suffix + '.gz')
        
        with open(file_path, 'rb') as f_in:
            with gzip.open(compressed_path, 'wb') as f_out:
                shutil.copyfileobj(f_in, f_out)
        
        return compressed_path
    
    def _get_database_config(self) -> Dict[str, Any]:
        """获取数据库配置"""
        # 这里应该从配置文件或环境变量读取
        return {
            "host": "localhost",
            "port": 5432,
            "user": "postgres",
            "database": "orionx",
            "password": "password"
        }
    
    def _get_all_tables(self) -> List[str]:
        """获取所有表名"""
        try:
            with self.db.get_cursor() as cur:
                cur.execute("""
                    SELECT table_name 
                    FROM information_schema.tables 
                    WHERE table_schema = 'public'
                    ORDER BY table_name
                """)
                return [row['table_name'] for row in cur.fetchall()]
        except Exception as e:
            logger.error(f"获取表列表失败: {e}")
            return []
    
    def _export_table_to_json(self, table_name: str, output_file: Path):
        """导出表数据到JSON"""
        try:
            with self.db.get_cursor() as cur:
                cur.execute(f"SELECT * FROM {table_name}")
                rows = cur.fetchall()
                
                # 转换为字典列表
                data = [dict(row) for row in rows]
                
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2, default=str)
                    
        except Exception as e:
            logger.error(f"导出表 {table_name} 失败: {e}")
    
    def _restore_full_backup(self, backup_path: Path) -> Dict[str, Any]:
        """恢复完整备份"""
        # 解压备份
        extract_path = backup_path.parent / backup_path.stem
        extract_path.mkdir(exist_ok=True)
        
        import tarfile
        with tarfile.open(backup_path, "r:gz") as tar:
            tar.extractall(extract_path.parent)
        
        # 恢复数据库
        db_backup_path = extract_path / "database"
        if db_backup_path.exists():
            self._restore_database_from_json(db_backup_path)
        
        # 恢复配置文件
        config_backup_path = extract_path / "configs"
        if config_backup_path.exists():
            self._restore_configs(config_backup_path)
        
        # 清理临时目录
        shutil.rmtree(extract_path)
        
        return {
            "status": "success",
            "restored_at": datetime.now().isoformat(),
            "backup_path": str(backup_path)
        }
    
    def _restore_database_backup(self, backup_path: Path) -> Dict[str, Any]:
        """恢复数据库备份"""
        # 解压备份文件
        if backup_path.suffix == '.gz':
            decompressed_path = backup_path.with_suffix('')
            with gzip.open(backup_path, 'rb') as f_in:
                with open(decompressed_path, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)
        else:
            decompressed_path = backup_path
        
        # 使用 psql 恢复数据库
        import subprocess
        
        db_config = self._get_database_config()
        
        cmd = [
            "psql",
            "-h", db_config["host"],
            "-p", str(db_config["port"]),
            "-U", db_config["user"],
            "-d", db_config["database"],
            "-f", str(decompressed_path)
        ]
        
        env = os.environ.copy()
        env["PGPASSWORD"] = db_config["password"]
        
        result = subprocess.run(cmd, env=env, capture_output=True, text=True)
        
        if result.returncode != 0:
            raise Exception(f"psql 恢复失败: {result.stderr}")
        
        # 清理临时文件
        if backup_path.suffix == '.gz':
            decompressed_path.unlink()
        
        return {
            "status": "success",
            "restored_at": datetime.now().isoformat(),
            "backup_path": str(backup_path)
        }
    
    def _restore_database_from_json(self, db_backup_path: Path):
        """从JSON文件恢复数据库"""
        for json_file in db_backup_path.glob("*.json"):
            table_name = json_file.stem
            
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if data:
                # 清空表
                with self.db.get_cursor() as cur:
                    cur.execute(f"TRUNCATE TABLE {table_name} RESTART IDENTITY CASCADE")
                    
                    # 插入数据
                    for row in data:
                        columns = list(row.keys())
                        values = list(row.values())
                        placeholders = ', '.join(['%s'] * len(columns))
                        
                        cur.execute(
                            f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({placeholders})",
                            values
                        )
    
    def _restore_configs(self, config_backup_path: Path):
        """恢复配置文件"""
        for config_file in config_backup_path.iterdir():
            if config_file.is_file():
                dst_path = Path(config_file.name)
                shutil.copy2(config_file, dst_path)


# 全局备份服务实例
backup_service = BackupService()
