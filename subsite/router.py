# 路由与视图
from typing import List
from fastapi import APIRouter, Depends
from subsite.dependencies import create_subsite_depends, delete_subsite_depends, modify_subsite_depends, \
    get_all_subsites_depends, get_current_user_subsites_depends, get_subsite_info_depends
from subsite.models import Site
from subsite.schemas import SiteResponse, SitesResponse, CurrentUserSitesResponse

subsite_router = APIRouter()


# 子站
# 增
@subsite_router.post('/create-subsite/', summary='创建子站', response_model=SiteResponse)
async def create_subsite_route(subsite: Site = Depends(create_subsite_depends)):
    """
    创建子站
        1.需全站超级管理员权限(等级8)
    """
    return subsite


# 删
@subsite_router.delete('/delete-subsite/', summary='删除子站')
async def delete_subsite_route(delete_subsite_res=Depends(delete_subsite_depends)):
    """
    删除子站
        1.需全站超级管理员权限(等级8)
    """
    return delete_subsite_res


# 改
@subsite_router.put('/modify-subsite/', summary='修改子站信息', response_model=SiteResponse)
async def modify_subsite_route(modify_subsite_res: Site = Depends(modify_subsite_depends)):
    """
    修改子站信息
        1.只有拥有对应子站的"子站超级管理员"(权限等级8)才能进行该操作
    """
    return modify_subsite_res


# 查
@subsite_router.get('/get-subsite-info/', summary='查看单个子站完整信息', response_model=SiteResponse)
async def get_subsite_info_route(subsite_info_res: bool = Depends(get_subsite_info_depends)):
    """
    查看单个子站完整信息
        1.只有拥有对应子站的"子站超级管理员"(权限等级8)才能进行该操作
    """
    return subsite_info_res


@subsite_router.get('/get-current-user-subsites/', summary='查看当前登录用户有权访问的完整子站列表',
                    response_model=CurrentUserSitesResponse)
async def get_current_user_subsites_route(current_user_subsites_res: CurrentUserSitesResponse = Depends(get_current_user_subsites_depends)):
    """
    查看当前登录用户有权访问的完整子站列表
        1.只会返回当前登录用户有权限访问的子站列表
    """
    return current_user_subsites_res


@subsite_router.get('/get-all-subsites/', summary='查看完整的子站列表', response_model=SitesResponse)
async def get_all_subsites_route(all_subsites_res: SitesResponse = Depends(get_all_subsites_depends)):
    """
    查看完整子站列表
        1.返回所有子站列表
    """
    return all_subsites_res



