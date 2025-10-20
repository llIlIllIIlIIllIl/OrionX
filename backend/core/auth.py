"""
用户认证和授权模块
User Authentication and Authorization Module
"""

import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from jose import JWTError, jwt
from passlib.context import CryptContext
from loguru import logger

from backend.database.connection import db_manager
from backend.core.config import settings
from backend.core.exceptions import (
    AuthenticationException,
    AuthorizationException,
    ValidationException
)


@dataclass
class User:
    """用户模型"""
    id: str
    username: str
    email: str
    full_name: str
    is_active: bool
    is_admin: bool
    roles: List[str]
    created_at: datetime
    last_login: Optional[datetime] = None


@dataclass
class Token:
    """访问令牌"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 3600


class AuthService:
    """认证服务"""
    
    def __init__(self):
        """初始化认证服务"""
        self.db = db_manager
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        self.secret_key = settings.secret_key
        self.algorithm = "HS256"
        self.access_token_expire_minutes = 30
        self.refresh_token_expire_days = 7
    
    def hash_password(self, password: str) -> str:
        """哈希密码"""
        return self.pwd_context.hash(password)
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """验证密码"""
        return self.pwd_context.verify(plain_password, hashed_password)
    
    def create_access_token(self, data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        """创建访问令牌"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def create_refresh_token(self, data: Dict[str, Any]) -> str:
        """创建刷新令牌"""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(days=self.refresh_token_expire_days)
        to_encode.update({"exp": expire, "type": "refresh"})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Dict[str, Any]:
        """验证令牌"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except JWTError as e:
            raise AuthenticationException(f"令牌验证失败: {e}")
    
    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        """认证用户"""
        try:
            with self.db.get_cursor() as cur:
                cur.execute("""
                    SELECT id, username, email, full_name, password_hash, 
                           is_active, is_admin, roles, created_at, last_login
                    FROM users 
                    WHERE username = %s AND is_active = TRUE
                """, (username,))
                user_data = cur.fetchone()
                
                if not user_data:
                    return None
                
                if not self.verify_password(password, user_data['password_hash']):
                    return None
                
                # 更新最后登录时间
                cur.execute("""
                    UPDATE users 
                    SET last_login = %s 
                    WHERE id = %s
                """, (datetime.now(), user_data['id']))
                
                return User(
                    id=user_data['id'],
                    username=user_data['username'],
                    email=user_data['email'],
                    full_name=user_data['full_name'],
                    is_active=user_data['is_active'],
                    is_admin=user_data['is_admin'],
                    roles=user_data['roles'] or [],
                    created_at=user_data['created_at'],
                    last_login=datetime.now()
                )
                
        except Exception as e:
            logger.error(f"用户认证失败: {e}")
            raise AuthenticationException(f"用户认证失败: {e}")
    
    def create_user(
        self,
        username: str,
        email: str,
        password: str,
        full_name: str,
        is_admin: bool = False,
        roles: List[str] = None
    ) -> User:
        """创建用户"""
        try:
            # 检查用户名是否已存在
            with self.db.get_cursor() as cur:
                cur.execute("SELECT id FROM users WHERE username = %s", (username,))
                if cur.fetchone():
                    raise ValidationException("用户名已存在")
                
                # 检查邮箱是否已存在
                cur.execute("SELECT id FROM users WHERE email = %s", (email,))
                if cur.fetchone():
                    raise ValidationException("邮箱已存在")
                
                # 创建用户
                user_id = secrets.token_urlsafe(32)
                password_hash = self.hash_password(password)
                roles = roles or ["user"]
                
                cur.execute("""
                    INSERT INTO users (
                        id, username, email, password_hash, full_name,
                        is_active, is_admin, roles, created_at
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    user_id, username, email, password_hash, full_name,
                    True, is_admin, roles, datetime.now()
                ))
                
                return User(
                    id=user_id,
                    username=username,
                    email=email,
                    full_name=full_name,
                    is_active=True,
                    is_admin=is_admin,
                    roles=roles,
                    created_at=datetime.now()
                )
                
        except ValidationException:
            raise
        except Exception as e:
            logger.error(f"创建用户失败: {e}")
            raise AuthenticationException(f"创建用户失败: {e}")
    
    def get_user_by_id(self, user_id: str) -> Optional[User]:
        """根据ID获取用户"""
        try:
            with self.db.get_cursor() as cur:
                cur.execute("""
                    SELECT id, username, email, full_name, is_active, is_admin, 
                           roles, created_at, last_login
                    FROM users 
                    WHERE id = %s
                """, (user_id,))
                user_data = cur.fetchone()
                
                if not user_data:
                    return None
                
                return User(
                    id=user_data['id'],
                    username=user_data['username'],
                    email=user_data['email'],
                    full_name=user_data['full_name'],
                    is_active=user_data['is_active'],
                    is_admin=user_data['is_admin'],
                    roles=user_data['roles'] or [],
                    created_at=user_data['created_at'],
                    last_login=user_data['last_login']
                )
                
        except Exception as e:
            logger.error(f"获取用户失败: {e}")
            raise AuthenticationException(f"获取用户失败: {e}")
    
    def update_user_password(self, user_id: str, old_password: str, new_password: str) -> bool:
        """更新用户密码"""
        try:
            with self.db.get_cursor() as cur:
                # 获取当前密码哈希
                cur.execute("SELECT password_hash FROM users WHERE id = %s", (user_id,))
                user_data = cur.fetchone()
                
                if not user_data:
                    raise AuthenticationException("用户不存在")
                
                # 验证旧密码
                if not self.verify_password(old_password, user_data['password_hash']):
                    raise AuthenticationException("旧密码错误")
                
                # 更新密码
                new_password_hash = self.hash_password(new_password)
                cur.execute("""
                    UPDATE users 
                    SET password_hash = %s, updated_at = %s 
                    WHERE id = %s
                """, (new_password_hash, datetime.now(), user_id))
                
                return True
                
        except AuthenticationException:
            raise
        except Exception as e:
            logger.error(f"更新用户密码失败: {e}")
            raise AuthenticationException(f"更新用户密码失败: {e}")
    
    def deactivate_user(self, user_id: str) -> bool:
        """停用用户"""
        try:
            with self.db.get_cursor() as cur:
                cur.execute("""
                    UPDATE users 
                    SET is_active = FALSE, updated_at = %s 
                    WHERE id = %s
                """, (datetime.now(), user_id))
                
                return True
                
        except Exception as e:
            logger.error(f"停用用户失败: {e}")
            raise AuthenticationException(f"停用用户失败: {e}")
    
    def check_permission(self, user: User, permission: str) -> bool:
        """检查用户权限"""
        # 管理员拥有所有权限
        if user.is_admin:
            return True
        
        # 检查角色权限
        role_permissions = {
            "admin": ["*"],  # 管理员拥有所有权限
            "screener": ["screening:read", "screening:write", "audit:read"],
            "auditor": ["audit:read", "audit:write", "reports:read"],
            "user": ["screening:read", "profile:read", "profile:write"]
        }
        
        user_permissions = set()
        for role in user.roles:
            if role in role_permissions:
                user_permissions.update(role_permissions[role])
        
        # 检查通配符权限
        if "*" in user_permissions:
            return True
        
        # 检查具体权限
        return permission in user_permissions
    
    def require_permission(self, permission: str):
        """权限装饰器"""
        def decorator(func):
            def wrapper(*args, **kwargs):
                # 这里需要从请求中获取当前用户
                # 实际实现中需要从JWT令牌中解析用户信息
                # 这里只是示例，实际使用时需要结合FastAPI的依赖注入
                pass
            return wrapper
        return decorator


# 全局认证服务实例
auth_service = AuthService()
