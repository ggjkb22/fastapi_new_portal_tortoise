
from typing import Optional, Set
from tortoise.transactions import atomic
from tortoise.expressions import Q
from auth.models import Group, User, UserGroupRel, GroupPermissionRel
from auth.schemas.user import MyselfGroupsResponse
from auth.schemas.group import GroupCreate, GroupModify
from auth.curd import permission as permission_curd


# 用户组
# 异常类
class GroupNotFindException(Exception):
    """未找到用户组的异常类"""
    pass


class GroupExistException(Exception):
    """用户组已存在的异常类"""
    pass


# CURD
# 查
async def get_group(group_id: Optional[int] = None, group_name: Optional[str] = None) -> Group:
    """获取单个用户组"""
    if group_id:
        db_query = await Group.get_or_none(id=group_id)
    elif group_name:
        db_query = await Group.get_or_none(name=group_name)
    else:
        raise GroupNotFindException('未提供查询参数')
    return db_query


async def get_group_info(*, group_id: Optional[int] = None, group_name: Optional[str] = None, app):
    """获取单个用户组信息"""
    pass


async def get_group_range(page: int, limit: int):
    """
    获取用户组列表(分页)
        1.offset 为 page - 1 * limit
    """
    offset_arg = (page - 1) * limit
    group_range = await Group.all().offset(offset_arg).limit(limit)
    return group_range


async def get_user_groups(user: User):
    """获取单个用户所属的所有用户组"""
    user_groups_rels = await UserGroupRel.filter(user=user).select_related('group').all()
    user_groups = []
    for user_groups_rel in user_groups_rels:
        group = await user_groups_rel.group
        user_group_obj = {
            'id': group.id,
            'name': group.name,
            'description': group.description,
            'create_datetime': group.create_datetime,
            'modify_datetime': group.modify_datetime,
            'join_group_datetime': user_groups_rel.join_datetime
        }
        user_group = MyselfGroupsResponse.parse_obj(user_group_obj)
        user_groups.append(user_group)
    user_groups = tuple(user_groups)
    return user_groups


# 增
@atomic()
async def create_group(group_create_data: GroupCreate) -> Group:
    """创建用户组"""
    if await get_group(group_name=group_create_data.name):
        raise GroupExistException("该用户组已存在")
    group = await Group.create(name=group_create_data.name, description=group_create_data.description)
    # 添加用户组的权限
    await permission_curd.add_group_permissions(group_create_data.permissions, group)
    return group


# 删
@atomic()
async def delete_groups(groups_id: Set[int], app):
    """删除用户组(单个或多个)"""
    groups_id_list = [f"Q(id={group_id})" for group_id in groups_id if group_id != 1]
    if groups_id_list:
        groups_id_list_str = ' | '.join(groups_id_list)
        # 需删除的用户组的 queryset
        tmp_filter_queryset = Group.filter(eval(groups_id_list_str))
        # 删除 redis 中的用户组权限(先取出所有name)
        tmp_groups_name = await tmp_filter_queryset.all().values_list('name', flat=True)
        delete_count = len(tmp_groups_name)
        # 删除用户组
        await tmp_filter_queryset.delete()
        await permission_curd.batch_delete_redis_permissions([tmp_group_name + '_group' for tmp_group_name in tmp_groups_name], app)
        return delete_count
    else:
        raise GroupNotFindException('用户组不存在')


# 改
@atomic()
async def modify_group(group_modify_data: GroupModify, app):
    """修改用户组"""
    # 获取用户组数据库对象
    group = await get_group(group_id=group_modify_data.group_id)
    if group is None:
        raise GroupNotFindException('该用户组不存在')

    # 修改用户组的名称、描述
    group.name = group_modify_data.name
    group.description = group_modify_data.description
    await group.save()

    # 更新用户组所拥有的权限(先清空再重新添加,最后更新redis中的权限数据)
    await GroupPermissionRel.filter(group=group).delete()
    await permission_curd.add_group_permissions(group_modify_data.permissions, group)
    await permission_curd.get_group_permissions(group, app, update_redis=True)
    return True


