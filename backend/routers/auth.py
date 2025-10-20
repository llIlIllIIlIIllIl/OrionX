"""
用户认证API路由
User Authentication API Routes
"""

from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from loguru import logger

from backend.core.auth import auth_service, User, Token
from backend.core.exceptions import (
    AuthenticationException,
    AuthorizationException,
    ValidationException
)
from backend.services.audit_service import audit_service

router = APIRouter(prefix="/auth", tags=["Authentication"])
security = HTTPBearer()


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> User:
    """获取当前用户"""
    try:
        token = credentials.credentials
        payload = auth_service.verify_token(token)
        user_id = payload.get("sub")
        
        if not user_id:
            raise AuthenticationException("无效的令牌")
        
        user = auth_service.get_user_by_id(user_id)
        if not user:
            raise AuthenticationException("用户不存在")
        
        if not user.is_active:
            raise AuthenticationException("用户已被停用")
        
        return user
        
    except Exception as e:
        logger.error(f"获取当前用户失败: {e}")
        raise AuthenticationException(f"获取当前用户失败: {e}")


def require_permission(permission: str):
    """权限检查装饰器"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            # 这里需要从请求中获取当前用户
            # 实际实现中需要结合FastAPI的依赖注入
            pass
        return wrapper
    return decorator


@router.post(
    "/login",
    summary="用户登录",
    description="用户登录获取访问令牌"
)
async def login(
    username: str,
    password: str,
    request: Optional[Dict[str, Any]] = None
):
    """
    用户登录
    
    - **username**: 用户名
    - **password**: 密码
    
    Returns:
        dict: 访问令牌和用户信息
    """
    try:
        # 认证用户
        user = auth_service.authenticate_user(username, password)
        if not user:
            raise AuthenticationException("用户名或密码错误")
        
        # 创建访问令牌
        access_token = auth_service.create_access_token(
            data={"sub": user.id, "username": user.username}
        )
        
        # 创建刷新令牌
        refresh_token = auth_service.create_refresh_token(
            data={"sub": user.id, "username": user.username}
        )
        
        # 记录审计日志
        audit_service.log_user_authentication(
            user_id=user.id,
            action="login",
            success=True,
            ip_address=request.get('client_ip') if request else None,
            user_agent=request.get('user_agent') if request else None
        )
        
        return {
            "status": "success",
            "data": {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "bearer",
                "expires_in": auth_service.access_token_expire_minutes * 60,
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "full_name": user.full_name,
                    "is_admin": user.is_admin,
                    "roles": user.roles
                }
            },
            "message": "登录成功"
        }
        
    except AuthenticationException:
        # 记录失败的登录尝试
        audit_service.log_user_authentication(
            user_id=username,
            action="login",
            success=False,
            ip_address=request.get('client_ip') if request else None,
            user_agent=request.get('user_agent') if request else None
        )
        raise
    except Exception as e:
        logger.error(f"用户登录失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/logout",
    summary="用户登出",
    description="用户登出并失效令牌"
)
async def logout(
    current_user: User = Depends(get_current_user),
    request: Optional[Dict[str, Any]] = None
):
    """
    用户登出
    
    Returns:
        dict: 登出结果
    """
    try:
        # 记录审计日志
        audit_service.log_user_authentication(
            user_id=current_user.id,
            action="logout",
            success=True,
            ip_address=request.get('client_ip') if request else None,
            user_agent=request.get('user_agent') if request else None
        )
        
        return {
            "status": "success",
            "message": "登出成功"
        }
        
    except Exception as e:
        logger.error(f"用户登出失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/register",
    summary="用户注册",
    description="注册新用户"
)
async def register(
    username: str,
    email: str,
    password: str,
    full_name: str,
    request: Optional[Dict[str, Any]] = None
):
    """
    用户注册
    
    - **username**: 用户名
    - **email**: 邮箱
    - **password**: 密码
    - **full_name**: 全名
    
    Returns:
        dict: 注册结果
    """
    try:
        # 创建用户
        user = auth_service.create_user(
            username=username,
            email=email,
            password=password,
            full_name=full_name
        )
        
        # 记录审计日志
        audit_service.log_system_action(
            action="USER_REGISTERED",
            details={
                "user_id": user.id,
                "username": user.username,
                "email": user.email,
                "registration_time": datetime.now().isoformat()
            },
            risk_level="LOW"
        )
        
        return {
            "status": "success",
            "data": {
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "full_name": user.full_name,
                    "is_admin": user.is_admin,
                    "roles": user.roles
                }
            },
            "message": "用户注册成功"
        }
        
    except ValidationException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"用户注册失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/me",
    summary="获取当前用户信息",
    description="获取当前登录用户的信息"
)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """
    获取当前用户信息
    
    Returns:
        dict: 用户信息
    """
    try:
        return {
            "status": "success",
            "data": {
                "user": {
                    "id": current_user.id,
                    "username": current_user.username,
                    "email": current_user.email,
                    "full_name": current_user.full_name,
                    "is_admin": current_user.is_admin,
                    "roles": current_user.roles,
                    "created_at": current_user.created_at.isoformat(),
                    "last_login": current_user.last_login.isoformat() if current_user.last_login else None
                }
            },
            "message": "用户信息获取成功"
        }
        
    except Exception as e:
        logger.error(f"获取用户信息失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put(
    "/password",
    summary="修改密码",
    description="修改用户密码"
)
async def change_password(
    old_password: str,
    new_password: str,
    current_user: User = Depends(get_current_user)
):
    """
    修改密码
    
    - **old_password**: 旧密码
    - **new_password**: 新密码
    
    Returns:
        dict: 修改结果
    """
    try:
        # 修改密码
        success = auth_service.update_user_password(
            user_id=current_user.id,
            old_password=old_password,
            new_password=new_password
        )
        
        if success:
            # 记录审计日志
            audit_service.log_system_action(
                action="PASSWORD_CHANGED",
                details={
                    "user_id": current_user.id,
                    "username": current_user.username,
                    "change_time": datetime.now().isoformat()
                },
                user_id=current_user.id,
                risk_level="MEDIUM"
            )
            
            return {
                "status": "success",
                "message": "密码修改成功"
            }
        else:
            raise HTTPException(status_code=400, detail="密码修改失败")
            
    except AuthenticationException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"修改密码失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/permissions",
    summary="获取用户权限",
    description="获取当前用户的权限列表"
)
async def get_user_permissions(
    current_user: User = Depends(get_current_user)
):
    """
    获取用户权限
    
    Returns:
        dict: 权限列表
    """
    try:
        # 定义所有权限
        all_permissions = [
            "screening:read",
            "screening:write",
            "audit:read",
            "audit:write",
            "reports:read",
            "reports:write",
            "users:read",
            "users:write",
            "system:read",
            "system:write"
        ]
        
        # 检查用户权限
        user_permissions = []
        for permission in all_permissions:
            if auth_service.check_permission(current_user, permission):
                user_permissions.append(permission)
        
        return {
            "status": "success",
            "data": {
                "permissions": user_permissions,
                "is_admin": current_user.is_admin,
                "roles": current_user.roles
            },
            "message": "权限获取成功"
        }
        
    except Exception as e:
        logger.error(f"获取用户权限失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
