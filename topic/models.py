# 数据库模型

from tortoise import fields
from enum import IntEnum
from app.models import AbstractPKModel, MixinTimeFiled, MixinViewCountFiled


# 模板定制枚举类型
class CustomTemplate(IntEnum):
    """这些顺序只单单是给前端做判断用的,具体模板如何由前端自己决定"""
    default = 1  # 默认模板
    custom_one = 2  # 定制模板1
    custom_two = 3  # 定制模板2
    custom_three = 4  # 定制模板3


class Topic(AbstractPKModel, MixinTimeFiled, MixinViewCountFiled):
    """
    子站栏目数据模型
        1.与权限系统中的权限模型为一对一关系
        2.与自身存在一对多关系,用以无限嵌套子栏目(邻接关系列表)
        3.与子站是多对一关系
        4.与用户是多对一关系
        5.has_content字段表示是否存在内容(如果为False,表示它是个"单页";如果has_content则显示"栏目页",否则直接显示"单页展示内容")
        6.parent_topic为空则表示
    """
    title = fields.CharField(max_length=50, null=False, index=True, description='子站栏目名称')
    prefix_path = fields.CharField(max_length=100, null=False, unique=True, index=True, description='子站栏目路由前缀')
    has_text = fields.BooleanField(default=False, description='是否有内容')
    custom_template = fields.IntEnumField(CustomTemplate, default=1, description='模板定制类型')
    creator: fields.ForeignKeyRelation['User'] = fields.ForeignKeyField('models.User', on_delete=fields.RESTRICT,
                                                                        null=False, related_name='topics',
                                                                        description='创建者')
    parent_topic: fields.ForeignKeyRelation['Topic'] = fields.ForeignKeyField('models.Topic', on_delete=fields.RESTRICT,
                                                                              null=True, related_name='subtopics',
                                                                              description='父栏目')
    subsite: fields.ForeignKeyRelation['Site'] = fields.ForeignKeyField('models.Site', related_name='topics',
                                                                        null=False, on_delete=fields.RESTRICT,
                                                                        description='所属子站')
    # content_model: fields.ForeignKeyRelation['ConetntModel'] = fields.ForeignKeyField('models.ConetntModel',
    # related_name='topics',null=False,on_delete=fields.RESTRICT,description='内容模型')
    subtopics: fields.ReverseRelation['Topic']
    contents: fields.ReverseRelation['Content']
    permission: fields.ReverseRelation['Permission']
    topic_text: fields.ReverseRelation['TopicText']  # 与 TopicText 一对一关系

    class Meta:
        table = 'topic_topic'
        table_description = '子站栏目数据模型'
        ordering = ('id',)


class TopicText(AbstractPKModel):
    """
    子站栏目内容数据模型
        1.Topic 的 has_content字段为True时,则一对一新增一个该记录
        2.因为该数据可能很长很大,因此我们为了Topic模型的加载速度,将其单独分出来
    """
    text = fields.TextField(null=True, description='内容文本')
    topic: fields.OneToOneRelation['Topic'] = fields.OneToOneField('models.Topic', null=False, on_delete=fields.CASCADE,
                                                                   related_name='topic_text')

    class Meta:
        table = 'topic_topic_text'
        table_description = '子站栏目内容数据模型'
        ordering = ('id',)


from auth.models import User, Permission
from subsite.models import Site
from content.models import Content
