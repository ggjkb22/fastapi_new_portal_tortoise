from typing import Dict, Optional
from functools import wraps
from fastapi import HTTPException, status
from auth.curd.permission import get_user_permissions, PermissionDict, permission_dict_mix
from subsite.schemas import SiteModify
from subsite import curd as subsite_curd
from topic import curd as topic_curd
from topic.models import Topic
from content import curd as content_curd
from content.models import Content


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

    def __init__(self, need_permissions: Optional[Dict] = None,
                 subsite_permission_level: Optional[int] = None,
                 topic_permission_level: Optional[int] = None,
                 content_topic_permission: bool = False,
                 content_topic_relevance: bool = False) -> None:
        """
        传入所需的权限及其等级
            1. need_permissions 明确知道需要什么的权限 (静态)
            2. subsite_permission_level 本次请求的相关子站权限等级 (动态), 必须通过 subsite_data 参数来获取 subsite_id
            3. topic_permission_level 本次请求的相关子站栏目权限等级 (动态), 必须通过 topic_data 参数来获取 topic_id
            4. content_topic_permission 本次请求的子站栏目内容权限, 依托于topic_permission_level, 并进一步检查当前操作内容的请求是否来自与内容创建者
            5. content_topic_relevance 与content_topic_permission不同的是, 它只用于通过content_id获取topic_id进行栏目权限验证
            6. user_permissions 用户拥有的权限
            ****************
            非常重要的一点：
                装饰器的 __init__ 只会在开启服务时运行一次,因此__init__里面的带下划线_的实例变量不要用任何办法去修改它,
                否则实例的变量会因重复修改而混乱,
                因此我们需要使用实例变量来在实例方法中共享数据时，应通过新建一个实例变量来实现
            ****************
        """
        self._need_permissions = dict() if need_permissions is None else need_permissions
        self._subsite_permission_level = subsite_permission_level
        self._topic_permission_level = topic_permission_level
        self._content_topic_permission = content_topic_permission
        self._content_topic_relevance = content_topic_relevance

        # 以下实例变量单纯是为了配合ide的拼写检测而创建
        self.this_request_kwargs = None
        self.need_permissions = None
        self.user_permissions = None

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
            # 获取需要的权限
            self.need_permissions = self._need_permissions
            # 获取当前用户的权限
            self.user_permissions = await get_user_permissions(self.current_user, self.request.app)
            # 删除当前用户权限中用于redis标记的字段
            if '__permissions_len' in self.user_permissions:
                del self.user_permissions['__permissions_len']
            # 更新本次请求所需权限(self._need_permissions)将动态的所需权限整合进去
            # 根据 subsite_permission 动态更新权限
            await self._update_need_permissions_according_subsite()
            # 根据 topic_permission 动态更新权限
            await self._update_need_permissions_according_topic()
            # 验证用户权限
            check_success = self._check_need_permissions()
            # 当content_topic_permission为真时,检查内容创建者与请求者是否相同,如果相同,则直接允许操作
            is_content_creator = False
            if self._content_topic_permission:
                is_content_creator = await self._check_currentuser_is_creator()
            # 如果权限不足,则返回权限不足的响应
            if not check_success and not is_content_creator:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='当前用户权限不足')
            tmp_func_res = await func(*args, **kwargs)
            return tmp_func_res
        return wrapper

    async def _update_need_permissions_according_subsite(self):
        """
        根据 subsite_permission 动态更新权限
            1.从规定的参数名(subsite_xxx)中取出用于找到subsite数据库实例的参数
        """
        if not self._subsite_permission_level is None:
            # 检查依赖中的 subsite_id 或 subsite_prefix_path 参数是否存在
            subsite_id = self.this_request_kwargs.get('subsite_id')
            subsite_prefix_path = self.this_request_kwargs.get('subsite_prefix_path')
            if subsite_id is None and subsite_prefix_path is None:
                # 如果 subsite_id 不存在,则检查依赖中的 subsite_data 参数中的subsite_id是否存在
                subsite_data: SiteModify = self.this_request_kwargs.get('subsite_data')
                if subsite_data is None:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='缺少必要的查询参数')
                # 检查依赖中的 subsite_data 的 subsite_id 参数是否存在
                if 'subsite_id' not in subsite_data.__fields__.keys():
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='缺少必要的查询参数')
                subsite_id = subsite_data.subsite_id
                subsite_prefix_path = None
            # 通过 subsite_id 查找 subsite 数据库实例
            subsite = await subsite_curd.get_subsite(subsite_id=subsite_id,
                                                     subsite_prefix_path=subsite_prefix_path)
            if subsite is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='该子站不存在')
            # 通过 subsite.prefix_path 按照指定规则生成权限的 code_name
            subsite_permissions = {f'{subsite.prefix_path}_permission': self._subsite_permission_level}
            # 更新所需权限(要新建一个实例变量,不要直接修改)
            self.need_permissions = permission_dict_mix(self._need_permissions, subsite_permissions, permission_check=True)

    async def _update_need_permissions_according_topic(self):
        """
        根据 topic_permission 动态更新权限
            1.从规定的参数名(topic_xxx)中取出用于找到topic数据库实例的参数
        """
        if not self._topic_permission_level is None:
            # 检查依赖中的 topic_id 或 topic_prefix_path 参数是否存在
            topic_id = self.this_request_kwargs.get('topic_id')
            topic_prefix_path = self.this_request_kwargs.get('topic_prefix_path')
            # 如果 content_topic_permission 为True, 则使用content_id查到的内容实例进行对应的topic_id的查找
            if self._content_topic_permission or self._content_topic_relevance:
                topic_id = await self._get_content_topic()
            # 如果 topic_id 或 topic_prefix_path 不存在,则检查依赖中的 topic_data 参数中的topic_id是否存在
            if topic_id is None and topic_prefix_path is None:
                topic_data = self.this_request_kwargs.get('topic_data')
                if topic_data is None:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='topic缺少必要的查询参数')
                # 检查依赖中的 topic_data 的 topic_id 参数是否存在
                if 'topic_id' not in topic_data.__fields__.keys():
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='topic缺少必要的查询参数')
                topic_id = topic_data.topic_id
                topic_prefix_path = None
            # 通过 topic_id 查找 topic 数据库实例
            topic = await topic_curd.get_topic(topic_id=topic_id,
                                               topic_prefix_path=topic_prefix_path)
            if topic is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='该子站栏目不存在')
            # 通过 subsite.prefix_path与topic 按照指定规则生成权限的 code_name
            subsite = await topic.subsite.first()
            toopic_permissions = {f'{subsite.prefix_path}_{topic.prefix_path}_permission': self._topic_permission_level}
            # 更新所需权限(要新建一个实例变量,不要直接修改)
            self.need_permissions = permission_dict_mix(self.need_permissions, toopic_permissions, permission_check=True)

    async def _get_content_topic(self):
        """返回内容对应的topic_id"""
        # 如果 content_topic_permission 为真, 则使用content_id查到的内容实例进行对应的topic_id的查找
        if self._content_topic_permission or self._content_topic_relevance:
            content_id = self.this_request_kwargs.get('content_id')
            if content_id is None:
                content_data = self.this_request_kwargs.get('content_data')
                if content_data is None:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='content缺少必要的查询参数')
                # 检查依赖中的 topic_data 的 topic_id 参数是否存在
                if 'content_id' not in content_data.__fields__.keys():
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='content缺少必要的查询参数')
                content_id = content_data.content_id
            # 查找Content的内容创建者
            self.content: Content = await content_curd.get_content(content_id=content_id)
            if self.content is None:
                raise content_curd.ContentNotFindException("该栏目内容不存在")
            # 查找content的topic
            tmp_topic: Topic = await self.content.topic.first()

            topic_id = tmp_topic.id
            return topic_id

    async def _check_currentuser_is_creator(self):
        """
        当 content_topic_permission 为真时,验证当前请求用户是否是该内容的创建者
            1.如果当前用户没有有对应栏目的终审权限,则需要是内容创建者才可以操作内容
        """
        if self._content_topic_permission:
            tmp_content_creator = await self.content.creator.first()
            content_creator_id = tmp_content_creator.id
            current_user_id = self.current_user.id
            return current_user_id == content_creator_id

    def _get_need_permissions_superset_dict(self):
        """
        转化 self._need_permissions,将其键转化为其权限超集的元组
            1.(eg:{('all_site_permission','site_permission','site_topic_permission'):8})
        """
        superset_dict = PermissionDict()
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
                raise Exception('存在未知的权限数据(下划线_数量大于2)')
            superset_dict[permission_superset] = need_permission_level
        self.need_permissions_superset_dict = superset_dict

    def _check_need_permissions(self):
        """
        验证当前用户权限是否符合 need_permissions 的要求
            1.先转化 self._need_permissions,将其键转化为其权限超集的元组
            2.将当前用户权限与权限超集进行比对,当前用户存在权限超集中的任意一个权限且权限等级大于等于要求的权限等级即通过当次验证
            3.如果check_result_res(验证结果字典) 的values全为True, 则所有验证都通过
        """
        # 先转化 self._need_permissions,将其键转化为其权限超集的元组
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
