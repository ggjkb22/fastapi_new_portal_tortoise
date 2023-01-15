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
    """
    修改子站信息
        1.只有拥有对应子站的"子站超级管理员"(权限等级8)才能进行该操作
    """
    return modify_subsite_res


@subsite_router.get('/get-subsite-info/', summary='查看单个子站信息')
async def get_subsite_info_route(subsite_info_res = Depends(modify_subsite_depends)):
    """
    查看单个子站信息
        1.只有拥有对应子站的"子站超级管理员"(权限等级8)才能进行该操作
    """
    return subsite_info_res


@subsite_router.get('/get-subsites/', summary='查看完整子站列表')
async def get_subsites_route(subsites_res = Depends(modify_subsite_depends)):
    """
    查看完整子站列表
        1.只会返回当前登录用户有权限访问的子站列表
    """
    return subsites_res