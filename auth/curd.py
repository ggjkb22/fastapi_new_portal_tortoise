## 数据库curd逻辑
from typing import Optional,Set,Tuple
from tortoise.expressions import Q,F
from tortoise.transactions import atomic
from .models import User,Permission,Group,UserGroupRel,UserPermissionRel,GroupPermissionRel
from .schemas import UserCreate,GroupCreate,PermissionCreate


## curd 逻辑功能封装

## 权限
## 自定义数据类型
class PermissionDict(dict):
    """
    权限数据类型
        1.重写了dict的元素设置方法,是较大的权限可以直接覆盖较小的权限
        2.这个对象用于放置权限等级,然后一次性写入redis
    """
    def __missing__(self,key):
        return None    

    def __setitem__(self,key,value):
        if self[key] is None:
            super().__setitem__(key,value)
        else:
            if self[key] < value:
                super().__setitem__(key,value)


def permission_dict_mix(*permission_dict_list) -> PermissionDict:
    """
    混合各个字典
        1.输出一个PermissionDict,表示最高权限字典对象
        2.每个权限读取时都必须调用这个函数来返回权限结果(为了加上__permissions_len来配合redis)
    """
    tem_permission_dict = PermissionDict()
    for permission_dict in permission_dict_list:
        for k,v in permission_dict.items():
             if k != '__permissions_len':
                tem_permission_dict[k] = v
    ## 插入融合后的权限字典长度,用于后面aioredis.hgetall方法能够区分出"有已存入的权限数据且为无任何权限"和"没有已存入的权限数据"这两种情况
    tem_permission_dict['__permissions_len'] = len(tem_permission_dict)
    return tem_permission_dict


## 异常类
class PermissionDeficiencies(Exception):
    """权限不足异常类"""
    pass


## CURD
### 查
#### 将获取到的权限放进 redis 以加快读取速度
class PermissionsRedis:
    """将获取到的权限放进 redis 以加快读取速度"""
    def __init__(self, app, permission_source_name,):
        """
        初始化一些数据
            1.在用户或用户组后增加字符串 permissions 来
        """
        self.permission_source_name = permission_source_name + '_permissions'
        self.redis = app.state.redis

    async def save(self,permissions):
        """将权限数据存入redis"""
        await self.redis.hset(self.permission_source_name, mapping=permissions)

    async def load(self):
        """从redis中读取权限数据"""
        tmp_permissions = await self.redis.hgetall(self.permission_source_name)
        ## 如果取回的dict的__permissions_len的值为None,说明redis中没有这个权限数据
        if tmp_permissions.get('__permissions_len') is None:
            return None
        ## 如果__permissions_len不为None,返回权限
        return tmp_permissions


async def get_group_permissions(group:Group,app):
    """获取用户组的权限"""
    ## 先检查redis中有没有权限数据,如果有则直接读取,没有则对sql进行操作来读取
    ## 生成用户组在redis中的 hash key,最后加上group(用于区分group权限)
    group_redis_name = group.name + '_group'
    group_redis_data = PermissionsRedis(app=app,permission_source_name=group_redis_name)
    group_redis_permissions = await group_redis_data.load()
    if not group_redis_permissions is None:
        ## 如果redis有权限数据则直接返回结果
        return group_redis_permissions
    
    ## 如果redis没有权限数据则去sql中读取,并在读取之后将权限数据写入redis
    tem_group_permissions_dict = PermissionDict()
    tmp_group_permissions = await GroupPermissionRel.filter(group=group).all()
    for group_permission in tmp_group_permissions:
        group_permission_obj = await group_permission.permission.first()
        group_permission_codename = group_permission_obj.code_name
        tem_group_permissions_dict[group_permission_codename] = group_permission.permission_level.value
    group_permissions = permission_dict_mix(tem_group_permissions_dict)
    ## 在读取之后将权限数据写入redis
    await group_redis_data.save(group_permissions)
    return group_permissions


