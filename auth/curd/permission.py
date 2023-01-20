from typing import Dict, List
from tortoise.transactions import atomic
from tortoise.expressions import Q, F
from auth.models import Permission, Group, User, GroupPermissionRel, UserGroupRel, UserPermissionRel
from subsite.models import Site
from topic.models import Topic


# 权限
# 自定义数据类型
class PermissionDict(dict):
    """
    权限数据类型
        1.重写了dict的元素设置方法,是较大的权限可以直接覆盖较小的权限
        2.这个对象用于放置权限等级,然后一次性写入redis
    """

    def __missing__(self, key):
        return None

    def __setitem__(self, key, value):
        if self[key] is None:
            super().__setitem__(key, value)
        else:
            if self[key] < value:
                super().__setitem__(key, value)


def permission_dict_mix(*permission_dict_list, permission_check=False) -> PermissionDict:
    """
    混合各个字典
        1.输出一个PermissionDict,表示最高权限字典对象
        2.每个权限读取时都必须调用这个函数来返回权限结果(为了加上__permissions_len来配合redis)
        3.permission_check 为True 则不加__permissions_len
    """
    tem_permission_dict = PermissionDict()
    for permission_dict in permission_dict_list:
        tmp_permission_dict = permission_dict.copy()
        if '__permissions_len' in tmp_permission_dict.keys():
            del tmp_permission_dict['__permissions_len']
        for k, v in tmp_permission_dict.items():
            tem_permission_dict[k] = v
    if not permission_check:
        # 插入融合后的权限字典长度,用于后面aioredis.hgetall方法能够区分出"有已存入的权限数据且为无任何权限"和"没有已存入的权限数据"这两种情况
        tem_permission_dict['__permissions_len'] = len(tem_permission_dict)
    return tem_permission_dict


# 异常类
class PermissionDeficiencies(Exception):
    """权限不足异常类"""
    pass


# CURD
# 查
# 将获取到的权限放进 redis 以加快读取速度
class PermissionsRedis:
    """将获取到的权限放进 redis 以加快读取速度"""

    def __init__(self, app, permission_source_name, ):
        """
        初始化一些数据
            1.在用户或用户组后增加字符串 permissions 来
        """
        self.permission_source_name = permission_source_name + '_permissions'
        self.redis = app.state.redis

    async def save(self, permissions) -> bool:
        """将权限数据存入redis"""
        await self.redis.hset(self.permission_source_name, mapping=permissions)
        return True

    async def load(self) -> Dict:
        """从redis中读取权限数据"""
        tmp_permissions = await self.redis.hgetall(self.permission_source_name)
        # 如果取回的dict的__permissions_len的值为None,说明redis中没有这个权限数据
        if tmp_permissions.get('__permissions_len') is None:
            return None
        # 如果__permissions_len不为None,返回权限
        # 因为存入redis中后再取出时,int类型会变为str类型,因此要先转化一下类型
        for k, v in tmp_permissions.items():
            tmp_permissions[k] = int(v)
        return tmp_permissions

    async def clear(self) -> bool:
        """从redis中删除权限数据"""
        await self.redis.delete(self.permission_source_name)
        return True


async def get_group_permissions(group: Group, app, update_redis=False):
    """获取用户组的权限"""
    # 先检查redis中有没有权限数据,如果有则直接读取,没有则对sql进行操作来读取
    # 生成用户组在redis中的 hash key,最后加上group(用于区分group权限)
    group_redis_name = group.name + '_group'
    group_redis_data = PermissionsRedis(app=app, permission_source_name=group_redis_name)
    # update_redis 用于决定是否要更新redis中的相关权限数据
    if not update_redis:
        group_redis_permissions = await group_redis_data.load()
        if not group_redis_permissions is None:
            # 如果redis有权限数据则直接返回结果
            return group_redis_permissions

    # 如果redis没有权限数据、或是update_redis为True,则去sql中读取,并在读取之后将权限数据写入redis
    tem_group_permissions_dict = PermissionDict()
    tmp_group_permissions = await GroupPermissionRel.filter(group=group).all()
    for group_permission in tmp_group_permissions:
        group_permission_obj = await group_permission.permission.first()
        group_permission_codename = group_permission_obj.code_name
        tem_group_permissions_dict[group_permission_codename] = group_permission.permission_level.value
    group_permissions = permission_dict_mix(tem_group_permissions_dict)
    # 这边为了配合update_redis, 确保redis中该hash的key中无数据, 先清空一下redis中的相关数据
    if update_redis:
        await group_redis_data.clear()
    # 在读取之后将权限数据写入redis
    await group_redis_data.save(group_permissions)
    return group_permissions


