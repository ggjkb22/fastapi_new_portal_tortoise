## 路由与视图

from fastapi import APIRouter,Depends
from .dependencies import create_group_depends,create_user_depends
from .models import User,Group,UserGroupRel
from .schemas import UserResponse,GroupResponse,TokenResponse
from .login.dependencies import user_login,get_current_user


auth_router = APIRouter()


## 用户
@auth_router.post('/register-user/',summary='注册用户',response_model=UserResponse)
async def register_user_route(created_user: User=Depends(create_user_depends)):
    """注册用户"""
    # await asyncio.sleep(5)
    return created_user

@auth_router.get('/get-myself-info/',summary='查看当前用户信息',response_model=UserResponse)
async def get_myself_info(current_user: User=Depends(get_current_user)):
    """查看当前用户信息"""
    return current_user


@auth_router.delete('/delete-user/',summary='删除用户',response_model=UserResponse)
async def delete_user_route():
    """删除用户"""
    pass
    


## 用户组
@auth_router.post('/create-group/',summary='创建用户组',response_model=GroupResponse)
async def create_group_route(group: Group=Depends(create_group_depends)):
    """创建用户组"""
    return group


## 用户登录
@auth_router.post('/login/',summary='用户登录',response_model=TokenResponse)
async def auth_login_route(token: str=Depends(user_login)):
    """用户登录"""
    return token

