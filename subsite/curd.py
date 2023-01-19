# 数据库增删改查

from typing import Optional
from tortoise.expressions import Q
from tortoise.transactions import atomic
from tortoise.functions import Count
from subsite.models import Site
from subsite.schemas import SiteCreate, SiteModify
from auth.models import Permission, User
from auth.curd import permission as permission_curd


# 子站
# 异常类
class SubSiteNotFindException(Exception):
    """未找到子站的异常类"""
    pass


class SubSiteExistException(Exception):
    """子站已存在的异常类"""
    pass


# CURD
# 查
async def get_subsite(subsite_id: Optional[int] = None, subsite_prefix_path: Optional[str] = None,
                      subsite_name: Optional[str] = None):
    """获取单个子站信息"""
    if subsite_id:
        db_query = await Site.get_or_none(id=subsite_id)
    elif subsite_name:
        db_query = await Site.get_or_none(name=subsite_name)
    elif subsite_prefix_path:
        db_query = await Site.get_or_none(prefix_path=subsite_prefix_path)
    else:
        raise SubSiteNotFindException('未提供查询参数')
    return db_query


async def get_subsite_info(subsite_id: Optional[int] = None, subsite_prefix_path: Optional[str] = None,
                           subsite_name: Optional[str] = None):
    """
    获取单个子站的详细信息
        1.在get_subsite 基础上做了一些判断
    """
    subsite = await get_subsite(subsite_id=subsite_id, subsite_name=subsite_name,
                                subsite_prefix_path=subsite_prefix_path)
    if subsite is None:
        raise SubSiteNotFindException("该子站不存在")
    return subsite


async def get_all_subsites(page: int, limit: int):
    """获取完整的子站列表(分页)"""
    offset_arg = (page - 1) * limit
    sites_count = await Site.annotate(total_count=Count('id')).values_list('total_count', flat=True)
    sites_count = sites_count[0]
    if sites_count > 0:
        site_range = await Site.all().offset(offset_arg).limit(limit)
    else:
        site_range = None
    return sites_count, site_range


async def get_current_user_subsites(*, page: int, limit: int, current_user: User, app):
    """获取当前登录用户有权访问的完整子站列表(分页)"""
    current_user_permissions = await permission_curd.get_user_permissions(user=current_user, app=app)
    del current_user_permissions['__permissions_len']
    user_all_site_permission = current_user_permissions.get('all_site_permission')
    if (not user_all_site_permission is None) and (user_all_site_permission >= 1):
        sites_count, site_range = await get_all_subsites(page, limit)
    else:
        offset_arg = (page - 1) * limit
        current_user_permission_names = [f"Q(code_name='{current_user_permission_name}')" for
                                         current_user_permission_name in current_user_permissions.keys() if
                                         current_user_permission_name.count('_') == 1]
        if current_user_permission_names:
            current_user_permission_names_str = ' | '.join(current_user_permission_names)
            tmp_permission_sites = await Permission.filter(eval(current_user_permission_names_str)).select_related(
                'site').all()
            sites = [f"Q(id={tmp_permission_site.site.id})" for tmp_permission_site in tmp_permission_sites]
            sites_str = ' | '.join(sites)
            tmp_filter = Site.filter(eval(sites_str))
            sites_count = await tmp_filter.annotate(total_count=Count('id')).values_list('total_count', flat=True)
            sites_count = sites_count[0]
            site_range = await tmp_filter.all().offset(offset_arg).limit(limit)
        else:
            sites_count = 0
            site_range = None
    return sites_count, site_range


# 增
@atomic()
async def create_subsite(creator: User, subsite_create_data: SiteCreate) -> Site:
    """创建子站"""
    if await get_subsite(subsite_prefix_path=subsite_create_data.prefix_path):
        raise SubSiteExistException("该子站的路径前缀已存在")
    elif await get_subsite(subsite_name=subsite_create_data.name):
        raise SubSiteExistException("该子站的名称已存在")
    subsite = await Site.create(name=subsite_create_data.name, prefix_path=subsite_create_data.prefix_path,
                                reception_logo=subsite_create_data.reception_logo,
                                backstage_logo=subsite_create_data.backstage_logo,
                                recycled_delete_days=subsite_create_data.recycled_delete_days, creator=creator)
    # 创建子站对应的权限
    await Permission.create(name=f'{subsite.name}_子站权限', code_name=f'{subsite.prefix_path}_permission',
                            site=subsite)
    return subsite


# 删
@atomic()
async def delete_subsite(subsite_id: int, redis):
    """删除单个子站"""
    subsite: Site = await get_subsite(subsite_id=subsite_id)
    if subsite is None:
        raise SubSiteNotFindException("该子站不存在")
    await subsite.delete()
    # 图方便,直接把权限的缓存全清了
    await redis.flushdb()
    return True


# 改
@atomic()
async def modify_subsite(subsite_modify_data: SiteModify, redis):
    """
    修改单个子站信息
        1.如果站名或站点路由前缀被改变,则需要
    """
    # 查找站点数据库对象
    subsite: Site = await get_subsite(subsite_id=subsite_modify_data.subsite_id)
    if subsite is None:
        raise SubSiteNotFindException("该子站不存在")
    original_subsite_prefix_path = subsite.prefix_path
    original_subsite_name = subsite.name
    if original_subsite_prefix_path != subsite_modify_data.prefix_path and await get_subsite(
            subsite_prefix_path=subsite_modify_data.prefix_path):
        raise SubSiteExistException("该子站的路径前缀已存在")
    elif original_subsite_name != subsite_modify_data.name and await get_subsite(subsite_name=subsite_modify_data.name):
        raise SubSiteExistException("该子站的名称已存在")
    # 修改站点信息
    subsite_modify_dict = subsite_modify_data.dict(exclude={'subsite_id', })
    subsite.update_from_dict(subsite_modify_dict)
    await subsite.save()
    # 修改站点相关的权限名称
    await permission_curd.batch_modify_permissions_subsite_prefix_path(subsite, original_subsite_prefix_path,
                                                                       original_subsite_name)
    # 图方便,直接把权限的缓存全清了
    await redis.flushdb()
    return subsite
