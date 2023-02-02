# app的启动与停止事件

import aioredis
from tortoise.transactions import atomic
from auth.models import Permission, User, Group, GroupPermissionRel, UserGroupRel
from auth.curd import user as auth_curd
from app.settings import get_settings

settings = get_settings()


async def connect_redis_pool(db_num,decode_responses=True):
    """创建redis异步连接池"""
    redis = await aioredis.from_url(
        url=settings.REDIS_HOST, port=settings.REDIS_PORT, password=settings.REDIS_PASSWORD, db=db_num,
        encoding='utf-8', decode_responses=decode_responses
    )
    redis.setex
    return redis


@atomic()
async def detection_admin_inited(app):
    """
    自动初始化管理员及权限
        1.原来是放在启动事件中运行,但在gunicorn多进程下这样做初始化会出问题,因此将其作为一个路由,通过首次的get请求来进行初始化
    """
    admin_user = await auth_curd.get_user(username=settings.AUTH_INIT_ADMIN_USERNAME)
    if admin_user is None:
        print("检测到首次开启服务,正在初始化内置管理员及相关权限")
        # 创建初始的全站控制权限
        all_site_permission = await Permission.create(code_name='all_site_permission', name='所有子站的权限',
                                                      description='控制所有子站的权限,与单个子站的权限相同,只是涵盖了所有子站')
        # 创建初始的全站超级管理员组,并添加全站控制权限
        all_site_admin_group = await Group.create(name='全站超级管理员组', description='初始全站超级管理员组')
        group_permission = GroupPermissionRel(permission_level=8)  # 这边需要先创建中间表的记录,然后通过这个记录建立权限与组关系
        group_permission.group = all_site_admin_group
        group_permission.permission = all_site_permission
        await group_permission.save()
        # 创建初始管理员,与全站超级管理员组关联
        admin = User(username=settings.AUTH_INIT_ADMIN_USERNAME, description='初始全站超级管理员')
        admin.password = settings.AUTH_INIT_ADMIN_PASSWORD
        await admin.save()
        user_group = UserGroupRel()
        user_group.user = admin
        user_group.group = all_site_admin_group
        await user_group.save()
        print("管理员用户创建成功!")
        print("检测到首次开启服务,正在重置Redis数据")
        redis = app.state.redis
        await redis.flushdb()
        await redis.close()
        print("Redis数据重置成功")
        return True
    else:
        print("检测到非首次开启服务,无需初始化管理员及相关权限")
        return False



