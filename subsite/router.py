## 路由与视图

from fastapi import APIRouter,Depends
from .dependencies import create_subsite_depends
from .models import Site
from .schemas import SiteResponse


subsite_router = APIRouter()


## 子站
@subsite_router.post('/create-subsite/',response_model=SiteResponse)
async def register_subsite_route(subsite: Site=Depends(create_subsite_depends)):
    return subsite



