# 数据验证模型

import re
from datetime import datetime
from typing import Optional, Tuple
from pydantic import BaseModel, validator
from app.settings import get_settings


class UploadError(Exception):
    """自定义上传文件错误"""
    pass


settings = get_settings()


# 图片
class AttachmentImageBase(BaseModel):
    name: Optional[str] = None
    file_format: str
    filesize: int
    path: str

    class Config:
        orm_mode = True

    @validator('name')
    def check_name_length(cls, value: str):
        """验证文件名称长度"""
        if value is None:
            return value
        else:
            name_len = len(value)
            if not name_len > 1 or not name_len < 100:
                raise UploadError('名称长度应在1到100之间')
            return value

    @validator('name')
    def check_name_regexp(cls, value: str):
        """使用正则验证文件名称"""
        if value is None:
            return value
        tmp_re_result = re.match('^[\w-]+$', value)
        if tmp_re_result is None:
            raise UploadError('名称应由文字、数字、_ 或-组成')
        return value

    @validator('file_format')
    def check_file_format(cls, value: str):
        """验证文件格式是否符合要求"""
        if value not in settings.IMAGE_UPLOAD_ALLOW_FORMAT:
            formats = ','.join(settings.IMAGE_UPLOAD_ALLOW_FORMAT)
            raise UploadError(f'图片格式错误,需为以下格式中的一种{formats}')
        return value

    @validator('filesize')
    def check_filesize(cls, value: int):
        """验证文件大小是否符合要求"""
        if value > settings.IMAGE_UPLOAD_MAXSIZE:
            file_maxsize_mb = settings.IMAGE_UPLOAD_MAXSIZE / 1024 / 1024
            raise UploadError(f'图片过大,应小于{file_maxsize_mb}MB')
        return value

    @validator('path')
    def check_path(cls, value: str):
        """验证文件路径是否符合要求"""
        if not value.startswith('/'):
            raise UploadError('路径格式错误')
        path_len = len(value)
        if not path_len > 1 or not path_len < 300:
            raise UploadError('路径长度应在1到300之间')
        return value


class AttachmentImageCreate(AttachmentImageBase):
    """上传图片数据模型响应类"""
    pass


class AttachmentImageResponse(AttachmentImageBase):
    """上传图片数据模型响应类"""
    id: int
    create_datetime: datetime
    modify_datetime: datetime


# 文件
class AttachmentFileBase(BaseModel):
    name: Optional[str] = None
    file_format: str
    filesize: int
    path: str

    class Config:
        orm_mode = True

    @validator('name')
    def check_name_length(cls, value: str):
        """验证文件名称长度"""
        if value is None:
            return value
        else:
            name_len = len(value)
            if not name_len > 1 or not name_len < 100:
                raise UploadError('名称长度应在1到100之间')
            return value

    @validator('name')
    def check_name_regexp(cls, value: str):
        """使用正则验证文件名称"""
        if value is None:
            return value
        tmp_re_result = re.match('^[\w-]+$', value)
        if tmp_re_result is None:
            raise UploadError('名称应由文字、数字、_ 或-组成')
        return value

    @validator('file_format')
    def check_file_format(cls, value: str):
        """验证文件格式是否符合要求"""
        if value not in settings.FILE_UPLOAD_ALLOW_FORMAT:
            formats = ','.join(settings.FILE_UPLOAD_ALLOW_FORMAT)
            raise UploadError(f'文件格式错误,需为以下格式中的一种{formats}')
        return value

    @validator('filesize')
    def check_filesize(cls, value: int):
        """验证文件大小是否符合要求"""
        if value > settings.FILE_UPLOAD_MAXSIZE:
            file_maxsize_mb = settings.FILE_UPLOAD_MAXSIZE / 1024 / 1024
            raise UploadError(f'文件过大,应小于{file_maxsize_mb}MB')
        return value

    @validator('path')
    def check_path(cls, value: str):
        """验证文件路径是否符合要求"""
        if not value.startswith('/'):
            raise UploadError('路径格式错误')
        path_len = len(value)
        if not path_len > 1 or not path_len < 300:
            raise UploadError('路径长度应在1到300之间')
        return value


class AttachmentFileCreate(AttachmentFileBase):
    """上传文件数据模型响应类"""
    pass


class AttachmentFileResponse(AttachmentFileBase):
    """上传文件数据模型响应类"""
    id: int
    create_datetime: datetime
    modify_datetime: datetime
