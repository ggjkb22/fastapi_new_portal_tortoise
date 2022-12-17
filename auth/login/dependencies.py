## 用于登录验证

from typing import Dict,Optional
from datetime import datetime,timedelta
from jose import jwt,JWTError
from fastapi import Depends,HTTPException,status
from ..curd import get_user
from ..models import User
from app.settings import get_settings

## 获取配置
settings = get_settings()

## 用户验证相关
async def authenticate_user(username:str,password:str):
    """验证用户密码的依赖"""
    user = await get_user(username=username)
    if (user is None) or not user.check_password(password):
        return False
    return user


def create_access_token(data: Dict):
    """根据auth/login视图提供的payload,创建Token令牌"""
    ## 浅拷贝payload
    new_data = data.copy()
    ## 给令牌的payload中加上过期时间
    expires = datetime.now() + timedelta(seconds=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    new_data.update({"exp":expires})
    ## 编码为jwt
    encoded_jwt = jwt.encode(new_data,settings.JWT_SECRET_KEY,algorithm=settings.JWT_ALGORITHM)
    return encoded_jwt


async def get_current_user(token: str=Depends(settings.JWT_AUTH_SCHEMA)):
    """获取当前登录的用户的依赖"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="令牌验证错误",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        username = payload.get('sub')
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = await get_user(username=username)
    if user is None:
        raise credentials_exception
    return user


async def user_login(user: User=Depends(authenticate_user)):
    """用户登录并生成JWT的依赖"""
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )