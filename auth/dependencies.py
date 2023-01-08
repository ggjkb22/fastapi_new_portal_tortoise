## 依赖项
from fastapi import Depends,HTTPException,status,Request
from .schemas import UserCreate,GroupCreate,GroupSelect,GroupPermissionResponse,UserSelect,UserPermissionResponse
from . import curd
from .login.dependencies import get_current_user
from .models import User
from .utils.verify_user_permissions import VerifyUserPermissions


## 依赖项
## 用户
@VerifyUserPermissions({''})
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


## 权限
async def get_group_permission_depends(*,request:Request,current_user: User=Depends(get_current_user),group_select_data:GroupSelect):
    """获取单个用户组的权限的依赖项"""
    try:
        group = await curd.get_group(group_id=group_select_data.id,group_name=group_select_data.name)
        if group is None:
            raise curd.GroupNotFindException('未找到该用户组')
    except curd.GroupNotFindException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=e.args[0])
    else:
        group_permissions = await curd.get_group_permissions(group,request.app)
        return GroupPermissionResponse(group_name=group.name,group_permissions=group_permissions)


async def get_user_permission_depends(*,request:Request,current_user: User=Depends(get_current_user),user_select_data:UserSelect):
    """获取单个用户的权限的依赖项"""
    try:
        user = await curd.get_user(user_id=user_select_data.id,username=user_select_data.username)
        if user is None:
            raise curd.UserNotFindException('未找到该用户')
    except curd.UserNotFindException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=e.args[0])
    else:
        user_permissions = await curd.get_user_permissions(user,request.app)
        return UserPermissionResponse(username=user.username,user_permissions=user_permissions)