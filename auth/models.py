# 数据库模型
from enum import IntEnum
from tortoise import fields
from app.models import AbstractPKModel, MixinTimeFiled
from .utils.password import verify_password, generate_password_hash


# 权限等级枚举类型
class PermissionLevel(IntEnum):
    can_view = 1  # 可访问子站后台(至少要开了1才能添加子站的栏目权限,初步设计有了子站栏目的权限就自动添加这个子站的1权限)
    can_publish = 2  # 可以在子站发布文章(拥有子站所有栏目的发布文章的权限(初审))
    can_last_judge = 4  # 可以对子站的文章进行终审(可以发布和审核本子站的文章)
    super_admin = 8  # 子站超级管理员(不仅拥有等级4的所有权限,还拥有管理子站配置的权限)


class UserGroupRel(AbstractPKModel):
    """User与Group多对多关联表"""
    user: fields.ForeignKeyRelation['User'] = fields.ForeignKeyField('models.User', on_delete=fields.CASCADE)
    group: fields.ForeignKeyRelation['Group'] = fields.ForeignKeyField('models.Group', on_delete=fields.RESTRICT)
    join_datetime = fields.DatetimeField(auto_now_add=True, description="用户加入用户组的时间")

    class Meta:
        table = 'auth_user_group'
        table_description = '权限系统中的用户与用户组的多对多中间表'
        ordering = ('id',)
        unique_together = (('user', 'group'),)  # 联合唯一(用户ID与组ID)


class UserPermissionRel(AbstractPKModel):
    """User与Permission多对多关联表"""
    user: fields.ForeignKeyRelation['User'] = fields.ForeignKeyField('models.User', on_delete=fields.CASCADE)
    permission: fields.ForeignKeyRelation['Permission'] = fields.ForeignKeyField('models.Permission',
                                                                                 on_delete=fields.CASCADE)
    permission_level = fields.IntEnumField(PermissionLevel, null=False, description="权限等级")
    create_datetime = fields.DatetimeField(auto_now_add=True, description="用户添加权限的时间")

    class Meta:
        table = 'auth_user_permission'
        table_description = '权限系统中的用户与权限的多对多中间表'
        ordering = ('id',)
        unique_together = (('user', 'permission'),)  # 联合唯一(用户ID与权限ID)


class GroupPermissionRel(AbstractPKModel):
    """Group与Permission多对多关联表"""
    group: fields.ForeignKeyRelation['Group'] = fields.ForeignKeyField('models.Group', on_delete=fields.CASCADE)
    permission: fields.ForeignKeyRelation['Permission'] = fields.ForeignKeyField('models.Permission',
                                                                                 on_delete=fields.CASCADE)
    permission_level = fields.IntEnumField(PermissionLevel, null=False, description="权限等级")
    create_datetime = fields.DatetimeField(auto_now_add=True, description="用户组添加权限的时间")

    class Meta:
        table = 'auth_group_permission'
        table_description = '权限系统中的用户组与权限的多对多中间表'
        ordering = ('id',)
        unique_together = (('group', 'permission'),)  # 联合唯一(用户组ID与权限ID)


class User(AbstractPKModel, MixinTimeFiled):
    """
    权限验证系统用户模型
        1.与Group多对多关系
        2.与Permission多对多关系
        3.继承所属Group的Permission
        4.与Topic一对多关系
    """
    username = fields.CharField(max_length=50, null=False, unique=True, index=True, description='用户名')
    hashed_password = fields.CharField(max_length=256, null=True, description='密码哈希')
    description = fields.CharField(max_length=300, null=True, description='备注')
    is_disable = fields.BooleanField(default=False, null=False, description='是否禁用')
    groups: fields.ManyToManyRelation['Group'] = fields.ManyToManyField('models.Group', related_name='users',
                                                                        through='auth_user_group')
    permissions: fields.ManyToManyRelation['Permission'] = fields.ManyToManyField('models.Permission',
                                                                                  related_name='users',
                                                                                  through='auth_user_permission')
    sites: fields.ReverseRelation['Site']  # 与 Site 一对多
    topics: fields.ReverseRelation['Topic']  # 与 Topic 一对多
    contents: fields.ReverseRelation['Content']  # 与 Content 一对多
    attachment_images: fields.ReverseRelation['AttachmentImage']  # 与 AttachmentImage 一对多
    attachment_files: fields.ReverseRelation['AttachmentFile']  # 与 AttachmentFile 一对多
    # content_models: fields.ReverseRelation['ConetntModel']    # 与 ConetntModel 一对多
    content_types: fields.ReverseRelation['ContentType']  # 与 ContentType 一对多

    class Meta:
        table = 'auth_user'
        table_description = '权限系统中的用户数据模型'
        ordering = ('id',)
        indexs = ('username',)

    def check_password(self, password):
        """验证密码哈希"""
        return verify_password(password, self.hashed_password)

    @property
    def password(self):
        """不允许访问password(本来也只有哈希值)"""
        raise AttributeError("password不可读")

    @password.setter
    def password(self, password):
        """设置密码哈希"""
        self.hashed_password = generate_password_hash(password)


class Group(AbstractPKModel, MixinTimeFiled):
    """
    权限验证系统用户组模型
        1.与User多对多关系
        2.与Permission多对多关系
    """
    name = fields.CharField(max_length=50, unique=True, null=False, index=True, description='用户组名')
    description = fields.CharField(max_length=300, null=True, description='备注')
    permissions: fields.ManyToManyRelation['Permission'] = fields.ManyToManyField('models.Permission',
                                                                                  related_name='groups',
                                                                                  through='auth_group_permission')
    users: fields.ManyToManyRelation['User']  # 与 User 多对多

    class Meta:
        table = 'auth_group'
        table_description = '权限系统中的用户组数据模型'
        ordering = ('id',)
        indexs = ('name',)


class Permission(AbstractPKModel, MixinTimeFiled):
    """
    权限验证系统权限模型
        1.用于控制子网站和子网站各栏目的权限
        2.与Group多对多
        3.与User多对多
        4.User继承Group的Permission(后期要统一放进缓存)
    """
    code_name = fields.CharField(max_length=100, unique=True, null=False, description='权限代码')
    name = fields.CharField(max_length=100, unique=True, null=False, description='权限名称')
    description = fields.CharField(max_length=300, null=True, description='备注')
    site: fields.ForeignKeyRelation['Site'] = fields.ForeignKeyField("models.Site", related_name='permissions',
                                                                     null=True, on_delete=fields.CASCADE,
                                                                     description='所属子站')
    topic: fields.OneToOneRelation['Topic'] = fields.OneToOneField('models.Topic', related_name='permission', null=True,
                                                                   on_delete=fields.CASCADE, description='所属子站栏目')
    users: fields.ManyToManyRelation['User']  # 与 User 多对多
    groups: fields.ManyToManyRelation['Group']  # 与 Group 多对多

    class Meta:
        table = 'auth_permission'
        table_description = '权限系统中的权限数据模型'
        ordering = ('id',)
        indexs = ('code_name', 'name',)


# 不放在开头,用以避免"导入追尾"
from topic.models import Topic
from subsite.models import Site
# from content.models import Content,ContentCoverImage,ConetntModel,ContentAttachments,ContentType
from content.models import Content, ContentType
from attachment.models import AttachmentImage, AttachmentFile
