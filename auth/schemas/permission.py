from typing import Optional, Dict
from pydantic import BaseModel, Field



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
