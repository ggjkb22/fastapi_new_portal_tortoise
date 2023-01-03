## 数据验证模型

from datetime import datetime
from typing import Optional,Tuple
from pydantic import BaseModel,validator
from app.settings import get_settings



class UploadError(Exception):
    """自定义上传文件错误"""
    def __init__(self,message):
        self.message_ = message
        

settings = get_settings()

## 图片
class AttachmentImageBase(BaseModel):
    name: Optional[str] = None
    file_format: str
    filesize: int
    path: str
    
    class Config:
        orm_mode = True
    
    @validator('name')
    def check_name(cls,value:str):
        """验证文件名称"""
        if value is None:
            return value
        else:
            name_len = len(value)
            if not name_len > 1 or not name_len < 100:
                raise UploadError(message='名称长度应在1到100之间')
            return value
    
    @validator('file_format')
    def check_file_format(cls,value:str):
        """验证文件格式是否符合要求"""
        if value not in settings.IMAGE_UPLOAD_ALLOW_FORMAT:
            formats = ','.join(settings.IMAGE_UPLOAD_ALLOW_FORMAT)
            raise UploadError(message=f'图片格式错误,需为以下格式中的一种{formats}')
        return value
    
    @validator('filesize')
    def check_filesize(cls,value:int):
        """验证文件大小是否符合要求"""
        if value > settings.IMAGE_UPLOAD_MAXSIZE:
            file_maxsize_mb = settings.IMAGE_UPLOAD_MAXSIZE/1024/1024
            raise UploadError(message=f'图片过大,应小于{file_maxsize_mb}MB')
        return value
        
    @validator('path')
    def check_path(cls,value:str):
        """验证文件路径是否符合要求"""
        if not value.startswith('/'):
            raise UploadError(message='路径格式错误')
        path_len = len(value)
        if not path_len > 1 or not path_len < 300:
            raise UploadError(message='路径长度应在1到300之间')
        return value
    
    
class AttachmentImageCreate(AttachmentImageBase):
    """站点栏目数据模型响应类"""
    pass


class AttachmentImageResponse(AttachmentImageBase):
    """站点栏目数据模型响应类"""
    id: int
    create_datetime: datetime
    modify_datetime: datetime
        

## 文件
class AttachmentFileBase(BaseModel):
    name: Optional[str] = None
    file_format: str
    filesize: int
    path: str
    
    class Config:
        orm_mode = True

    @validator('name')
    def check_name(cls,value:str):
        """验证文件名称"""
        if value is None:
            return value
        else:
            name_len = len(value)
            if not name_len > 1 or not name_len < 100:
                raise UploadError(message='名称长度应在1到100之间')
            return value


    @validator('file_format')
    def check_file_format(cls,value:str):
        """验证文件格式是否符合要求"""
        if value not in settings.FILE_UPLOAD_ALLOW_FORMAT:
            formats = ','.join(settings.FILE_UPLOAD_ALLOW_FORMAT)
            raise UploadError(message=f'文件格式错误,需为以下格式中的一种{formats}')
        return value
    
    @validator('filesize')
    def check_filesize(cls,value:int):
        """验证文件大小是否符合要求"""
        if value > settings.FILE_UPLOAD_MAXSIZE:
            file_maxsize_mb = settings.FILE_UPLOAD_MAXSIZE/1024/1024
            raise UploadError(message=f'文件过大,应小于{file_maxsize_mb}MB')
        return value
        
    @validator('path')
    def check_path(cls,value:str):
        """验证文件路径是否符合要求"""
        if not value.startswith('/'):
            raise UploadError(message='路径格式错误')
        path_len = len(value)
        if not path_len > 1 or not path_len < 300:
            raise UploadError(message='路径长度应在1到300之间')
        return value


class AttachmentFileCreate(AttachmentFileBase):
    """站点栏目数据模型响应类"""
    pass


class AttachmentFileResponse(AttachmentFileBase):
    """站点栏目数据模型响应类"""
    id: int
    create_datetime: datetime
    modify_datetime: datetime