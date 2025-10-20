"""
配置管理模块
Configuration Management Module
"""

import yaml
from pathlib import Path
from typing import Any, Optional, List
from pydantic_settings import BaseSettings
from pydantic import Field
from loguru import logger


class Settings(BaseSettings):
    """应用配置"""
    
    # API 配置
    api_title: str = "OrionX API"
    api_version: str = "1.0.0"
    api_prefix: str = "/api/v1"
    
    # 服务器配置
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False
    reload: bool = False
    
    # 数据库配置
    db_host: str = Field(default="localhost", env="DB_HOST")
    db_port: int = Field(default=5432, env="DB_PORT")
    db_name: str = Field(default="orionx", env="DB_NAME")
    db_user: str = Field(default="postgres", env="DB_USER")
    db_password: str = Field(default="", env="DB_PASSWORD")
    db_pool_min: int = 2
    db_pool_max: int = 10
    
    # CORS 配置（Python 3.9+ 兼容类型注解）
    cors_origins: List[str] = ["http://localhost:8501", "http://localhost:3000"]
    cors_credentials: bool = True
    cors_methods: List[str] = ["*"]
    cors_headers: List[str] = ["*"]
    
    # 日志配置
    log_level: str = "INFO"
    log_file: str = "data/logs/backend.log"
    
    # 安全配置
    secret_key: str = Field(default="", env="SECRET_KEY")

    # OFAC 配置
    ofac_data_dir: str = "data/ofac"
    ofac_download_timeout: int = 300
    ofac_validate_xsd: bool = True
    
    # 筛查配置
    screening_default_threshold: int = 85
    screening_enable_fuzzy: bool = True
    screening_enable_phonetic: bool = True
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "allow"  # 允许额外的环境变量


# 全局配置实例
settings = Settings()


def load_yaml_config(config_path: str = "config/config.yaml") -> dict:
    """
    加载 YAML 配置文件
    
    Args:
        config_path: 配置文件路径
    
    Returns:
        配置字典
    """
    config_file = Path(config_path)
    
    if not config_file.exists():
        logger.warning(f"配置文件不存在: {config_path}")
        return {}
    
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
            logger.info(f"已加载配置文件: {config_path}")
            return config or {}
    except Exception as e:
        logger.error(f"加载配置文件失败: {e}")
        return {}


def get_value(key: str, default: Any = None, config: Optional[dict] = None) -> Any:
    """
    从配置中获取值（支持点分隔的层级键）
    
    Args:
        key: 配置键，支持点分隔的层级结构，如 'database.postgresql.host'
        default: 默认值
        config: 配置字典，如果为None则加载默认配置
    
    Returns:
        配置值
    
    示例:
        get_value('database.postgresql.host', 'localhost')
        get_value('ofac.download.timeout', 300)
    """
    if config is None:
        config = load_yaml_config()
    
    keys = key.split('.')
    value = config
    
    try:
        for k in keys:
            value = value[k]
        return value
    except (KeyError, TypeError):
        return default

