from typing import Dict
from fastapi import Depends, HTTPException, status, Query
from tortoise.exceptions import IntegrityError
from auth.dependencies.general import general_permission_verify_depends, general_paging_depends
from auth.schemas.group import GroupCreate, GroupDelete, GroupModify, GroupInfoResponse
from auth.curd import user as auth_user_curd
from auth.curd import group as auth_group_curd
from auth.curd import permission as auth_permission_curd
from auth.utils.verify_user_permissions import VerifyUserPermissions


# 用户组
# 增
@VerifyUserPermissions(need_permissions={'all_site_permission': 8})
async def create_group_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                               group_create_data: GroupCreate):
    """创建用户组依赖项"""
    request, current_user = general_permission_verify
    try:
        group = await auth_group_curd.create_group(group_create_data=group_create_data)
    except (auth_group_curd.GroupExistException, auth_group_curd.GroupNotFindException) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.args[0])
    return group


# 删
@VerifyUserPermissions(need_permissions={'all_site_permission': 8})
async def delete_groups_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                group_delete_data: GroupDelete):
    """删除用户组(单个或多个)依赖项"""
    request, current_user = general_permission_verify
    try:
        groups_delete_res = await auth_group_curd.delete_groups(groups_id=group_delete_data.groups_id, app=request.app)
    except auth_group_curd.GroupNotFindException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except IntegrityError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="存在关联数据,无法删除!")
    else:
        return groups_delete_res


# 改
@VerifyUserPermissions(need_permissions={'all_site_permission': 8})
async def modify_group_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                               group_modify_data: GroupModify):
    """修改用户组的依赖项"""
    request, current_user = general_permission_verify
    group_modify_res = await auth_group_curd.modify_group(group_modify_data, request.app)
    return group_modify_res


# 查
@VerifyUserPermissions(need_permissions={'all_site_permission': 8})
async def get_group_info_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                 group_id: int = Query(..., ge=1, title='用户组ID')):
    """获取指定用户组的相关信息的依赖项"""
    request, current_user = general_permission_verify
    # 获取Group对象
    appoint_group = await auth_group_curd.get_group(group_id=group_id)
    if appoint_group is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="未找到该用户组")
    # 获取指定用户组所拥有的权限
    group_permissions = await auth_permission_curd.get_group_permissions(group=appoint_group, app=request.app)
    return GroupInfoResponse(id=appoint_group.id, name=appoint_group.name,
                             description=appoint_group.description,
                             create_datetime=appoint_group.create_datetime,
                             modify_datetime=appoint_group.modify_datetime,
                             permissions=group_permissions)


@VerifyUserPermissions(need_permissions={'all_site_permission': 8})
async def get_group_users_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                 group_id: int = Query(..., ge=1, title='用户组ID'),
                                 paging_data: Dict = Depends(general_paging_depends)):
    """查看指定用户组下的所有用户信息的依赖项"""
    request, current_user = general_permission_verify
    # 获取Group对象
    appoint_group = await auth_group_curd.get_group(group_id=group_id)
    page, limit = paging_data['page'], paging_data['limit']
    if appoint_group is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="未找到该用户组")
    group_users = await auth_user_curd.get_group_users(appoint_group, page, limit)
    return group_users


@VerifyUserPermissions(need_permissions={'all_site_permission': 8})
async def get_group_range_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                  paging_data: Dict = Depends(general_paging_depends)):
    """获取用户组列表"""
    request, current_user = general_permission_verify
    page = paging_data['page']
    limit = paging_data['limit']
    group_range = await auth_group_curd.get_group_range(page=page, limit=limit)
    return group_range
