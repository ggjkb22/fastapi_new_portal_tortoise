from typing import List
from fastapi import Depends, APIRouter
from auth.models import User, Group
from auth.schemas.user import UserResponse, MyselfResponse, UsersResponse, GroupUsersResponse
from auth.schemas.group import GroupResponse, GroupInfoResponse
from auth.schemas.permission import GroupPermissionResponse, UserPermissionResponse
from auth.schemas.login import TokenResponse, CaptchaResponse
from auth.dependencies.user import create_user_depends, delete_users_depends, modify_myself_depends, \
    modify_user_depends, get_myself_info_depends, get_user_info_depends, get_user_range_depends
from auth.dependencies.group import create_group_depends, delete_groups_depends, modify_group_depends, \
    get_group_info_depends, get_group_range_depends, get_group_users_depends
from auth.dependencies.permission import get_group_permission_depends, get_user_permission_depends
from auth.dependencies.login import user_login, get_login_captcha_depends, user_no_captcha_login

auth_router = APIRouter()


# 用户
# 增
@auth_router.post('/register-user/', summary='创建用户', response_model=UserResponse)
async def register_user_route(created_user_res: User = Depends(create_user_depends)):
    """创建用户"""
    return created_user_res


# 删
@auth_router.delete('/delete-users/', summary='删除用户(单个或多个)')
async def delete_users_route(delete_users_res: int = Depends(delete_users_depends)):
    """删除用户(单个或多个)"""
    return delete_users_res


# 改
@auth_router.put('/modify-myself/', summary='修改当前用户信息')
async def modify_myself_route(modified_myself_res: User = Depends(modify_myself_depends)):
    """修改当前用户信息"""
    return modified_myself_res


@auth_router.put('/modify-user/', summary='修改用户')
async def modify_user_route(modified_user_res: User = Depends(modify_user_depends)):
    """修改用户"""
    return modified_user_res


# 查
@auth_router.get('/get-myself-info/', summary='查看当前用户信息', response_model=MyselfResponse)
async def get_myself_info_route(current_user_info: User = Depends(get_myself_info_depends)):
    """查看当前用户信息"""
    return current_user_info


@auth_router.get('/get-user-info/', summary='查看指定用户信息', response_model=MyselfResponse)
async def get_user_info_route(user_info: User = Depends(get_user_info_depends)):
    """查看指定用户信息"""
    return user_info


@auth_router.get('/get-users/', summary='查看完整用户列表', response_model=UsersResponse)
async def get_users_route(users: List[User] = Depends(get_user_range_depends)):
    """获取用户列表(分页)"""
    return users


# 用户组
# 增
@auth_router.post('/create-group/', summary='创建用户组', response_model=GroupResponse)
async def create_group_route(group: Group = Depends(create_group_depends)):
    """创建用户组"""
    return group


# 删
@auth_router.delete('/delete-groups/', summary='删除用户组(单个或多个)')
async def delete_groups_route(delete_groups_res: int = Depends(delete_groups_depends)):
    """删除用户组(单个或多个)"""
    return delete_groups_res


# 改
@auth_router.put('/modify-group/', summary='修改用户组信息')
async def modify_group_route(modified_group_res: Group = Depends(modify_group_depends)):
    """修改用户组"""
    return modified_group_res


# 查
@auth_router.get('/get-group-info/', summary='查看指定用户组信息', response_model=GroupInfoResponse)
async def get_user_info_route(group_info: User = Depends(get_group_info_depends)):
    """查看指定用户组信息"""
    return group_info


@auth_router.get('/get-group-users/', summary='查看指定用户组下的所有用户信息', response_model=GroupUsersResponse)
async def get_group_users_route(group_users: GroupUsersResponse = Depends(get_group_users_depends)):
    """查看指定用户组下的所有用户信息"""
    return group_users


@auth_router.get('/get-groups/', summary='查看完整用户组列表', response_model=List[GroupResponse])
async def get_groups_route(groups: List[Group] = Depends(get_group_range_depends)):
    """获取用户组列表(分页)"""
    return groups


# 权限
# 查
# @auth_router.post('/select-group-permissions/', summary='查看用户组权限', response_model=GroupPermissionResponse)
# async def select_group_permission_route(
#         group_permissions: GroupPermissionResponse = Depends(get_group_permission_depends)):
#     """查看用户组权限"""
#     return group_permissions
# 
# 
# @auth_router.post('/select-user-permissions/', summary='查看用户权限', response_model=UserPermissionResponse)
# async def select_user_permission_route(user_permissions: UserPermissionResponse = Depends(get_user_permission_depends)):
#     """查看用户组权限"""
#     return user_permissions


# 用户登录
@auth_router.post('/login/', summary='用户登录', response_model=TokenResponse)
async def auth_login_route(token: str = Depends(user_login)):
    """用户登录"""
    return token


@auth_router.get('/get-captcha/', summary='获取登录验证码', response_model=CaptchaResponse)
async def get_login_captcha_route(captcha: str = Depends(get_login_captcha_depends)):
    """获取登录验证码"""
    return captcha


@auth_router.post('/no-captcha-login/', summary='用户登录(无需验证码版本)', response_model=TokenResponse)
async def auth_no_catpcha_login_route(token: str = Depends(user_no_captcha_login)):
    """用户登录(无需验证码版本)"""
    return token






