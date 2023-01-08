from typing import Dict
from functools import wraps
from auth.curd import get_user_permissions

## 异常类


## 权限检查装饰器
class VerifyUserPermissions:
    """
    验证用户的权限的类装饰器
        1.初始化时,将所需的权限及其等级以Dict的形式传入
    """
    def __init__(self,need_permissions:Dict[str,int]) -> None:
        """传入所需的权限及其等级"""
        self.need_permissions = need_permissions
    
    async def __call__(self, func):
        @wraps(func)
        async def wrapper(*args,**kwargs):
            ## 获取用户权限
            user_permissions = await get_user_permissions(kwargs['current_user'],kwargs['request'])
            for need_permission_name,need_permission_level in self.need_permissions:
                current_user_permission_level = user_permissions.get(need_permission_name)
                if current_user_permission_level is None or current_user_permission_level < need_permission_level:
                    raise 
            tmp_func_res = func(*args, **kwargs)
            return tmp_func_res
        return wrapper