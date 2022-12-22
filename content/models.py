"""
子站栏目内容的数据库模型
    ** 内容模型数据库模型(content_model)
        1. 栏目的内容字段有很多,所以需要使用内容模型来筛选出需要的内容字段
        2. 内容模型字段用于匹配栏目使用的内容字段,用于动态创建内容模型

    ** 内容数据库模型(content)
        1. 栏目内容的数据库模型中设置尽可能多的字段,供栏目content_model定制

    ** 内容类型数据库模型(content_type)
        1.指明内容的类型(图文、焦点等),供前端进行特殊内容的显示
"""

from datetime import datetime
from enum import IntEnum,Enum
from aenum import extend_enum
from tortoise import fields
from tortoise.signals import post_delete
from app.models import AbstractPKModel,MixinTimeFiled,MixinViewCountFiled
from app.settings import get_settings
from topic.models import CustomTemplate


class ContentStatus(IntEnum):
    """子站栏目内容的状态枚举类型"""
    draft = 0           ## 草稿
    check_pending = 1   ## 待审核
    check_back = 2      ## 退回修改
    check_approve = 3   ## 审核通过
    recycle_bin = 4     ## 回收站

def generate_content_modelfield_allow():
    """动态生成内容模型字段允许的字段名的枚举类型"""
    class ContentModelFieldAllow(Enum):
        """
        内容模型字段允许的字段名的枚举类型
            1.使用aenum.extend_enum动态生成枚举字段
        """
        pass
    
    settings = get_settings()
    content_model_fields = Content._meta.fields
    minxin_time_fields = {attr for attr in dir(MixinTimeFiled) if not callable(getattr(MixinTimeFiled,attr)) and not attr.startswith("_")}
    minxin_viewcount_fields = {attr for attr in dir(MixinViewCountFiled) if not callable(getattr(MixinViewCountFiled,attr)) and not attr.startswith("_")}
    allow_content_model_fields = content_model_fields - minxin_time_fields - minxin_viewcount_fields - settings.EXCLUDE_CONTENT_FIELD
    
    for field_name in allow_content_model_fields:
        name_and_value = str(field_name)
        extend_enum(ContentModelFieldAllow,name_and_value,name_and_value)
    return ContentModelFieldAllow


    
class Content(AbstractPKModel,MixinTimeFiled,MixinViewCountFiled):
    """
    内容数据库模型
        **内容审核状态及信息
            1. is_deleted 表示是否删除(软删除),标记删除的content会放进回收站并定期删除
            2. 如果是置顶信息,则放在

        **内容访问数量

        **内容文本
            1. 内容文本大多含有大量内容,虽然也可以使用ORM的only等方法按需加载
            2. 但为了保证不影响速度,还是将其单独分出来

        **内容拓展信息
            1. 内容的字段较多,为了加快前端的渲染,我们通过分表将不需要在后台第一个页面显示的数据单独分出去
            2. is_top 表示是否在该栏目置顶
            
        **内容类型模型:
            1.与内容模型是一对多关系
    """
    title = fields.CharField(max_length=200,null=False,description='标题')
    status = fields.IntEnumField(ContentStatus,null=False,description='状态')
    check_back_reason = fields.CharField(max_length=500,null=True,description='退回修改原因')
    check_back_datetime = fields.DatetimeField(null=True,description='退回修改时间')
    is_top = fields.BooleanField(default=False,description='是否置顶')
    is_top_datetime = fields.DatetimeField(null=True,description='置顶时间')
    check_approve_datetime = fields.DatetimeField(null=True,description='审核通过时间')
    recycle_bin_datetime = fields.DatetimeField(null=True,description='加入回收站时间')
    sort_datetime = fields.DatetimeField(null=True,description='内容排序时间')
    authors = fields.CharField(max_length=100,default='',description='作者')
    custom_template = fields.IntEnumField(CustomTemplate,default=1,description='模板定制类型')
    topic: fields.ForeignKeyRelation['Topic'] = fields.ForeignKeyField('models.Topic',on_delete=fields.RESTRICT,null=False,related_name='contents',description='所属子站栏目')
    creator: fields.ForeignKeyRelation['User'] = fields.ForeignKeyField('models.User',on_delete=fields.RESTRICT,null=False,related_name='contents',description='创建者')
    content_type: fields.ForeignKeyRelation['ContentType'] = fields.ForeignKeyField('models.ContentType',on_delete=fields.RESTRICT,null=False,related_name='contents',description='内容类型')
    content_text: fields.ReverseRelation['ContentText']             ## ContentText 一对一关系
    cover_images: fields.ReverseRelation['ContentCoverImage']       ## 与内容封面图片一对多关系
    attachments: fields.ReverseRelation['ContentAttachments']       ## 与内容附件一对多关系
    
    class Meta:
        table = 'content_content'
        table_description = '子站栏目内容数据模型'
        ordering = ('is_top','-is_top_datetime','-sort_datetime','-create_datetime','-modify_datetime')
    

