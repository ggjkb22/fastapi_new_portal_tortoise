from datetime import datetime
from typing import Optional, Dict, Tuple, Set, List, Union
from pydantic import BaseModel, Field, validator, conint, constr
from auth.models import PermissionLevel
from auth.schemas.group import GroupResponse


# 用户数据模型
class UserBase(BaseModel):
    """用户基类数据模型"""
    username: constr(max_length=50, min_length=2)  # 简单的验证,constr等也可以代替Field
    description: Optional[str] = Field(default=None, max_length=300)
    is_disable: bool = False


class UserCreate(UserBase):
    """
    创建用户数据模型
        1.权限与User的定义方式相同
    """
    password: str = Field(..., max_length=20, min_length=8)
    groups: Set[conint(ge=1)] = set()
    permissions: Set[Tuple[conint(ge=1), PermissionLevel]] = set()

    @validator('permissions')
    def check_permissions(cls, values):
        """
        重复权限验证器
            1.验证是否有出现一个权限多次出现的情况
        """
        values_set = set([permission_id for permission_id, _ in values])
        # 将权限单独拉出来整成一个集合,如果该集合的长度与原集合的长度相同,则验证通过
        if not len(values) == len(values_set):
            raise ValueError('上传权限ID有误,存在相同的权限')
        return values


class UserResponse(UserBase):
    """用户响应数据模型"""
    id: int
    create_datetime: datetime
    modify_datetime: datetime

    class Config:
        orm_mode = True


class UsersResponse(BaseModel):
    """用户列表响应数据模型"""
    total_count: int
    result: Optional[List[UserResponse]] = None


class MyselfGroupsResponse(GroupResponse):
    """当前登录用户的用户组信息响应数据模型"""
    join_group_datetime: datetime


class MyselfResponse(UserResponse):
    """当前登录用户信息响应数据模型"""
    groups: Union[Tuple[MyselfGroupsResponse], Tuple] = tuple()
    permissions: Dict


class UserSelect(BaseModel):
    """用于用户查询的数据模型"""
    id: Optional[conint(ge=1)] = None
    username: Optional[constr(max_length=50, min_length=2)] = None


class UserDelete(BaseModel):
    """用于删除用户的数据模型"""
    users_id: Set[conint(ge=2)]


class MyselfModify(BaseModel):
    """用于修改当前用户信息的数据模型"""
    password: Optional[str] = Field(default=None, max_length=20, min_length=8)


class UserModify(BaseModel):
    """用于修改用户的数据模型"""
    user_id: conint(ge=2)
    password: Optional[str] = Field(default=None, max_length=20, min_length=8)
    description: Optional[str] = Field(default=None, max_length=300)
    is_disable: bool = False
    groups: Set[conint(ge=1)] = set()
    permissions: Set[Tuple[conint(ge=1), PermissionLevel]] = set()

    @validator('permissions')
    def check_permissions(cls, values):
        """
        重复权限验证器
            1.验证是否有出现一个权限多次出现的情况
        """
        values_set = set([permission_id for permission_id, _ in values])
        # 将权限单独拉出来整成一个集合,如果该集合的长度与原集合的长度相同,则验证通过
        if not len(values) == len(values_set):
            raise ValueError('上传权限ID有误,存在相同的权限')
        return values


class GroupUserResponse(UserBase):
    """用户组下的用户的数据模型"""
    join_group_datetime: datetime


class GroupUsersResponse(BaseModel):
    """用户组下的所有用户的数据模型"""
    total_count: int
    group_users: Optional[List[GroupUserResponse]] = None