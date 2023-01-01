"""
附件数据库模型
    1.包含图片与文件附件
"""

from tortoise import fields
from tortoise.signals import post_delete
from app.models import AbstractPKModel,MixinTimeFiled,MixinViewCountFiled

    
class AttachmentImage(AbstractPKModel,MixinTimeFiled):
    """上传图片数据库模型"""
    name = fields.CharField(max_length=100,null=True,description='图片名称')
    path = fields.CharField(max_length=300,null=False,description='图片位置')
    uploader: fields.ForeignKeyRelation['User'] = fields.ForeignKeyField('models.User',on_delete=fields.RESTRICT,null=False,related_name='attachment_images',description='上传者')
    
    class Meta:
        table = 'attachment_image'
        table_description = '上传图片数据库模型'
        ordering = ('id',)


class AttachmentFile(AbstractPKModel,MixinTimeFiled,MixinViewCountFiled):
    """上传文件数据库模型"""
    name = fields.CharField(max_length=100,null=True,description='附件名称')
    path = fields.CharField(max_length=300,null=False,description='附件位置')
    uploader: fields.ForeignKeyRelation['User'] = fields.ForeignKeyField('models.User',on_delete=fields.RESTRICT,null=False,related_name='attachment_files',description='上传者')
    
    class Meta:
        table = 'attachment_file'
        table_description = '上传文件数据库模型'
        ordering = ('id',)
    

## 数据模型的信号
@post_delete(AttachmentImage)
async def signal_post_delete(
        sender, instance: AttachmentImage, using_db
) -> None:
    """
    AttachmentImage实例删除信号
        1.该实例被从数据库中删除后,调用该方法删除对应的文件
    """
    print("AttachmentImage 模型实例被删除了.", sender, instance, using_db)
    
    
@post_delete(AttachmentFile)
async def signal_post_delete(
        sender, instance: AttachmentFile, using_db
) -> None:
    """
    AttachmentFile实例删除信号
        1.该实例被从数据库中删除后,调用该方法删除对应的文件
    """
    print("AttachmentFile 模型实例被删除了.", sender, instance, using_db)
    

from auth.models import User
