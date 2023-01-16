
from typing import Dict
from fastapi import Depends, HTTPException, status, Query
from tortoise.exceptions import IntegrityError
from auth.dependencies.general import general_permission_verify_depends, general_paging_depends
from auth.schemas.user import UserCreate, UserDelete, MyselfModify, UserModify, MyselfResponse, UsersResponse
from auth.curd import user as auth_user_curd
from auth.curd import group as auth_group_curd
from auth.curd import permission as auth_permission_curd
from auth.utils.verify_user_permissions import VerifyUserPermissions


# 用户
# 增
@VerifyUserPermissions(need_permissions={'all_site_permission': 8})
async def create_user_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                              user_create_data: UserCreate):
    """
    创建用户依赖项
        1.必须拥有"所有子站的权限"才能对用户进行操作(增删改查)
    """
    request, current_user = general_permission_verify
    try:
        user = await auth_user_curd.create_user(user_create_data=user_create_data)
    except (auth_user_curd.UserExistException, auth_user_curd.UserNotFindException) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.args[0])
    return user


# 删
@VerifyUserPermissions(need_permissions={'all_site_permission': 8})
async def delete_users_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                               user_delete_data: UserDelete):
    """删除用户(单个或多个)依赖项"""
    request, current_user = general_permission_verify
    try:
        if current_user.id in user_delete_data.users_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="无法删除当前登录用户!")
        users_delete_res = await auth_user_curd.delete_users(users_id=user_delete_data.users_id, app=request.app)
    except auth_user_curd.UserNotFindException as e:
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
    modify_myself_res = await auth_user_curd.modify_myself(current_user=current_user, myself_modify_data=myself_modify_data)
    return modify_myself_res


@VerifyUserPermissions(need_permissions={'all_site_permission': 8})
async def modify_user_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                              user_modify_data: UserModify):
    """修改用户的依赖项"""
    request, current_user = general_permission_verify
    modify_user_res = await auth_user_curd.modify_user(user_modify_data, request.app)
    return modify_user_res


# 查
async def get_myself_info_depends(*, general_permission_verify=Depends(general_permission_verify_depends)):
    """获取当前用户的相关信息的依赖项"""
    request, current_user = general_permission_verify
    # 获取当前用户所属的用户组
    user_groups = await auth_group_curd.get_user_groups(user=current_user)
    # 获取当前用户所拥有的权限
    user_permissions = await auth_permission_curd.get_user_permissions(user=current_user, app=request.app)
    return MyselfResponse(id=current_user.id, username=current_user.username, description=current_user.description,
                          create_datetime=current_user.create_datetime, modify_datetime=current_user.modify_datetime,
                          groups=user_groups, permissions=user_permissions)


@VerifyUserPermissions(need_permissions={'all_site_permission': 8})
async def get_user_info_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                user_id: int = Query(..., ge=1, title='用户ID')):
    """获取指定用户的相关信息的依赖项"""
    request, current_user = general_permission_verify
    # 获取User对象
    appoint_user = await auth_user_curd.get_user(user_id=user_id)
    if appoint_user is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="未找到该用户")
    # 获取指定用户所属的用户组
    user_groups = await auth_group_curd.get_user_groups(user=appoint_user)
    # 获取指定用户所拥有的权限
    user_permissions = await auth_permission_curd.get_user_permissions(user=appoint_user, app=request.app)
    return MyselfResponse(id=appoint_user.id, username=appoint_user.username, description=appoint_user.description,
                          create_datetime=appoint_user.create_datetime, modify_datetime=appoint_user.modify_datetime,
                          groups=user_groups, permissions=user_permissions)


@VerifyUserPermissions(need_permissions={'all_site_permission': 8})
async def get_user_range_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                 paging_data: Dict = Depends(general_paging_depends)):
    """获取用户列表的依赖项"""
    request, current_user = general_permission_verify
    page = paging_data['page']
    limit = paging_data['limit']
    users_count, user_range = await auth_user_curd.get_user_range(page=page, limit=limit)
    return UsersResponse(total_count=users_count, result=user_range)

