"""
子站栏目内容的数据库模型
    ** 内容模型数据库模型(content_model)
        1. 栏目的内容字段有很多,所以需要使用模型构造表单来筛选出需要的内容字段
        2. 模型用于匹配栏目使用的内容字段,用于动态创建表单

    ** 内容数据库模型(content)
        1. 栏目内容的数据库模型中设置尽可能多的字段,供栏目content_model定制

    ** 内容类型数据库模型(content_type)
        1.指明内容的类型(图文、焦点等),供前端进行特殊内容的显示
"""

from tortoise import fields
from enum import IntEnum
from app.models import AbstractPKModel,MixinTimeFiled
from topic.models import CustomTemplate

class ContentStatus(IntEnum):
    """子站栏目内容的状态枚举类型"""
    draft = 0           ## 草稿
    check_pending = 1   ## 待审核
    check_back = 2      ## 退回修改
    check_approve = 3   ## 审核通过
    recycle_bin = 4     ## 回收站
    


class Content(AbstractPKModel,MixinTimeFiled):
    """
    内容数据库模型
        **内容审核状态及信息
            1. is_deleted 表示是否删除(软删除),标记删除的content会放进回收站并定期删除
            2. 如果是置顶信息,则放在

        **内容访问数量

        **内容文本
            1. 内容文本大多含有大量内容,虽然也可以使用ORM的only、defer等方法按需加载
            2. 但为了保证不影响速度,还是将其单独分出来

        **内容拓展信息
            1. 内容的字段较多,为了加快前端的渲染,我们通过分表将不需要在后台第一个页面显示的数据单独分出去
            2. is_top 表示是否在该栏目置顶
    """
    title = fields.CharField(max_length=200,null=False,description='标题')
    status = fields.IntEnumField(ContentStatus,null=False,description='状态')
    check_back_reason = fields.CharField(max_length=500,null=True,description='退回修改原因')
    check_back_datetime = fields.DatetimeField(null=True,description='退回修改时间')
    is_top = fields.BooleanField(default=False,description='是否置顶')
    is_top_datetime = fields.DatetimeField(null=True,description='置顶时间')
    check_approve_datetime = fields.DatetimeField(null=True,description='审核通过时间')
    recycle_bin_datetime = fields.DatetimeField(null=True,description='加入回收站时间')
    authors = fields.CharField(max_length=100,default='',description='作者')
    text = fields.TextField(default='',description='内容文本')
    custom_template = fields.IntEnumField(CustomTemplate,default=1,description='模板定制类型')
    views_total = fields.IntField(default=0,description='总访问量')
    views_month = fields.IntField(default=0,description='月访问量')
    views_week = fields.IntField(default=0,description='周访问量')
    views_today = fields.IntField(default=0,description='当日访问量')
    topic: fields.ForeignKeyRelation['Topic']  = fields.ForeignKeyField('moedls.Topic',on_delete=fields.RESTRICT,null=False,related_name='contents',description='所属子站栏目')
    creator: fields.ForeignKeyRelation['User']  = fields.ForeignKeyField('moedls.User',on_delete=fields.RESTRICT,null=False,related_name='contents',description='创建者')
    cover_images: fields.ReverseRelation['ContentCoverImage']   ## 与内容封面图片一对多关系
    attachments: fields.ReverseRelation['ContentAttachments']    ## 与内容附件一对多关系
    
    
    class Meta:
        table = 'content_content'
        table_description = '子站栏目内容数据模型'
        ordering = ('-create_datetime','-modify_datetime')
    
    def __str__(self) -> str:
        return self.title[:15]
    

class ContentCoverImage(AbstractPKModel,MixinTimeFiled):
    pass


class ContentAttachments(AbstractPKModel,MixinTimeFiled):
    pass