async def get_user_permissions(user:User,app):
    """
    获取用户权限
        1.用户的权限包括其所属用户组权限
        2.权限都按最大权限来算
    """
    ## 先检查redis中有没有权限数据,如果有则直接读取,没有则对sql进行操作来读取
    ## 生成用户组在redis中的 hash key,最后加上user(用于区分user权限)
    user_redis_name = user.username + '_user'
    user_redis_data = PermissionsRedis(app=app,permission_source_name=user_redis_name)
    user_redis_permissions = await user_redis_data.load()
    if not user_redis_permissions is None:
        ## 如果redis有权限数据则直接返回结果
        return user_redis_permissions

    ## 如果redis没有权限数据则去sql中读取,并在读取之后将权限数据写入redis
    ## 用户自身的权限
    tem_single_user_permissions_dict = PermissionDict()
    single_user_permissions = await UserPermissionRel.filter(user=user).all()
    for single_user_permission in single_user_permissions:
        single_user_permission_obj = await single_user_permission.permission.first()
        single_user_permission_codename = single_user_permission_obj.code_name
        tem_single_user_permissions_dict[single_user_permission_codename] = single_user_permission.permission_level.value
    
    ## 找出用户的所有用户组,并得到其所拥有的权限
    tem_user_groups_permissions_list = []
    user_groups = await UserGroupRel.filter(user=user).all()
    for user_group in user_groups:
        user_group_obj = await user_group.group.first()
        user_group_permissions = await get_group_permissions(user_group_obj,app)
        tem_user_groups_permissions_list.append(user_group_permissions)
    
    ## 将所有权限融合,取最高权限返回
    user_permissions = permission_dict_mix(tem_single_user_permissions_dict,*tem_user_groups_permissions_list)
    ## 在读取之后将权限数据写入redis
    await user_redis_data.save(user_permissions)
    return user_permissions


class VerifyUserPermissions:
    """
    验证用户的权限
        1.初始化时,将所需的权限及其等级以Set的形式传入
    """
    def __init__(self,current_user:User,need_permissions:Set[Tuple[str,int]]):
        self.current_user = current_user
        self.need_permissions = need_permissions
    
    def __call__(self):
        """验证当前登录用户权限是否满足条件"""
        pass


### 增
@atomic()
async def add_group_permissions(group_create_data:GroupCreate,group:Group):
    """添加用户组的权限"""
    permission_list = [f"Q(id={permission_id})" for permission_id,_ in group_create_data.permissions]
    if permission_list:
        permission_list_str = ' | '.join(permission_list)
        permissions = await Permission.filter(eval(permission_list_str)).all()
        for permission in permissions:
            for permission_id,permission_level in group_create_data.permissions:
                if permission.id == permission_id:
                    await GroupPermissionRel.create(group=group,permission=permission,permission_level=permission_level)

@atomic()
async def add_user_permissions(user_create_data: UserCreate,user:User):
    """添加用户的权限"""
    permission_list = [f"Q(id={permission_id})" for permission_id,_ in user_create_data.permissions]
    if permission_list:
        permission_list_str = ' | '.join(permission_list)
        permissions = await Permission.filter(eval(permission_list_str)).all()
        for permission in permissions:
            for permission_id,permission_level in user_create_data.permissions:
                if permission.id == permission_id:
                    await UserPermissionRel.create(user=user,permission=permission,permission_level=permission_level)


## 用户组
## 异常类
class GroupNotFindException(Exception):
    """未找到用户组的异常类"""
    pass

class GroupExistException(Exception):
    """用户组已存在的异常类"""
    pass


## CURD
### 查
async def get_group(group_id: Optional[int]=None,group_name: Optional[str]=None) -> Group:
    """获取单个用户组"""
    if group_id is None and group_name is None:
        raise GroupNotFindException('未提供查询参数')
    db_query = await Group.get_or_none(Q(id=group_id) | Q(name=group_name))
    return db_query

### 增
@atomic()
async def create_group(group_create_data: GroupCreate) -> Group:
    """创建用户组"""
    if await get_group(group_name=group_create_data.name):
        raise GroupExistException("该用户组已存在")
    group = await Group.create(name=group_create_data.name,description=group_create_data.description)
    ## 添加用户组的权限
    await add_group_permissions(group_create_data,group)
    return group


## 用户
## 异常类
class UserNotFindException(Exception):
    """未找到用户的异常类"""
    pass

class UserExistException(Exception):
    """用户已存在的异常类"""
    pass

## CURD
### 查
async def get_user(user_id: Optional[int]=None,username: Optional[str]=None) -> User:
    """获取单个用户信息"""
    if user_id is None and username is None:
        raise UserNotFindException('未提供查询参数')
    db_query = await User.get_or_none(Q(id=user_id) | Q(username=username))
    return db_query


### 增
@atomic()
async def add_user_groups(user_create_data: UserCreate,user:User):
    """添加用户的用户组"""
    groups_list = [f"Q(id={group_id})" for group_id in user_create_data.groups]
    if groups_list:
        groups_list_str = ' | '.join(groups_list)
        groups = await Group.filter(eval(groups_list_str)).all()
        for group in groups:
            await UserGroupRel.create(user=user,group=group)

@atomic()
async def create_user(user_create_data: UserCreate) -> User:
    """创建单个用户"""
    if await get_user(username=user_create_data.username):
        raise UserExistException("该用户已存在")
    user = User(username=user_create_data.username,description=user_create_data.description)
    user.password = user_create_data.password
    await user.save()
    ## 添加用户的用户组
    await add_user_groups(user_create_data,user)
    ## 添加用户的权限
    await add_user_permissions(user_create_data,user)
    return user

    



