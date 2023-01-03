## 依赖项
from fastapi import Depends,HTTPException,status
from .schemas import UserCreate,PermissionCreate,GroupCreate
from . import curd
from .login.dependencies import get_current_user
from .models import User


class PermissionDeficiencies(Exception):
    """权限不足异常类"""
    pass


## 用户
async def create_user_depends(*,current_user: User=Depends(get_current_user),user_create_data: UserCreate):
    """
    创建用户依赖项
        1.必须拥有"所有子站的权限"才能对用户进行操作(增删改查)
    """
    
    try:
        user = await curd.create_user(user_create_data=user_create_data)
    except (curd.UserExistException,curd.UserNotFindException) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=e.args[0])
    return user


async def delete_user_depends(*,current_user: User=Depends(get_current_user)):
    """删除用户依赖项"""
    pass


## 用户组
async def create_group_depends(*,current_user: User=Depends(get_current_user),group_create_data: GroupCreate):
    """创建用户组依赖项"""
    try:
        group = await curd.create_group(group_create_data=group_create_data)
    except (curd.GroupExistException,curd.GroupNotFindException) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=e.args[0])
    return group

## 权限(暂不需要)