class ContentText(AbstractPKModel):
    """
    内容的内容文本的数据库模型
        1.因为该数据可能很长很大,因此我们为了Topic模型的加载速度,将其单独分出来(好像也是可以不分,然后用only做)
    """
    text = fields.TextField(default='',description='内容文本')
    content: fields.OneToOneRelation['Content'] = fields.OneToOneField('models.Content',related_name='content_text')

    class Meta:
        table = 'content_content_text'
        table_description = '内容的内容文本的数据库模型'
        ordering = ('id',)
        

class ContentType(AbstractPKModel,MixinTimeFiled):
    """
    内容类型
        1.用于动态生成内容的类型
        2.内容类型可用于前端进行特定区域展示
    """
    name = fields.CharField(max_length=100,null=False,description='内容类型名称')
    creator: fields.ForeignKeyRelation['User'] = fields.ForeignKeyField('models.User',on_delete=fields.RESTRICT,null=False,related_name='content_types',description='创建者')
    contents: fields.ReverseRelation['Content']       ## 与Content一对多关系

    class Meta:
        table = 'content_content_type'
        table_description = '内容的内容类型的数据库模型'
        ordering = ('id',)


class ConetntModel(AbstractPKModel,MixinTimeFiled):
    """
    栏目内容模型
        1.栏目内容的模型字段有很多,所以需要使用内容模型来筛选出需要的内容字段
        2.与ConetntModelField是一对多关系
    """
    name = fields.CharField(max_length=100,null=False,description='内容模型名称')
    creator: fields.ForeignKeyRelation['User'] = fields.ForeignKeyField('models.User',on_delete=fields.RESTRICT,null=False,related_name='content_models',description='创建者')
    content_model_fields: fields.ReverseRelation['ConetntModelField']       ## 与ConetntModelField一对多关系
    
    class Meta:
        table = 'content_content_model'
        table_description = '子站栏目内容模型数据库模型'
        ordering = ('id',)


class ConetntModelField(AbstractPKModel):
    """
    栏目内容模型字段
        1.与ConetntModel是多对一关系
    """
    field = fields.CharEnumField(generate_content_modelfield_allow(),null=False,description='内容模型字段')
    label = fields.CharField(max_length=50,null=False,description='内容模型字段名称')
    model: fields.ForeignKeyRelation['ConetntModel'] = fields.ForeignKeyField('models.ConetntModel',on_delete=fields.CASCADE,null=False,related_name='content_model_fields',description='所属内容模型')
    
    class Meta:
        table = 'content_content_model_field'
        table_description = '子站栏目内容模型字段数据库模型'
        ordering = ('id',)
    
    
class ContentCoverImage(AbstractPKModel,MixinTimeFiled):
    """
    内容封面数据库模型
        1.只存放与内容相关的图片(封面图)
        2.其他图片应该存入别的数据模型
    """
    name = fields.CharField(max_length=100,null=True,description='图片名称')
    path = fields.CharField(max_length=300,null=False,description='图片位置')
    content: fields.ForeignKeyRelation['Content'] = fields.ForeignKeyField('models.Content',on_delete=fields.CASCADE,null=False,related_name='cover_images',description='所属内容')
    uploader: fields.ForeignKeyRelation['User'] = fields.ForeignKeyField('models.User',on_delete=fields.RESTRICT,null=False,related_name='cover_images',description='上传者')
    
    class Meta:
        table = 'content_cover_image'
        table_description = '子站栏目内容封面图片数据模型'
        ordering = ('id',)


class ContentAttachments(AbstractPKModel,MixinTimeFiled,MixinViewCountFiled):
    """
    子站栏目内容附件数据模型
        1.也存放一些与子站栏目内容无关联的附件
    """
    name = fields.CharField(max_length=100,null=True,description='附件名称')
    path = fields.CharField(max_length=300,null=False,description='附件位置')
    content: fields.ForeignKeyRelation['Content'] = fields.ForeignKeyField('models.Content',on_delete=fields.CASCADE,null=True,related_name='attachments',description='所属内容')
    uploader: fields.ForeignKeyRelation['User'] = fields.ForeignKeyField('models.User',on_delete=fields.RESTRICT,null=False,related_name='attachments',description='上传者')
    
    class Meta:
        table = 'content_attachments'
        table_description = '子站栏目内容附件数据模型,也存放一些与子站栏目内容无关联的附件'
        ordering = ('id',)
    

## 数据模型的信号
@post_delete(ContentCoverImage)
async def signal_post_delete(
        sender, instance: ContentCoverImage, using_db
) -> None:
    """
    ContentCoverImage实例删除信号
        1.该实例被从数据库中删除后,调用该方法删除对应的文件
    """
    print("ContentCoverImage model delete.", sender, instance, using_db)
    
    
@post_delete(ContentAttachments)
async def signal_post_delete(
        sender, instance: ContentAttachments, using_db
) -> None:
    """
    ContentAttachments实例删除信号
        1.该实例被从数据库中删除后,调用该方法删除对应的文件
    """
    print("ContentAttachmentsmodel delete.", sender, instance, using_db)
    
    

from auth.models import User
from topic.models import Topic
