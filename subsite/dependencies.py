## 依赖项
from fastapi import Depends,HTTPException,status
from .schemas import SiteCreate
from . import curd
from auth.dependencies.general import general_permission_verify_depends
from auth.models import User


## 子站
async def create_subsite_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                subsite_create_data: SiteCreate):
    """创建子站依赖项"""
    request, current_user = general_permission_verify
    try:
        subsite = await curd.create_subsite(creator=current_user,subsite_create_data=subsite_create_data)
    except (curd.SubSiteExistException,curd.SubSiteNotFindException) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=e.args[0])
    return subsite