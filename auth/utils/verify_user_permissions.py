from typing import Dict
from functools import wraps
from fastapi import HTTPException, status
from auth.curd.permission import get_user_permissions

# 权限检查
# 异常类
class PermissionVerifyFailed(Exception):
    """用户权限验证失败类"""
    pass


# 权限检查装饰器
class VerifyUserPermissions:
    """
    验证用户的权限的类装饰器
        1.初始化时,将所需的权限及其等级以Dict的形式传入
    """

    def __init__(self, need_permissions: Dict[str, int]) -> None:
        """传入所需的权限及其等级"""
        self.need_permissions = need_permissions

    def __call__(self, func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # 获取用户权限
            request, current_user = kwargs['general_permission_verify']
            user_permissions = await get_user_permissions(current_user, request.app)
            not_enough_permission_error = HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='当前用户权限不足')
            user_all_site_permission = user_permissions.get('all_site_permission')
            # 验证用户权限
            if user_all_site_permission:
                # 如果有 all_site_permission 权限,则只要将 all_site_permission 的等级与所需权限等级比较
                for _, need_permission_level in self.need_permissions.items():
                    if int(user_all_site_permission) < int(need_permission_level):
                        raise not_enough_permission_error
            else:
                # 否则依次对照所需权限
                for need_permission_name, need_permission_level in self.need_permissions.items():
                    current_user_permission_level = user_permissions.get(need_permission_name)
                    if current_user_permission_level is None or int(current_user_permission_level) < int(
                            need_permission_level):
                        raise not_enough_permission_error
            tmp_func_res = await func(*args, **kwargs)
            return tmp_func_res
        return wrapper
