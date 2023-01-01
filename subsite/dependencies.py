## 依赖项
from fastapi import Depends,HTTPException,status
from .schemas import SiteCreate
from . import curd
from auth.login.dependencies import get_current_user
from auth.models import User


## 子站
async def create_subsite_depends(*,current_user: User=Depends(get_current_user),subsite_create_data: SiteCreate):
    """创建子站依赖项"""
    try:
        subsite = await curd.create_subsite(creator=current_user,subsite_create_data=subsite_create_data)
    except (curd.SubSiteExistException,curd.SubSiteNotFindException) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=e.args[0])
    return subsite