async def get_user_permissions(user: User, app, update_redis=False):
    """
    获取用户权限
        1.用户的权限包括其所属用户组权限
        2.权限都按最大权限来算
        3.update_redis 参数用于决定是否要更新 redis 中的相关权限数据
    """
    # 先检查redis中有没有权限数据,如果有则直接读取,没有则对sql进行操作来读取
    # 生成用户组在redis中的 hash key,最后加上user(用于区分user权限)
    user_redis_name = user.username + '_user'
    user_redis_data = PermissionsRedis(app=app, permission_source_name=user_redis_name)
    # update_redis 用于决定是否要更新redis中的相关权限数据
    if not update_redis:
        user_redis_permissions = await user_redis_data.load()
        if not user_redis_permissions is None:
            # 如果redis有权限数据则直接返回结果
            return user_redis_permissions

    # 如果redis没有权限数据、或是update_redis为True,则去sql中读取,并在读取之后将权限数据写入redis
    # 用户自身的权限
    tem_single_user_permissions_dict = PermissionDict()
    single_user_permissions = await UserPermissionRel.filter(user=user).all()
    for single_user_permission in single_user_permissions:
        single_user_permission_obj = await single_user_permission.permission.first()
        single_user_permission_codename = single_user_permission_obj.code_name
        tem_single_user_permissions_dict[
            single_user_permission_codename] = single_user_permission.permission_level.value

    # 找出用户的所有用户组,并得到其所拥有的权限
    tem_user_groups_permissions_list = []
    user_groups = await UserGroupRel.filter(user=user).all()
    for user_group in user_groups:
        user_group_obj = await user_group.group.first()
        user_group_permissions = await get_group_permissions(user_group_obj, app)
        tem_user_groups_permissions_list.append(user_group_permissions)

    # 将所有权限融合,取最高权限返回
    user_permissions = permission_dict_mix(tem_single_user_permissions_dict, *tem_user_groups_permissions_list)
    # 这边为了配合update_redis, 确保redis中该hash的key中无数据, 先清空一下redis中的相关数据
    if update_redis:
        await user_redis_data.clear()
    # 在读取之后将权限数据写入redis
    await user_redis_data.save(user_permissions)
    return user_permissions


async def get_all_permissions() -> List[Permission]:
    """获取所有权限"""
    all_permissions = await Permission.all()
    return all_permissions


async def get_subsite_permissions(subsite: Site):
    """获取与子站相关的权限"""
    subsite_permissions = await Permission.filter(site=subsite).all()
    return subsite_permissions


# 增
@atomic()
async def add_group_permissions(group_permissions, group: Group):
    """添加用户组的权限"""
    permission_list = [f"Q(id={permission_id})" for permission_id, _ in group_permissions]
    if permission_list:
        permission_list_str = ' | '.join(permission_list)
        permissions = await Permission.filter(eval(permission_list_str)).all()
        for permission in permissions:
            for permission_id, permission_level in group_permissions:
                if permission.id == permission_id:
                    await GroupPermissionRel.create(group=group, permission=permission,
                                                    permission_level=permission_level)


@atomic()
async def add_user_permissions(user_permissions, user: User):
    """添加用户的权限"""
    permission_list = [f"Q(id={permission_id})" for permission_id, _ in user_permissions]
    if permission_list:
        permission_list_str = ' | '.join(permission_list)
        permissions = await Permission.filter(eval(permission_list_str)).all()
        for permission in permissions:
            for permission_id, permission_level in user_permissions:
                if permission.id == permission_id:
                    await UserPermissionRel.create(user=user, permission=permission, permission_level=permission_level)


# 删
# 批量删除redis中的权限
async def batch_delete_redis_permissions(names, app):
    """批量删除redis中的权限"""
    for name in names:
        tmp_data_redis = PermissionsRedis(app=app, permission_source_name=name)
        await tmp_data_redis.clear()


@atomic()
async def clear_user_permission(user: User):
    """清空用户的权限"""
    clear_res = await UserPermissionRel.filter(user=user).delete()
    return clear_res


@atomic()
async def clear_group_permission(group: Group):
    """清空用户组的权限"""
    clear_res = await UserPermissionRel.filter(group=group).delete()
    return clear_res


# 改
@atomic()
async def batch_modify_permissions_subsite_prefix_path(subsite: Site, original_prefix_path, original_subsite_name):
    """
    批量修改子站相关的权限名称与路径前缀
        1.在子站的路由前缀名称或站名改变后调用(因为权限的名称和codename有部分是用它们来命名的)
    """
    now_subsite_name = subsite.name
    now_subsite_prefix_path = subsite.prefix_path
    # 更新操作
    subsite_permissions = await Permission.filter(site=subsite).all()
    for subsite_permission in subsite_permissions:
        subsite_permission.code_name = subsite_permission.code_name.replace(original_prefix_path, now_subsite_prefix_path, 1)
        subsite_permission.name = subsite_permission.name.replace(original_subsite_name, now_subsite_name, 1)
    await Permission.bulk_update(subsite_permissions, fields=['code_name', 'name'])


@atomic()
async def modify_permission_topic_prefix_path(topic: Topic, original_prefix_path, original_topic_title):
    """
    修改子站栏目相关的权限名称与路径前缀
        1.在子站栏目的路由前缀名称或站名改变后调用(因为权限的名称和codename有部分是用它们来命名的)
    """
    now_topic_title = topic.title
    now_topic_prefix_path = topic.prefix_path
    # 更新操作
    topic_permission = await Permission.filter(topic=topic).first()
    topic_permission.code_name = topic_permission.code_name.replace(f"_{original_prefix_path}_", f"_{now_topic_prefix_path}_")
    topic_permission.name = topic_permission.name.replace(f"_{original_topic_title}_", f"_{now_topic_title}_")
    await topic_permission.save()
