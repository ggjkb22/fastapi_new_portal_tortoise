from datetime import datetime
from typing import Optional, Dict, Tuple, Set
from pydantic import BaseModel, Field, validator, conint
from auth.models import PermissionLevel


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


class GroupModify(GroupCreate):
    """用于修改用户组的数据模型"""
    group_id: conint(ge=2)



