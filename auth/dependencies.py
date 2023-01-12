# 依赖项
from typing import Optional, Dict

from fastapi import Depends, HTTPException, status, Request, Query
from tortoise.exceptions import IntegrityError

from app.settings import get_settings
from . import curd
from .login.dependencies import get_current_user
from .models import User
from .schemas import UserCreate, GroupCreate, GroupSelect, GroupPermissionResponse, UserSelect, \
    UserPermissionResponse, MyselfResponse, UserDelete, GroupDelete, GroupInfoResponse, UsersResponse, \
    UserModify, GroupModify, MyselfModify
from .utils.verify_user_permissions import VerifyUserPermissions

settings = get_settings()


# 依赖项

# 通用
def general_permission_verify_depends(*, request: Request, current_user: User = Depends(get_current_user)):
    """通用的获取 current_user 与 request 的依赖项"""
    return request, current_user


def general_paging_depends(*, page: Optional[int] = Query(default=1, ge=1, title='页数'),
                           limit: Optional[int] = Query(default=20, ge=1, le=settings.PAGING_MAX_LIMIT,
                                                        title='单页条目数')):
    """
    通用的获取分页参数的依赖项
        1.限制 page(页数) 参数必须大于等于1
        2.限制 limit(单页条目数) 参数必须小于1000
    """
    paging_data = {
        'page': page,
        'limit': limit,
    }
    return paging_data


# 用户
# 增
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


# 删
@VerifyUserPermissions({'all_site_permission': 8})
async def delete_users_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                               user_delete_data: UserDelete):
    """删除用户(单个或多个)依赖项"""
    request, current_user = general_permission_verify
    try:
        if current_user.id in user_delete_data.users_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="无法删除当前登录用户!")
        users_delete_res = await curd.delete_users(users_id=user_delete_data.users_id, app=request.app)
    except curd.UserNotFindException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except IntegrityError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="存在关联数据,无法删除!")
    else:
        return users_delete_res


# 改
async def modify_myself_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                myself_modify_data: MyselfModify):
    """
    修改当前用户信息的依赖项(只能修改小部分无关紧要的信息)
        1.目前只能修改密码
    """
    request, current_user = general_permission_verify
    modify_myself_res = await curd.modify_myself(current_user=current_user,myself_modify_data=myself_modify_data)
    return modify_myself_res


@VerifyUserPermissions({'all_site_permission': 8})
async def modify_user_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                              user_modify_data: UserModify):
    """修改用户的依赖项"""
    request, current_user = general_permission_verify
    modify_user_res = await curd.modify_user(user_modify_data)
    return modify_user_res


# 查
async def get_myself_info_depends(*, general_permission_verify=Depends(general_permission_verify_depends)):
    """获取当前用户的相关信息的依赖项"""
    request, current_user = general_permission_verify
    # 获取当前用户所属的用户组
    user_groups = await curd.get_user_groups(user=current_user)
    # 获取当前用户所拥有的权限
    user_permissions = await curd.get_user_permissions(user=current_user, app=request.app)
    return MyselfResponse(id=current_user.id, username=current_user.username, description=current_user.description,
                          create_datetime=current_user.create_datetime, modify_datetime=current_user.modify_datetime,
                          groups=user_groups, permissions=user_permissions)


@VerifyUserPermissions({'all_site_permission': 8})
async def get_user_info_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                user_id: int = Query(..., ge=1, title='用户ID')):
    """获取指定用户的相关信息的依赖项"""
    request, current_user = general_permission_verify
    # 获取User对象
    appoint_user = await curd.get_user(user_id=user_id)
    if appoint_user is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="未找到该用户")
    # 获取指定用户所属的用户组
    user_groups = await curd.get_user_groups(user=appoint_user)
    # 获取指定用户所拥有的权限
    user_permissions = await curd.get_user_permissions(user=appoint_user, app=request.app)
    return MyselfResponse(id=appoint_user.id, username=appoint_user.username, description=appoint_user.description,
                          create_datetime=appoint_user.create_datetime, modify_datetime=appoint_user.modify_datetime,
                          groups=user_groups, permissions=user_permissions)


@VerifyUserPermissions({'all_site_permission': 8})
async def get_user_range_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                 paging_data: Dict = Depends(general_paging_depends)):
    """获取用户列表的依赖项"""
    request, current_user = general_permission_verify
    page = paging_data['page']
    limit = paging_data['limit']
    users_count, user_range = await curd.get_user_range(page=page, limit=limit)
    print(users_count, user_range)
    return UsersResponse(total_count=users_count, result=user_range)


# 用户组
# 增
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


# 删
@VerifyUserPermissions({'all_site_permission': 8})
async def delete_groups_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                group_delete_data: GroupDelete):
    """删除用户组(单个或多个)依赖项"""
    request, current_user = general_permission_verify
    try:
        groups_delete_res = await curd.delete_groups(groups_id=group_delete_data.groups_id, app=request.app)
    except curd.GroupNotFindException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except IntegrityError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="存在关联数据,无法删除!")
    else:
        return groups_delete_res


# 改
@VerifyUserPermissions({'all_site_permission': 8})
async def modify_group_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                               group_modify_data: GroupModify):
    """修改用户组的依赖项"""
    request, current_user = general_permission_verify
    dsasd


# 查
@VerifyUserPermissions({'all_site_permission': 8})
async def get_group_info_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                 group_id: int = Query(..., ge=1, title='用户组ID')):
    """获取指定用户组的相关信息的依赖项"""
    request, current_user = general_permission_verify
    # 获取Group对象
    appoint_group = await curd.get_group(group_id=group_id)
    if appoint_group is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="未找到该用户组")
    # 获取指定用户组所拥有的权限
    group_permissions = await curd.get_group_permissions(group=appoint_group, app=request.app)
    return GroupInfoResponse(id=appoint_group.id, name=appoint_group.name,
                             description=appoint_group.description,
                             create_datetime=appoint_group.create_datetime,
                             modify_datetime=appoint_group.modify_datetime,
                             permissions=group_permissions)


@VerifyUserPermissions({'all_site_permission': 8})
async def get_group_range_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                  paging_data: Dict = Depends(general_paging_depends)):
    """获取用户组列表"""
    request, current_user = general_permission_verify
    page = paging_data['page']
    limit = paging_data['limit']
    group_range = await curd.get_group_range(page=page, limit=limit)
    return group_range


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
