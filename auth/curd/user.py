from datetime import datetime
from typing import Optional, Set, Tuple
from tortoise.transactions import atomic
from tortoise.expressions import Q
from tortoise.functions import Count
from auth.models import Group, User, UserGroupRel, UserPermissionRel
from auth.schemas.user import UserCreate, UserModify, MyselfModify, GroupUserResponse, GroupUsersResponse,\
                            MyselfResponse
from auth.curd import permission as auth_permission_curd
from auth.curd import group as auth_group_curd


# 用户
# 异常类
class UserNotFindException(Exception):
    """未找到用户的异常类"""
    pass


class UserExistException(Exception):
    """用户已存在的异常类"""
    pass


# CURD
# 查
async def get_user(user_id: Optional[int] = None, username: Optional[str] = None) -> User:
    """获取单个用户信息"""
    if user_id:
        db_query = await User.get_or_none(id=user_id)
    elif username:
        db_query = await User.get_or_none(username=username)
    else:
        raise UserNotFindException('未提供查询参数')
    return db_query


async def get_user_info(*, user_id: Optional[int] = None, username: Optional[str] = None, app):
    """获取单个用户信息"""
    # 获取User对象
    appoint_user = await get_user(user_id=user_id, username=username)
    if appoint_user is None:
        raise UserNotFindException('未找到该用户')
    # 获取指定用户所属的用户组
    user_groups = await auth_group_curd.get_user_groups(user=appoint_user)
    # 获取指定用户所拥有的权限
    user_permissions = await auth_permission_curd.get_user_permissions(user=appoint_user, app=app)
    return MyselfResponse(id=appoint_user.id, username=appoint_user.username, description=appoint_user.description,
                          create_datetime=appoint_user.create_datetime, modify_datetime=appoint_user.modify_datetime,
                          groups=user_groups, permissions=user_permissions)


async def get_user_range(page: int, limit: int):
    """获取用户列表(分页)"""
    offset_arg = (page - 1) * limit
    users_count = await User.annotate(total_count=Count('id')).values_list('total_count', flat=True)
    users_count = users_count[0]
    user_range = await User.all().offset(offset_arg).limit(limit)
    return users_count, user_range


async def get_group_users(group: Group, page, limit) -> Tuple[User, datetime]:
    """获取单个用户组下的所有用户"""
    offset_arg = (page - 1) * limit
    group_users_rels_filter = UserGroupRel.filter(group=group)
    group_users_count = await group_users_rels_filter.count()
    group_users_rels = await group_users_rels_filter.select_related('user').offset(offset_arg).limit(limit)
    print(group_users_rels)
    group_users = []
    for group_users_rel in group_users_rels:
        user = group_users_rel.user
        group_user_obj = {
            'username': user.username,
            'description': user.description,
            'is_disable': user.is_disable,
            'join_group_datetime': group_users_rel.join_datetime
        }
        group_user = GroupUserResponse.parse_obj(group_user_obj)
        group_users.append(group_user)
    group_users = list(group_users)
    group_users = GroupUsersResponse(total_count=group_users_count, group_users=group_users)
    return group_users


# 增
@atomic()
async def add_user_groups(need_groups, user: User):
    """添加用户的用户组"""
    groups_list = [f"Q(id={group_id})" for group_id in need_groups]
    if groups_list:
        groups_list_str = ' | '.join(groups_list)
        groups = await Group.filter(eval(groups_list_str)).all()
        for group in groups:
            await UserGroupRel.create(user=user, group=group)


@atomic()
async def create_user(user_create_data: UserCreate) -> User:
    """创建单个用户"""
    if await get_user(username=user_create_data.username):
        raise UserExistException("该用户已存在")
    user = User(username=user_create_data.username, description=user_create_data.description,
                is_disable=user_create_data.is_disable)
    user.password = user_create_data.password
    await user.save()
    # 添加用户的用户组
    await add_user_groups(user_create_data.groups, user)
    # 添加用户的权限
    await auth_permission_curd.add_user_permissions(user_create_data.permissions, user)
    return user


# 删
@atomic()
async def delete_users(*, users_id=Set[int], app):
    """删除用户(单个或批量)"""
    users_id_list = [f"Q(id={user_id})" for user_id in users_id if user_id != 1]
    if users_id_list:
        users_id_list_str = ' | '.join(users_id_list)
        # 需删除的用户的 queryset
        tmp_filter_queryset = User.filter(eval(users_id_list_str))
        # 删除 redis 中的用户权限(先取出所有name)
        tmp_users_username = await tmp_filter_queryset.all().values_list('username', flat=True)
        delete_count = len(tmp_users_username)
        # 删除用户
        await tmp_filter_queryset.delete()
        # 删除redis中的用户权限
        await auth_permission_curd.batch_delete_redis_permissions(
            [tmp_user_username + '_user' for tmp_user_username in tmp_users_username],
            app)
        return delete_count
    else:
        raise UserNotFindException('该用户不存在')


# 改
@atomic()
async def modify_user(user_modify_data: UserModify, app):
    """修改用户(包含用户的用户组、密码、权限等)"""
    update_data = user_modify_data.dict(exclude_none=True)
    # 获取用户数据库对象
    user = await get_user(user_id=update_data['user_id'])
    if user is None:
        raise UserNotFindException('该用户不存在')
    # 更新用户备注与密码
    # 不管description是None还是str都直接更新进去
    user.description = update_data.get('description')
    user.is_disable = update_data.get('is_disable')
    # 如果有传入符合要求的新密码,则对当前用户的密码进行修改
    update_data_psw = update_data.get('password')
    if update_data_psw:
        user.password = update_data_psw
    await user.save()

    # 更新用户所属的用户组(先清空再重新添加)
    await UserGroupRel.filter(user=user).delete()
    await add_user_groups(update_data['groups'], user)

    # 更新用户所拥有的权限(先清空再重新添加,最后更新redis中的权限数据)
    await UserPermissionRel.filter(user=user).delete()
    await auth_permission_curd.add_user_permissions(update_data['permissions'], user)
    await auth_permission_curd.get_user_permissions(user, app, update_redis=True)
    return True


@atomic()
async def modify_myself(current_user: User, myself_modify_data: MyselfModify):
    """
    修改当前用户信息(只能修改小部分无关紧要的信息)
        1.目前只能修改密码
    """
    update_data = myself_modify_data.dict(exclude_none=True)
    # 如果有传入符合要求的新密码,则对当前用户的密码进行修改
    update_data_psw = update_data.get('password')
    if update_data_psw:
        current_user.password = update_data_psw
        await current_user.save()
        return True
    return False
