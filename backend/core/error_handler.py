"""
全局错误处理器
Global Error Handler
"""

import traceback
from typing import Union, Dict, Any
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from loguru import logger

from backend.core.exceptions import (
    OrionXException,
    DatabaseException,
    ValidationException,
    AuthenticationException,
    AuthorizationException,
    ResourceNotFoundException,
    ScreeningException,
    DataImportException,
    ConfigurationException,
    ExternalServiceException,
    RateLimitException,
    BusinessLogicException,
    EXCEPTION_STATUS_MAP
)
from backend.services.audit_service import audit_service


class ErrorHandler:
    """错误处理器"""
    
    def __init__(self):
        """初始化错误处理器"""
        self.audit_service = audit_service
    
    def create_error_response(
        self,
        status_code: int,
        message: str,
        error_code: str = "UNKNOWN_ERROR",
        details: Dict[str, Any] = None,
        request_id: str = None
    ) -> JSONResponse:
        """
        创建标准错误响应
        
        Args:
            status_code: HTTP状态码
            message: 错误消息
            error_code: 错误代码
            details: 详细信息
            request_id: 请求ID
            
        Returns:
            JSONResponse: 错误响应
        """
        error_response = {
            "status": "error",
            "error_code": error_code,
            "message": message,
            "details": details or {},
            "request_id": request_id
        }
        
        return JSONResponse(
            status_code=status_code,
            content=error_response
        )
    
    async def handle_orionx_exception(
        self,
        request: Request,
        exc: OrionXException
    ) -> JSONResponse:
        """处理OrionX自定义异常"""
        try:
            # 记录审计日志
            self.audit_service.log_system_action(
                action="ERROR_OCCURRED",
                details={
                    "error_type": "OrionXException",
                    "error_code": exc.error_code,
                    "error_message": exc.message,
                    "request_path": str(request.url),
                    "request_method": request.method,
                    "client_ip": request.client.host if request.client else None
                },
                risk_level="HIGH"
            )
            
            # 记录错误日志
            logger.error(f"OrionX异常: {exc.error_code} - {exc.message}")
            logger.error(f"请求路径: {request.url}")
            logger.error(f"异常详情: {exc.details}")
            
            return self.create_error_response(
                status_code=exc.status_code,
                message=exc.message,
                error_code=exc.error_code,
                details=exc.details
            )
            
        except Exception as e:
            logger.error(f"处理OrionX异常时发生错误: {e}")
            return self.create_error_response(
                status_code=500,
                message="内部服务器错误",
                error_code="INTERNAL_ERROR"
            )
    
    async def handle_http_exception(
        self,
        request: Request,
        exc: HTTPException
    ) -> JSONResponse:
        """处理HTTP异常"""
        try:
            # 记录审计日志
            self.audit_service.log_system_action(
                action="HTTP_ERROR",
                details={
                    "status_code": exc.status_code,
                    "detail": exc.detail,
                    "request_path": str(request.url),
                    "request_method": request.method,
                    "client_ip": request.client.host if request.client else None
                },
                risk_level="MEDIUM" if exc.status_code < 500 else "HIGH"
            )
            
            logger.warning(f"HTTP异常: {exc.status_code} - {exc.detail}")
            
            return self.create_error_response(
                status_code=exc.status_code,
                message=str(exc.detail),
                error_code=f"HTTP_{exc.status_code}"
            )
            
        except Exception as e:
            logger.error(f"处理HTTP异常时发生错误: {e}")
            return self.create_error_response(
                status_code=500,
                message="内部服务器错误",
                error_code="INTERNAL_ERROR"
            )
    
    async def handle_validation_error(
        self,
        request: Request,
        exc: RequestValidationError
    ) -> JSONResponse:
        """处理请求验证错误"""
        try:
            # 记录审计日志
            self.audit_service.log_system_action(
                action="VALIDATION_ERROR",
                details={
                    "validation_errors": exc.errors(),
                    "request_path": str(request.url),
                    "request_method": request.method,
                    "client_ip": request.client.host if request.client else None
                },
                risk_level="LOW"
            )
            
            logger.warning(f"请求验证错误: {exc.errors()}")
            
            return self.create_error_response(
                status_code=422,
                message="请求数据验证失败",
                error_code="VALIDATION_ERROR",
                details={"validation_errors": exc.errors()}
            )
            
        except Exception as e:
            logger.error(f"处理验证错误时发生错误: {e}")
            return self.create_error_response(
                status_code=500,
                message="内部服务器错误",
                error_code="INTERNAL_ERROR"
            )
    
    async def handle_general_exception(
        self,
        request: Request,
        exc: Exception
    ) -> JSONResponse:
        """处理通用异常"""
        try:
            # 记录审计日志
            self.audit_service.log_system_action(
                action="UNHANDLED_EXCEPTION",
                details={
                    "exception_type": type(exc).__name__,
                    "exception_message": str(exc),
                    "request_path": str(request.url),
                    "request_method": request.method,
                    "client_ip": request.client.host if request.client else None,
                    "traceback": traceback.format_exc()
                },
                risk_level="CRITICAL"
            )
            
            # 记录错误日志
            logger.error(f"未处理的异常: {type(exc).__name__} - {str(exc)}")
            logger.error(f"请求路径: {request.url}")
            logger.error(f"异常堆栈: {traceback.format_exc()}")
            
            return self.create_error_response(
                status_code=500,
                message="内部服务器错误",
                error_code="INTERNAL_ERROR",
                details={
                    "exception_type": type(exc).__name__,
                    "message": "系统内部错误，请联系管理员"
                }
            )
            
        except Exception as e:
            logger.error(f"处理通用异常时发生错误: {e}")
            return self.create_error_response(
                status_code=500,
                message="内部服务器错误",
                error_code="INTERNAL_ERROR"
            )
    
    def register_handlers(self, app):
        """注册异常处理器到FastAPI应用"""
        
        # 注册OrionX自定义异常处理器
        app.add_exception_handler(OrionXException, self.handle_orionx_exception)
        app.add_exception_handler(DatabaseException, self.handle_orionx_exception)
        app.add_exception_handler(ValidationException, self.handle_orionx_exception)
        app.add_exception_handler(AuthenticationException, self.handle_orionx_exception)
        app.add_exception_handler(AuthorizationException, self.handle_orionx_exception)
        app.add_exception_handler(ResourceNotFoundException, self.handle_orionx_exception)
        app.add_exception_handler(ScreeningException, self.handle_orionx_exception)
        app.add_exception_handler(DataImportException, self.handle_orionx_exception)
        app.add_exception_handler(ConfigurationException, self.handle_orionx_exception)
        app.add_exception_handler(ExternalServiceException, self.handle_orionx_exception)
        app.add_exception_handler(RateLimitException, self.handle_orionx_exception)
        app.add_exception_handler(BusinessLogicException, self.handle_orionx_exception)
        
        # 注册HTTP异常处理器
        app.add_exception_handler(HTTPException, self.handle_http_exception)
        app.add_exception_handler(StarletteHTTPException, self.handle_http_exception)
        
        # 注册验证错误处理器
        app.add_exception_handler(RequestValidationError, self.handle_validation_error)
        
        # 注册通用异常处理器
        app.add_exception_handler(Exception, self.handle_general_exception)


# 全局错误处理器实例
error_handler = ErrorHandler()
