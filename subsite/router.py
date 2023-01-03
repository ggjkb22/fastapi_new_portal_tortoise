## 路由与视图

from fastapi import APIRouter,Depends
from .dependencies import create_subsite_depends
from .models import Site
from .schemas import SiteResponse


subsite_router = APIRouter()


## 子站
@subsite_router.post('/create-subsite/',summary='创建子站',response_model=SiteResponse)
async def create_subsite_route(subsite: Site=Depends(create_subsite_depends)):
    """创建子站"""
    return subsite



