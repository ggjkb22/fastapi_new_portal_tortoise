## 路由与视图

from fastapi import APIRouter,Depends
from .dependencies import create_group_depends,create_user_depends
from .models import User,Group
from .schemas import UserResponse,GroupResponse,TokenResponse
from .login.dependencies import user_login,get_current_user


auth_router = APIRouter()


## 用户
@auth_router.post('/register-user/',response_model=UserResponse)
async def register_user_route(current_user: User=Depends(get_current_user),created_user: User=Depends(create_user_depends)):
    # await asyncio.sleep(5)
    return created_user

## 用户组
@auth_router.post('/create-group/',response_model=GroupResponse)
async def create_group_route(group: Group=Depends(create_group_depends)):
    # await asyncio.sleep(5)
    return group


## 用户登录
@auth_router.post('/login/',response_model=TokenResponse)
async def auth_login_route(token: str=Depends(user_login)):
    return token

