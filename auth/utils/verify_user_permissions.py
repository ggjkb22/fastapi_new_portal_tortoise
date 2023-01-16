from typing import Dict, Optional
from functools import wraps
from fastapi import HTTPException, status
from auth.curd.permission import get_user_permissions, PermissionDict, permission_dict_mix
from subsite.schemas import SiteModify
from subsite import curd as subsite_curd


# 权限检查
# 异常类
class PermissionVerifyFailed(Exception):
    """用户权限验证失败异常类"""
    pass


class PermissionCheckArgsNotFind(Exception):
    """用于权限验证的参数未找到异常类"""
    pass


# 权限检查装饰器
class VerifyUserPermissions:
    """
    验证用户的权限的类装饰器
        1.初始化时,将所需的权限及其等级以Dict的形式传入
    """

    def __init__(self, need_permissions: Optional[PermissionDict] = PermissionDict(),
                 subsite_permission_level: Optional[int] = None,
                 topic_permission_level: Optional[int] = None, ) -> None:
        """
        传入所需的权限及其等级
            1. need_permissions 明确知道需要什么的权限 (静态)
            2. subsite_permission_level 本次请求的相关子站权限等级 (动态), 必须通过 subsite_data 参数来获取 subsite_id
            3. topic_permission_level 本次请求的相关子站栏目权限等级 (动态), 必须通过 topic_data 参数来获取 topic_id
            4. user_permissions 用户拥有的权限
        """

        self.need_permissions = need_permissions
        self.subsite_permission_level = subsite_permission_level
        self.topic_permission_level = topic_permission_level
        self.user_permissions = None
        self.this_request_kwargs = None
        self.check_success = False

    def __call__(self, func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            not_enough_permission_error = HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='当前用户权限不足')
            # 这个请求的参数都在kwargs中, 将其赋值给一个实例属性, 用于给其他方法共享
            self.this_request_kwargs = kwargs
            self.request, self.current_user = self.this_request_kwargs['general_permission_verify']
            # 获取当前用户的权限
            self.user_permissions = await get_user_permissions(self.current_user, self.request.app)
            # 更新本次请求所需权限(self.need_permissions)将动态的所需权限整合进去
            # 根据 subsite_permission 动态更新权限
            await self._update_need_permissions_according_subsite()
            # 根据 topic_permission 动态更新权限
            await self._update_need_permissions_according_topic()

            # 验证用户权限
            self._check_need_permissions()
            # 如果权限不足,则返回权限不足的响应
            if not self.check_success:
                raise not_enough_permission_error
            tmp_func_res = await func(*args, **kwargs)
            return tmp_func_res
        return wrapper

    async def _update_need_permissions_according_subsite(self):
        """根据 subsite_permission 动态更新权限"""
        if not self.subsite_permission_level is None:
            # 检查依赖中的 subsite_data 参数是否存在
            subsite_data: SiteModify = self.this_request_kwargs.get('subsite_data')
            if subsite_data is None:
                raise PermissionCheckArgsNotFind('依赖项函数缺少 subsite_data 参数')
            # 检查依赖中的 subsite_data 的 subsite_id 参数是否存在
            if 'subsite_id' not in subsite_data.__fields__.keys():
                raise PermissionCheckArgsNotFind('依赖项函数的 subsite_data 缺少 subsite_id 参数')
            # 通过 subsite_id 查找 subsite 数据库实例
            subsite = await subsite_curd.get_subsite(subsite_id=subsite_data.subsite_id)
            if subsite is None:
                raise subsite_curd.SubSiteNotFindException("该子站不存在")
            # 通过 subsite.prefix_path 按照指定规则生成权限的 code_name
            subsite_permissions = {f'{subsite.prefix_path}_permission': self.subsite_permission_level}
            # 更新所需权限
            self.user_permissions = permission_dict_mix(self.user_permissions, subsite_permissions)

    async def _update_need_permissions_according_topic(self):
        """根据 topic_permission 动态更新权限"""
        pass

    def _check_need_permissions(self):
        """验证当前用户权限是否符合 need_permissions 的要求"""
        # 如果有用户有 all_site_permission 权限,则只要将 all_site_permission 的等级与所需权限need_permissions中的等级比较
        user_all_site_permission = self.user_permissions.get('all_site_permission')

        for need_permission_name, need_permission_level in self.need_permissions.items():
            if user_all_site_permission:

            current_user_permission_level = self.user_permissions.get(need_permission_name)
            if current_user_permission_level is None or int(current_user_permission_level) < int(
                    need_permission_level):

    def _check_for_all_site_permission(self):
        """
        验证当前用户的all_site_permission权限是否符合 need_permissions 的要求
            1. 如果有用户有 all_site_permission 权限,则只要将 all_site_permission 的等级与所需权限need_permissions中的等级比较
            2. 如果all_site_permission 小于 need_permissions 中的任一权限,则返回False
        """
        user_all_site_permission = self.user_permissions.get('all_site_permission')
        if user_all_site_permission:
            for _, need_permission_level in self.need_permissions.items():
                # 如果当前用户的 all_site_permission 权限小于任一所需权限,
                if int(user_all_site_permission) < int(need_permission_level):
                    return False
            return True
        return False

    def _check_for_other_permissions(self):
        """
        依次对照所需权限及其等级
        """
        for need_permission_name, need_permission_level in self.need_permissions.items():
            current_user_permission_level = self.user_permissions.get(need_permission_name)
            if current_user_permission_level is None or int(current_user_permission_level) < int(
                    need_permission_level):
                return False
        # for need_permission_name, need_permission_level in self.need_permissions.items():
        #     current_user_permission_level = self.user_permissions.get(need_permission_name)
        #     if current_user_permission_level is None or int(current_user_permission_level) < int(
        #             need_permission_level):
        #         raise self.not_enough_permission_error


