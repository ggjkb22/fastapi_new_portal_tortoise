# 数据验证模型

from datetime import datetime, timedelta
from typing import Optional, List, Set, Tuple, Dict, Union
from pydantic import BaseModel, Field, validator, constr, conint
from .models import PermissionLevel


# Token
class TokenResponse(BaseModel):
    """Token响应数据模型"""
    access_token: str
    token_type: str


# 权限数据模型
class PermissionBase(BaseModel):
    """权限数据模型基类"""
    name: str = Field(..., max_length=50, min_length=1)
    code_name: str = Field(..., max_length=50, min_length=1)
    description: Optional[str] = Field(default=None, max_length=300)


class PermissionCreate(PermissionBase):
    """创建权限数据模型"""
    site_id: int


class PermissionToDB(PermissionBase):
    """与数据库对应的权限数据模型"""
    id: int

    class Config:
        orm_mode = True


class PermissionResponse(PermissionBase):
    """
    权限响应数据模型
        1.权限代码由程序自动生成
    """
    id: int

    class Config:
        orm_mode = True


class GroupPermissionResponse(BaseModel):
    """用户组权限响应数据模型"""
    group_name: str
    group_permissions: Dict


class UserPermissionResponse(BaseModel):
    """用户组权限响应数据模型"""
    username: str
    user_permissions: Dict


# 用户组数据模型
class GroupBase(BaseModel):
    """
    用户组基类模型
        1.使用权限的id来指明拥有的权限
        2.使用int来指明对应的权限等级
    """
    name: str = Field(..., max_length=50, min_length=1)
    description: Optional[str] = Field(default=None, max_length=300)

    class Config:
        orm_mode = True


class GroupCreate(GroupBase):
    """创建用户组数据模型"""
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


class GroupResponse(GroupBase):
    """
    用户组响应数据模型
        1. 响应模型中带上用户组id,前端就能够使用id的集合来指明用户所属的用户组
    """
    id: int
    create_datetime: datetime
    modify_datetime: datetime


class GroupInfoResponse(GroupResponse):
    """用户组详细数据响应数据模型"""
    permissions: Dict


class GroupToDB(GroupBase):
    """与数据库对应的用户组数据模型"""
    id: int


class GroupSelect(BaseModel):
    """用于用户组查询的数据模型"""
    id: Optional[conint(ge=1)] = None
    name: str = Field(default=None, max_length=50, min_length=1)


class GroupDelete(BaseModel):
    """用于删除用户组的数据模型"""
    groups_id: Set[conint(ge=2)]


class GroupModify(GroupDelete, GroupCreate):
    """用于修改用户的数据模型"""
    pass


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
    result: List[UserResponse]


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


