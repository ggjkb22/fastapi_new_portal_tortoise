## 数据库curd逻辑
from jose import jwt,JWTError
from typing import Optional,Union
from tortoise.expressions import Q,F
from .models import User,Permission,Group,UserGroupRel,UserPermissionRel,GroupPermissionRel
from .schemas import UserCreate,GroupCreate,PermissionCreate


## curd 逻辑功能封装
## 用户
## 异常类
class UserNotFindException(Exception):
    """未找到用户的异常类"""
    pass

class UserExistException(Exception):
    """用户已存在的异常类"""
    pass

## CURD
async def get_user(user_id: Optional[int]=None,username: Optional[str]=None) -> User:
    """获取单个用户信息"""
    if user_id is None and username is None:
        raise UserNotFindException('未提供查询参数')
    db_query = await User.get_or_none(Q(id=user_id) | Q(username=username))
    return db_query

async def create_user(user_create_data: UserCreate) -> User:
    """创建单个用户"""
    if await get_user(username=user_create_data.username):
        raise UserExistException("该用户已存在")
    user = await User.create(username=user_create_data.username,description=user_create_data.description)
    user.password = user_create_data.password
    
    ## 添加用户的用户组与权限
    groups_list = [Q(id=group_id) for group_id in user_create_data.groups]
    groups = await Group.filter(*groups_list,join_type='OR').all()
    user.groups = groups
    permission_list = [Q(id=permission_id) for permission_id,_ in user_create_data.permissions]
    permissions = await Permission.filter(*permission_list,join_type='OR').all()
    for permission in permissions:
        for permission_id,permission_level in user_create_data.permissions:
            if permission.id == permission_id:
                user_permission_rel = await UserPermissionRel.create(permission_level=permission_level)
                user_permission_rel.user = user
                user_permission_rel.permission = permission
                await user_permission_rel.save()
    await user.save()
    return user


async def authenticate_user(username:str,password:str):
    """验证用户密码"""
    user = await get_user(username=username)
    if (user is None) or not user.check_password(password):
        return False
    return user
    

    
## 用户组
## 异常类
class GroupNotFindException(Exception):
    """未找到用户组的异常类"""
    pass

class GroupExistException(Exception):
    """用户组已存在的异常类"""
    pass


## CURD
async def get_group(group_id: Optional[int]=None,group_name: Optional[str]=None) -> Group:
    """获取单个用户组"""
    if group_id is None and group_name is None:
        raise GroupNotFindException('未提供查询参数')
    db_query = await Group.get_or_none(Q(id=group_id) | Q(name=group_name))
    return db_query


async def create_group(group_create_data: GroupCreate) -> Group:
    """创建用户组"""
    if await get_group(group_name=group_create_data.name):
        raise GroupExistException("该用户组已存在")
    group = await Group.create(name=group_create_data.name,description=group_create_data.description)
    ## 添加用户组的权限
    permission_list = [Q(id=permission_id) for permission_id,_ in group_create_data.permissions]
    permissions = await Permission.filter(*permission_list,join_type='OR').all()
    for permission in permissions:
        for permission_id,permission_level in group_create_data.permissions:
            if permission.id == permission_id:
                group_permission_rel = await GroupPermissionRel.create(permission_level=permission_level)
                group_permission_rel.group = group
                group_permission_rel.permission = permission
                await group_permission_rel.save()
    await group.save()
    return group


## 权限
