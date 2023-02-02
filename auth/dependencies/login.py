# 用于登录验证

import time
from typing import Dict
from jose import jwt, JWTError
from fastapi import Depends, HTTPException, status, Request, Form, Header
from fastapi.security import OAuth2PasswordRequestForm
from auth.curd.user import get_user
from auth.curd import login as login_curd
from auth.schemas.login import TokenResponse
from app.settings import get_settings

# 获取配置
settings = get_settings()


# 用户验证相关
async def _authenticate_user(username: str, password: str):
    """验证用户密码的依赖"""
    user = await get_user(username=username)
    if (user is None) or user.check_password(password) is False:
        return False
    return user


def _create_access_token(data: Dict):
    """根据auth/login视图提供的payload,创建Token令牌"""
    # 浅拷贝payload
    new_data = data.copy()
    # 给令牌的payload中加上过期时间的时间戳
    expires = int(time.time()) + settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES
    new_data.update({"exp": expires})
    # 编码为jwt
    encoded_jwt = jwt.encode(new_data, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return encoded_jwt


async def user_login(request: Request,
                     form_data: OAuth2PasswordRequestForm = Depends(),
                     captcha_value: str = Form(),
                     captcha_key: str = Header()
                     ):
    """用户登录并生成JWT的依赖"""
    captcha_redis = request.app.state.captcha_redis
    check_result = await login_curd.check_login_captcha(redis=captcha_redis, captcha_key=captcha_key,
                                                        captcha_value=captcha_value)
    user = await _authenticate_user(username=form_data.username, password=form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    # 如果验证成功,则创建Token并返回(payload中有用户名和过期时间)
    data = {"sub": user.username}
    access_token = _create_access_token(data=data)
    token = TokenResponse(access_token=access_token, token_type="bearer")
    return token


async def user_no_captcha_login(form_data: OAuth2PasswordRequestForm = Depends()):
    """用户登录并生成JWT的依赖(无需验证码版本,用于docs测试)"""
    user = await _authenticate_user(username=form_data.username, password=form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    # 如果验证成功,则创建Token并返回(payload中有用户名和过期时间)
    data = {"sub": user.username}
    access_token = _create_access_token(data=data)
    token = TokenResponse(access_token=access_token, token_type="bearer")
    return token


async def get_current_user(token: str = Depends(settings.JWT_AUTH_SCHEMA)):
    """
    获取当前登录的用户的依赖
        1.通过OAuth2PasswordBearer获取
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="令牌验证错误",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        expires = payload.get('exp')
        now_datetime = int(time.time())
        username = payload.get('sub')
        if username is None or now_datetime > expires:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = await get_user(username=username)
    if user is None:
        raise credentials_exception
    return user


async def get_login_captcha_depends(request: Request):
    """获取登录验证码的依赖项"""
    captcha_result = await login_curd.get_login_captcha(request.app)
    return captcha_result
