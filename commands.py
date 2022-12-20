## 命令行程序

import typer
from typing import Optional
from tortoise import run_async
from app.settings import get_settings
from auth.models import Permission,User,Group,GroupPermissionRel,UserGroupRel




tp = typer.Typer()
settings = get_settings()

@tp.command()
def initdb(drop: Optional[bool]=None):
    """
    初始化数据库
        --drop: 删除后重建数据库
    """
    print("Tortoise 暂不提供该功能")


@tp.command()
async def init_admin():
    """
    初始化管理员及全站权限
        1.初始管理员账号密码在环境变量中配置
        2.初始管理员拥有全站顶级权限
    """
    async def inner_func():
        ## 创建初始的全站控制权限
        all_site_permission = Permission(code_name='all_site_permission',name='所有子站的权限',description='控制所有子站的权限,与单个子站的权限相同,只是涵盖了所有子站')
        ## 创建初始的全站超级管理员组,并添加全站控制权限
        all_site_admin_group = Group(name='全站超级管理员组',description='初始全站超级管理员组')
        group_permission = GroupPermissionRel(permission_level=8)   ## 这边需要先创建中间表的记录,然后通过这个记录建立权限与组关系
        group_permission.group = all_site_admin_group
        group_permission.permission = all_site_permission
        admin = User(username=settings.AUTH_INIT_ADMIN_USERNAME,description='初始全站超级管理员')
        admin.password = settings.AUTH_INIT_ADMIN_PASSWORD
        user_group = UserGroupRel()
        user_group.user = admin
        user_group.group = all_site_admin_group
        await group_permission.save()
        await user_group.save()
        print("管理员用户创建成功!")
    run_async(inner_func())


if __name__ == '__main__':
    tp()