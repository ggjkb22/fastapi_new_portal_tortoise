## 路由与视图

from fastapi import APIRouter,Depends
from .dependencies import create_group_depends,create_user_depends,get_group_permission_depends,get_user_permission_depends,delete_group_depends,delete_user_depends
from .models import User,Group
from .schemas import UserResponse,GroupResponse,TokenResponse,GroupPermissionResponse,UserPermissionResponse
from .login.dependencies import user_login,get_current_user


auth_router = APIRouter()


## 用户
@auth_router.post('/register-user/',summary='注册用户',response_model=UserResponse)
async def register_user_route(created_user: User=Depends(create_user_depends)):
    """注册用户"""
    return created_user


@auth_router.delete('/delete-user/',summary='删除用户')
async def delete_user_route(delete_user_res: bool=Depends(delete_user_depends)):
    """删除用户"""
    return delete_user_res


@auth_router.get('/get-myself-info/',summary='查看当前用户信息',response_model=UserResponse)
async def get_myself_info(current_user: User=Depends(get_current_user)):
    """查看当前用户信息"""
    return current_user

## 用户组
@auth_router.post('/create-group/',summary='创建用户组',response_model=GroupResponse)
async def create_group_route(group: Group=Depends(create_group_depends)):
    """创建用户组"""
    return group


@auth_router.delete('/delete-group/',summary='删除用户组')
async def delete_user_route(delete_group_res: bool=Depends(delete_group_depends)):
    """删除用户组"""
    return delete_group_res


## 权限
@auth_router.post('/select-group-permissions/',summary='查看用户组权限',response_model=GroupPermissionResponse)
async def select_group_permission_route(group_permissions: GroupPermissionResponse=Depends(get_group_permission_depends)):
    """查看用户组权限"""
    return group_permissions


@auth_router.post('/select-user-permissions/',summary='查看用户权限',response_model=UserPermissionResponse)
async def select_user_permission_route(user_permissions: UserPermissionResponse=Depends(get_user_permission_depends)):
    """查看用户组权限"""
    return user_permissions


## 用户登录
@auth_router.post('/login/',summary='用户登录',response_model=TokenResponse)
async def auth_login_route(token: str=Depends(user_login)):
    """用户登录"""
    return token


