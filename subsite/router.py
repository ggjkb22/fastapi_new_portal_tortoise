# 路由与视图
from fastapi import APIRouter, Depends
from .dependencies import create_subsite_depends, delete_subsite_depends, modify_subsite_depends
from .models import Site
from .schemas import SiteResponse


subsite_router = APIRouter()


# 子站
# 增
@subsite_router.post('/create-subsite/', summary='创建子站', response_model=SiteResponse)
async def create_subsite_route(subsite: Site = Depends(create_subsite_depends)):
    """创建子站"""
    return subsite


# 删
@subsite_router.delete('/delete-subsite/', summary='删除子站')
async def delete_subsite_route(delete_subsite_res = Depends(delete_subsite_depends)):
    """删除子站"""
    return delete_subsite_res


# 改
@subsite_router.put('/modify-subsite/', summary='修改子站信息')
async def modify_subsite_route(modify_subsite_res = Depends(modify_subsite_depends)):
    """修改子站信息"""
    return modify_subsite_res