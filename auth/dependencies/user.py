
from typing import Dict, Optional
from fastapi import Depends, HTTPException, status, Query
from tortoise.exceptions import IntegrityError
from auth.dependencies.general import general_permission_verify_depends, general_paging_depends
from auth.schemas.user import UserCreate, UserDelete, MyselfModify, UserModify, MyselfResponse, UsersResponse
from auth.curd import user as auth_user_curd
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
    try:
        current_user_info = await auth_user_curd.get_user_info(user_id=current_user.id, app=request.app)
    except auth_user_curd.UserNotFindException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return current_user_info


@VerifyUserPermissions(need_permissions={'all_site_permission': 8})
async def get_user_info_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                user_id: Optional[int] = Query(default=None, ge=1, title='用户ID'),
                                username: Optional[str] = Query(default=None, max_length=50, min_length=2, title='用户名')
                                ):
    """获取指定用户的相关信息的依赖项"""
    request, current_user = general_permission_verify
    try:
        user_info = await auth_user_curd.get_user_info(user_id=user_id, username=username, app=request.app)
    except auth_user_curd.UserNotFindException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return user_info


@VerifyUserPermissions(need_permissions={'all_site_permission': 8})
async def get_user_range_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                 paging_data: Dict = Depends(general_paging_depends)):
    """获取用户列表的依赖项"""
    request, current_user = general_permission_verify
    page = paging_data['page']
    limit = paging_data['limit']
    users_count, user_range = await auth_user_curd.get_user_range(page=page, limit=limit)
    return UsersResponse(total_count=users_count, result=user_range)

