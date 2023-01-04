## 数据库curd逻辑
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
## 自定义数据类型
class PermissionDict(dict):
    """
    权限数据类型
        1.重写了dict的元素设置方法,是较大的权限可以直接覆盖较小的权限
        2.这个对象用于放置权限等级,然后一次性写入redis
    """
    def __missing__(self,key):
        return None    

    def __setitem__(self,key,value):
        if self[key] is None:
            super().__setitem__(key,value)
        else:
            if self[key] < value:
                super().__setitem__(key,value)


def permission_dict_mix(*permission_dict_list) -> PermissionDict:
    """
    混合各个字典
        1.输出一个PermissionDict,表示最高权限字典对象
    """
    tem_permission_dict = PermissionDict()
    for permission_dict in permission_dict_list:
        for k,v in permission_dict.items():
            tem_permission_dict[k] = v
    return tem_permission_dict


## 异常类
class PermissionDeficiencies(Exception):
    """权限不足异常类"""
    pass


## CURD
async def get_group_permissions(group:Group):
    """获取用户组的权限"""
    tem_group_permissions_dict = PermissionDict()
    group_permissions = await GroupPermissionRel.filter(group=group).all()
    for group_permission in group_permissions:
        group_permission_obj = await group_permission.permission.first()
        group_permission_codename = group_permission_obj.code_name
        tem_group_permissions_dict[group_permission_codename] = group_permission.permission_level.value
    return tem_group_permissions_dict


async def get_user_permissions(user:User):
    """
    获取用户权限
        1.用户的权限包括其所属用户组权限
        2.权限都按最大权限来算
    """
    ## 用户自身的权限
    tem_single_user_permissions_dict = PermissionDict()
    single_user_permissions = await UserPermissionRel.filter(user=user).all()
    for single_user_permission in single_user_permissions:
        single_user_permission_obj = await single_user_permission.permission.first()
        single_user_permission_codename = single_user_permission_obj.code_name
        tem_single_user_permissions_dict[single_user_permission_codename] = single_user_permission.permission_level.value
    
    ## 找出用户的所有用户组,并得到其所拥有的权限
    tem_user_groups_permissions_list = []
    user_groups = await UserGroupRel.filter(user=user).all()
    for user_group in user_groups:
        user_group_obj = await user_group.group.first()
        user_group_permissions = await get_group_permissions(user_group_obj)
        tem_user_groups_permissions_list.append(user_group_permissions)
    
    ## 将所有权限融合,取最高权限返回
    user_permissions = permission_dict_mix(tem_single_user_permissions_dict,*tem_user_groups_permissions_list)
    return user_permissions
        
    
