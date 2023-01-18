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

    def __init__(self, need_permissions=PermissionDict(),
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
            # 这个请求的参数都在kwargs中, 将其赋值给一个实例属性, 用于给其他方法共享
            self.this_request_kwargs = kwargs
            self.request, self.current_user = self.this_request_kwargs['general_permission_verify']
            # 如果用户被禁用,则直接返回用户被禁用的响应
            if self.current_user.is_disable:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                    detail='当前用户已被禁用,需继续使用请联系管理员')
            # 获取当前用户的权限
            self.user_permissions = await get_user_permissions(self.current_user, self.request.app)
            # 删除当前用户权限中用于redis标记的字段
            if '__permissions_len' in self.user_permissions:
                del self.user_permissions['__permissions_len']
            # 更新本次请求所需权限(self.need_permissions)将动态的所需权限整合进去
            # 根据 subsite_permission 动态更新权限
            await self._update_need_permissions_according_subsite()
            # 根据 topic_permission 动态更新权限
            await self._update_need_permissions_according_topic()
            # 验证用户权限
            self.check_success = self._check_need_permissions()
            # 如果权限不足,则返回权限不足的响应
            if not self.check_success:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='当前用户权限不足')
            tmp_func_res = await func(*args, **kwargs)
            return tmp_func_res
        return wrapper

    async def _update_need_permissions_according_subsite(self):
        """根据 subsite_permission 动态更新权限"""
        if not self.subsite_permission_level is None:
            # 检查依赖中的 subsite_id 参数是否存在
            subsite_id = self.this_request_kwargs.get('subsite_id')
            subsite_name = self.this_request_kwargs.get('subsite_name')
            subsite_prefix_path = self.this_request_kwargs.get('subsite_prefix_path')
            if subsite_id is None and subsite_name is None and subsite_prefix_path is None:
                # 如果 subsite_id 不存在,则检查依赖中的 subsite_data 参数中的subsite_id是否存在
                subsite_data: SiteModify = self.this_request_kwargs.get('subsite_data')
                if subsite_data is None:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='缺少必要的查询参数')
                # 检查依赖中的 subsite_data 的 subsite_id 参数是否存在
                if 'subsite_id' not in subsite_data.__fields__.keys():
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='缺少必要的查询参数')
                subsite_id = subsite_data.subsite_id
                subsite_name = None
                subsite_prefix_path = None
            # 通过 subsite_id 查找 subsite 数据库实例
            subsite = await subsite_curd.get_subsite(subsite_id=subsite_id, subsite_name=subsite_name,
                                                     subsite_prefix_path=subsite_prefix_path)
            if subsite is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='该子站不存在')
            # 通过 subsite.prefix_path 按照指定规则生成权限的 code_name
            subsite_permissions = {f'{subsite.prefix_path}_permission': self.subsite_permission_level}
            # 更新所需权限
            self.need_permissions = permission_dict_mix(self.need_permissions, subsite_permissions, permission_check=True)

    async def _update_need_permissions_according_topic(self):
        """根据 topic_permission 动态更新权限(待完善)"""
        pass

    def _get_need_permissions_superset_dict(self):
        """
        转化 self.need_permissions,将其键转化为其权限超集的元组
            1.(eg:{('all_site_permission','site_permission','site_topic_permission'):8})
        """
        superset_dict = dict()
        for need_permission, need_permission_level in self.need_permissions.items():
            if need_permission == 'all_site_permission':
                # 如果是需要 all_site_permission 权限,则超集为自身 
                permission_superset = ('all_site_permission',)
            elif need_permission.count('_') == 1:
                # 如果只有一个_,说明是需要子站权限,超集为 all_site_permission 和自身
                permission_superset = ('all_site_permission', need_permission)
            elif need_permission.count('_') == 2:
                # 如果有两个_,说明是需要子站栏目权限,超集为 all_site_permission、其所属子站权限和自身
                belong_to_site_permission = need_permission.split('_')
                belong_to_site_permission = f"{belong_to_site_permission[0]}_{belong_to_site_permission[2]}"
                permission_superset = ('all_site_permission', belong_to_site_permission, need_permission)
            else:
                raise Exception('存在未知的权限数据(_下划线数量大于2)')
            superset_dict[permission_superset] = need_permission_level
        self.need_permissions_superset_dict = superset_dict

    def _check_need_permissions(self):
        """
        验证当前用户权限是否符合 need_permissions 的要求
            1.先转化 self.need_permissions,将其键转化为其权限超集的元组
            2.将当前用户权限与权限超集进行比对,当前用户存在权限超集中的任意一个权限且权限等级大于等于要求的权限等级即通过当次验证
            3.如果check_result_res(验证结果字典) 的values全为True, 则所有验证都通过
        """
        # 先转化 self.need_permissions,将其键转化为其权限超集的元组
        self._get_need_permissions_superset_dict()
        # 将当前用户权限与权限超集进行比对
        # 创建一个验证结果字典(这个字典最后全为True才表示通过验证)
        check_result_res = dict()
        for permission_superset, need_permission_level in self.need_permissions_superset_dict.items():
            check_result_res[permission_superset] = False
            for permission_name in permission_superset:
                # 当前用户存在权限超集中的任意一个权限且权限等级大于等于要求的权限等级即通过当次验证
                user_permission_level = self.user_permissions.get(permission_name)
                if (not user_permission_level is None) and (user_permission_level >= need_permission_level):
                    # 通过验证则修改check_result_res并退出本次超集验证的循环
                    check_result_res[permission_superset] = True
                    break
        if False in check_result_res.values():
            # 如果 check_result_res 的values中存在False(即存在验证不通过的项目)
            return False
        # 如果check_result_res 的values全为True, 则所有验证都通过
        return True
