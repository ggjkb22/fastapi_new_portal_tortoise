# 依赖项
from fastapi import Depends, HTTPException, status
from tortoise.exceptions import IntegrityError
from subsite.schemas import SiteCreate, SiteDelte, SiteModify
from subsite import curd as subsite_curd
from auth.dependencies.general import general_permission_verify_depends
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
                                 subsite_delete_data: SiteDelte):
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
    except subsite_curd.SubSiteNotFindException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return subsite_modify_res


# 查
