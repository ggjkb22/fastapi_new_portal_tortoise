# 数据库curd逻辑
from typing import Optional
from tortoise.expressions import Q, F
from tortoise.transactions import atomic
from auth.models import User
from attachment.models import AttachmentFile, AttachmentImage
from attachment.schemas import AttachmentFileCreate, AttachmentImageCreate


# curd 逻辑功能封装
# 图片
# 异常类
class AttachmentImageNotFindException(Exception):
    """未找到图片的异常类"""
    pass


class AttachmentImageExistException(Exception):
    """图片已存在的异常类"""
    pass


# CURD
async def get_attachment_image(attachment_image_id: Optional[int] = None):
    """获取单个图片信息"""
    if attachment_image_id is None:
        raise AttachmentImageNotFindException('未提供查询参数')
    db_query = await AttachmentImage.get_or_none(id=attachment_image_id)
    return db_query


@atomic()
async def create_attachment_image(uploader: User, attachment_image_create: AttachmentImageCreate):
    """创建图片"""
    attachment_image = await AttachmentImage.create(name=attachment_image_create.name,
                                                    path=attachment_image_create.path, uploader=uploader)
    return attachment_image


# 文件
# 异常类
class AttachmentFileNotFindException(Exception):
    """未找到文件的异常类"""
    pass


class AttachmentFileExistException(Exception):
    """文件已存在的异常类"""
    pass


# CURD
async def get_attachment_file(attachment_file_id: Optional[int] = None):
    """获取单个图片信息"""
    if attachment_file_id is None:
        raise AttachmentFileNotFindException('未提供查询参数')
    db_query = await AttachmentFile.get_or_none(id=attachment_file_id)
    return db_query


@atomic()
async def create_attachment_file(uploader: User, attachment_file_create: AttachmentFileCreate):
    """创建图片"""
    attachment_file = await AttachmentFile.create(name=attachment_file_create.name, path=attachment_file_create.path,
                                                  uploader=uploader)
    return attachment_file
