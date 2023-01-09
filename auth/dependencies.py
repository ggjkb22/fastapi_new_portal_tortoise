# 依赖项
from fastapi import Depends, HTTPException, status, Request
from .schemas import UserCreate, GroupCreate, GroupSelect, GroupPermissionResponse, UserSelect, UserPermissionResponse
from . import curd
from .login.dependencies import get_current_user
from .models import User
from .utils.verify_user_permissions import VerifyUserPermissions


# 依赖项

# 通用
def general_permission_verify_depends(*, request: Request, current_user: User=Depends(get_current_user)):
    """通用的获取 current_user 与 request 的依赖项"""
    return request, current_user


def general_paging_depends():
    """通用的获取分页参数的依赖项"""
    pass


# 用户
@VerifyUserPermissions({'all_site_permission': 8})
async def create_user_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                              user_create_data: UserCreate):
    """
    创建用户依赖项
        1.必须拥有"所有子站的权限"才能对用户进行操作(增删改查)
    """
    request, current_user = general_permission_verify
    try:
        user = await curd.create_user(user_create_data=user_create_data)
    except (curd.UserExistException, curd.UserNotFindException) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.args[0])
    return user


@VerifyUserPermissions({'all_site_permission': 8})
async def delete_user_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                              user_select_data: UserSelect):
    """删除用户依赖项"""
    request, current_user = general_permission_verify
    try:
        user = await curd.get_user(user_id=user_select_data.id, username=user_select_data.username)
        if user is None:
            raise curd.UserNotFindException('未找到该用户')
    except curd.UserNotFindException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.args[0])
    else:
        # 删除用户
        await user.delete()
        return True


# 用户组
@VerifyUserPermissions({'all_site_permission': 8})
async def create_group_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                               group_create_data: GroupCreate):
    """创建用户组依赖项"""
    request, current_user = general_permission_verify
    try:
        group = await curd.create_group(group_create_data=group_create_data)
    except (curd.GroupExistException, curd.GroupNotFindException) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.args[0])
    return group


@VerifyUserPermissions({'all_site_permission': 8})
async def delete_group_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                               group_select_data: GroupSelect):
    """删除用户组依赖项"""
    request, current_user = general_permission_verify
    try:
        group = await curd.get_group(group_id=group_select_data.id, group_name=group_select_data.name)
        if group is None:
            raise curd.GroupNotFindException('未找到该用户组')
    except curd.GroupNotFindException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.args[0])
    else:
        # 删除用户组
        await group.delete()
        return True


# 权限
@VerifyUserPermissions({'all_site_permission': 8})
async def get_group_permission_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                       group_select_data: GroupSelect):
    """获取单个用户组的权限的依赖项"""
    request, current_user = general_permission_verify
    try:
        group = await curd.get_group(group_id=group_select_data.id, group_name=group_select_data.name)
        if group is None:
            raise curd.GroupNotFindException('未找到该用户组')
    except curd.GroupNotFindException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.args[0])
    else:
        group_permissions = await curd.get_group_permissions(group, request.app)
        return GroupPermissionResponse(group_name=group.name, group_permissions=group_permissions)


@VerifyUserPermissions({'all_site_permission': 8})
async def get_user_permission_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                      user_select_data: UserSelect):
    """获取单个用户的权限的依赖项"""
    request, current_user = general_permission_verify
    try:
        user = await curd.get_user(user_id=user_select_data.id, username=user_select_data.username)
        if user is None:
            raise curd.UserNotFindException('未找到该用户')
    except curd.UserNotFindException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.args[0])
    else:
        user_permissions = await curd.get_user_permissions(user, request.app)
        return UserPermissionResponse(username=user.username, user_permissions=user_permissions)
