## 数据库模型

from tortoise import fields
from app.models import AbstractPKModel,MixinTimeFiled


class Topic(AbstractPKModel,MixinTimeFiled):
    """
    子站栏目模型
        1.与权限系统中的权限模型为一对一关系
        2.与自身存在一对多关系,用以无限嵌套子栏目(邻接关系列表)
        3.与子站是多对一关系
        4.与content_model(内容模型)是多对一关系
        5.has_content字段表示是否存在内容(如果为False,表示它是个"单页";如果has_content则显示"栏目页",否则直接显示"单页展示内容")
    """
    title = fields.CharField(max_length=50,description='子站栏目名称')
    has_content = fields.BooleanField(default=True,description='是否有内容')
    creator: fields.ForeignKeyRelation['User']  = fields.ForeignKeyField('moedls.User',on_delete=fields.PROTECT,null=False,related_name='topics',description='创建者')
    parent_topic: fields.ForeignKeyRelation['Topic']  = fields.ForeignKeyField('models.Topic',on_delete=fields.PROTECT,null=True,related_name='subtopics',description='父栏目')
    subsite: fields.ForeignKeyRelation['Site'] = fields.ForeignKeyField('models.Site',related_name='topics',null=False,on_delete=fields.RESTRICT,description='所属子站')
    permission: fields.ReverseRelation['Permission']

    class Meta:
        table = 'topic_topic'
        table_description = '子站栏目数据模型'
        ordering = ('id',)
    
    def __str__(self) -> str:
        return self.title[:15]
