"""
自定义异常类
Custom Exception Classes
"""

from typing import Optional, Dict, Any
from fastapi import HTTPException, status


class OrionXException(Exception):
    """OrionX基础异常类"""
    
    def __init__(
        self,
        message: str,
        error_code: str = "ORIONX_ERROR",
        details: Optional[Dict[str, Any]] = None,
        status_code: int = 500
    ):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        self.status_code = status_code
        super().__init__(self.message)


class DatabaseException(OrionXException):
    """数据库异常"""
    
    def __init__(
        self,
        message: str = "数据库操作失败",
        error_code: str = "DATABASE_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            details=details,
            status_code=500
        )


class ValidationException(OrionXException):
    """数据验证异常"""
    
    def __init__(
        self,
        message: str = "数据验证失败",
        error_code: str = "VALIDATION_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            details=details,
            status_code=400
        )


class AuthenticationException(OrionXException):
    """认证异常"""
    
    def __init__(
        self,
        message: str = "认证失败",
        error_code: str = "AUTHENTICATION_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            details=details,
            status_code=401
        )


class AuthorizationException(OrionXException):
    """授权异常"""
    
    def __init__(
        self,
        message: str = "权限不足",
        error_code: str = "AUTHORIZATION_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            details=details,
            status_code=403
        )


class ResourceNotFoundException(OrionXException):
    """资源未找到异常"""
    
    def __init__(
        self,
        message: str = "资源未找到",
        error_code: str = "RESOURCE_NOT_FOUND",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            details=details,
            status_code=404
        )


class ScreeningException(OrionXException):
    """筛查异常"""
    
    def __init__(
        self,
        message: str = "筛查操作失败",
        error_code: str = "SCREENING_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            details=details,
            status_code=500
        )


class DataImportException(OrionXException):
    """数据导入异常"""
    
    def __init__(
        self,
        message: str = "数据导入失败",
        error_code: str = "DATA_IMPORT_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            details=details,
            status_code=500
        )


class ConfigurationException(OrionXException):
    """配置异常"""
    
    def __init__(
        self,
        message: str = "配置错误",
        error_code: str = "CONFIGURATION_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            details=details,
            status_code=500
        )


class ExternalServiceException(OrionXException):
    """外部服务异常"""
    
    def __init__(
        self,
        message: str = "外部服务调用失败",
        error_code: str = "EXTERNAL_SERVICE_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            details=details,
            status_code=502
        )


class RateLimitException(OrionXException):
    """速率限制异常"""
    
    def __init__(
        self,
        message: str = "请求过于频繁",
        error_code: str = "RATE_LIMIT_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            details=details,
            status_code=429
        )


class BusinessLogicException(OrionXException):
    """业务逻辑异常"""
    
    def __init__(
        self,
        message: str = "业务逻辑错误",
        error_code: str = "BUSINESS_LOGIC_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            details=details,
            status_code=400
        )


# 异常到HTTP状态的映射
EXCEPTION_STATUS_MAP = {
    DatabaseException: status.HTTP_500_INTERNAL_SERVER_ERROR,
    ValidationException: status.HTTP_400_BAD_REQUEST,
    AuthenticationException: status.HTTP_401_UNAUTHORIZED,
    AuthorizationException: status.HTTP_403_FORBIDDEN,
    ResourceNotFoundException: status.HTTP_404_NOT_FOUND,
    ScreeningException: status.HTTP_500_INTERNAL_SERVER_ERROR,
    DataImportException: status.HTTP_500_INTERNAL_SERVER_ERROR,
    ConfigurationException: status.HTTP_500_INTERNAL_SERVER_ERROR,
    ExternalServiceException: status.HTTP_502_BAD_GATEWAY,
    RateLimitException: status.HTTP_429_TOO_MANY_REQUESTS,
    BusinessLogicException: status.HTTP_400_BAD_REQUEST,
}
