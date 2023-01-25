# 数据库模型
from tortoise import fields
from app.models import AbstractPKModel, MixinTimeFiled, MixinViewCountFiled


class Site(AbstractPKModel, MixinTimeFiled, MixinViewCountFiled):
    """
    子站模型
        1.与权限系统中的权限模型为一对多关系
        2.字段null参数表示字段记录是否可以为空(默认为Flase,不能为空)
    """
    name = fields.CharField(max_length=80, unique=True, null=False, description='站点名称')
    prefix_path = fields.CharField(max_length=80, unique=True, null=False, description='站点路径路由前缀')
    reception_logo = fields.CharField(max_length=200, null=True, description='前台logo')
    backstage_logo = fields.CharField(max_length=200, null=True, description='后台logo')
    recycled_delete_days = fields.IntField(default=30, description='回收站定期清理时间(单位:天)')
    creator: fields.ForeignKeyRelation['User'] = fields.ForeignKeyField('models.User', on_delete=fields.RESTRICT,
                                                                        null=False, related_name='sites',
                                                                        description='创建者')
    topics: fields.ReverseRelation['Topic']
    contents: fields.ReverseRelation['Content']
    permissions: fields.ReverseRelation['Permission']

    class Meta:
        table = 'subsite_site'
        table_description = '子站数据模型'
        ordering = ('id',)

    def __str__(self) -> str:
        return self.name[:15]


from topic.models import Topic
from content.models import Content
from auth.models import Permission, User
