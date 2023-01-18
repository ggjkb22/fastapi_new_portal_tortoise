# 依赖项
from typing import Dict, Optional
from fastapi import Depends, HTTPException, status, Query
from tortoise.exceptions import IntegrityError
from subsite.schemas import SiteCreate, SiteDelete, SiteModify, SitesResponse, CurrentUserSitesResponse
from subsite import curd as subsite_curd
from auth.dependencies.general import general_permission_verify_depends, general_paging_depends
from auth.utils.verify_user_permissions import VerifyUserPermissions
from auth.models import PermissionLevel
from auth.curd.permission import PermissionDict


# 子站
# 增
@VerifyUserPermissions(need_permissions=PermissionDict(all_site_permission=8))
async def create_subsite_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                 subsite_create_data: SiteCreate):
    """创建子站依赖项"""
    request, current_user = general_permission_verify
    try:
        subsite = await subsite_curd.create_subsite(creator=current_user, subsite_create_data=subsite_create_data)
    except (subsite_curd.SubSiteExistException, subsite_curd.SubSiteNotFindException) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.args[0])
    return subsite


# 删
@VerifyUserPermissions(need_permissions=PermissionDict(all_site_permission=8))
async def delete_subsite_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                 subsite_delete_data: SiteDelete):
    """删除子站依赖项"""
    request, current_user = general_permission_verify
    try:
        subsite_delete_res = await subsite_curd.delete_subsite(subsite_delete_data.subsite_id, request.app.state.redis)
    except subsite_curd.SubSiteNotFindException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except IntegrityError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="存在关联数据,无法删除!")
    return subsite_delete_res


# 改
@VerifyUserPermissions(subsite_permission_level=PermissionLevel.super_admin.value)
async def modify_subsite_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                 subsite_data: SiteModify):
    """修改子站信息依赖项"""
    request, current_user = general_permission_verify
    try:
        subsite_modify_res = await subsite_curd.modify_subsite(subsite_data, request.app.state.redis)
    except (subsite_curd.SubSiteNotFindException, subsite_curd.SubSiteExistException) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return subsite_modify_res


# 查
@VerifyUserPermissions(subsite_permission_level=PermissionLevel.super_admin.value)
async def get_subsite_info_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                   subsite_id: Optional[int] = Query(default=None, ge=1, title='子站ID'),
                                   subsite_name: Optional[str] = Query(default=None, max_length=80, min_length=1, title='子站名称'),
                                   subsite_prefix_path: Optional[str] = Query(default=None, max_length=80, min_length=1, regex='^[A-Za-z0-9\-]+$', title='子站前缀')):
    """
    查看单个子站完整信息的依赖项
        1.只有拥有对应子站的"子站超级管理员"(权限等级8)才能进行该操作
    """
    request, current_user = general_permission_verify
    try:
        subsite = await subsite_curd.get_subsite_info(subsite_id=subsite_id, subsite_name=subsite_name,
                                                      subsite_prefix_path=subsite_prefix_path)
    except subsite_curd.SubSiteNotFindException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return subsite


async def get_current_user_subsites_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                            paging_data: Dict = Depends(general_paging_depends)):
    """查看当前登录用户有权访问的完整子站列表依赖项"""
    request, current_user = general_permission_verify
    page = paging_data['page']
    limit = paging_data['limit']
    sites_count, site_range = await subsite_curd.get_current_user_subsites(page=page, limit=limit,
                                                                           current_user=current_user,
                                                                           app=request.app)
    return CurrentUserSitesResponse(total_count=sites_count, result=site_range)


@VerifyUserPermissions(need_permissions=PermissionDict(all_site_permission=8))
async def get_all_subsites_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                   paging_data: Dict = Depends(general_paging_depends)):
    """查看完整的子站列表依赖项"""
    request, current_user = general_permission_verify
    page = paging_data['page']
    limit = paging_data['limit']
    sites_count, site_range = await subsite_curd.get_all_subsites(page, limit)
    return SitesResponse(total_count=sites_count, result=site_range)


