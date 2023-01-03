## 数据库curd逻辑
from jose import jwt,JWTError
from typing import Optional,Union
from tortoise.expressions import Q,F
from tortoise.transactions import atomic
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

@atomic()
async def create_user(user_create_data: UserCreate) -> User:
    """创建单个用户"""
    if await get_user(username=user_create_data.username):
        raise UserExistException("该用户已存在")
    user = User(username=user_create_data.username,description=user_create_data.description)
    user.password = user_create_data.password
    await user.save()
    ## 添加用户的用户组
    groups_list = [f"Q(id={group_id})" for group_id in user_create_data.groups]
    if groups_list:
        groups_list_str = ' | '.join(groups_list)
        groups = await Group.filter(eval(groups_list_str)).all()
        for group in groups:
            await UserGroupRel.create(user=user,group=group)
    ## 添加用户的权限
    permission_list = [f"Q(id={permission_id})" for permission_id,_ in user_create_data.permissions]
    if permission_list:
        permission_list_str = ' | '.join(permission_list)
        permissions = await Permission.filter(eval(permission_list_str)).all()
        for permission in permissions:
            for permission_id,permission_level in user_create_data.permissions:
                if permission.id == permission_id:
                    await UserPermissionRel.create(user=user,permission=permission,permission_level=permission_level)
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


@atomic()
async def create_group(group_create_data: GroupCreate) -> Group:
    """创建用户组"""
    if await get_group(group_name=group_create_data.name):
        raise GroupExistException("该用户组已存在")
    group = await Group.create(name=group_create_data.name,description=group_create_data.description)
    ## 添加用户组的权限
    permission_list = [f"Q(id={permission_id})" for permission_id,_ in group_create_data.permissions]
    if permission_list:
        permission_list_str = ' | '.join(permission_list)
        permissions = await Permission.filter(eval(permission_list_str)).all()
        for permission in permissions:
            for permission_id,permission_level in group_create_data.permissions:
                if permission.id == permission_id:
                    await GroupPermissionRel.create(group=group,permission=permission,permission_level=permission_level)
    return group


## 权限
## 异常类
class PermissionDeficiencies(Exception):
    """权限不足异常类"""
    pass

## CURD

