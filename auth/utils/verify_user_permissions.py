from typing import Dict
from functools import wraps
from fastapi import HTTPException, status
from auth.curd import get_user_permissions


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
            # 验证用户权限
            for need_permission_name, need_permission_level in self.need_permissions.items():
                current_user_permission_level = user_permissions.get(need_permission_name)
                if current_user_permission_level is None or int(current_user_permission_level) < int(
                        need_permission_level):
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='当前用户权限不足')
            tmp_func_res = await func(*args, **kwargs)
            return tmp_func_res

        return wrapper
