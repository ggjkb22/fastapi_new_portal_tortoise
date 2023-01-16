# 数据库增删改查

from typing import Optional
from tortoise.expressions import Q
from tortoise.transactions import atomic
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
    if subsite_id is None and subsite_prefix_path is None and subsite_name is None:
        raise SubSiteNotFindException('未提供查询参数')
    db_query = await Site.get_or_none(Q(id=subsite_id) | Q(prefix_path=subsite_prefix_path) | Q(name=subsite_name))
    return db_query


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
    # 修改站点信息
    subsite_modify_dict = subsite_modify_data.dict(exclude={'subsite_id', })
    subsite.update_from_dict(subsite_modify_dict)
    await subsite.save()
    # 修改站点相关的权限名称
    await permission_curd.batch_modify_permissions_subsite_prefix_path(subsite, original_subsite_prefix_path,
                                                                       original_subsite_name)
    # 图方便,直接把权限的缓存全清了
    await redis.flushdb()
    return True
