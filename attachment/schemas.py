## 数据验证模型

from datetime import datetime
from typing import Optional,List,Set,Tuple
from pydantic import BaseModel,Field,validator,constr,conint
from app.settings import get_settings


settings = get_settings()

## 图片
class AttachmentImageBase(BaseModel):
    name: Optional[constr(max_length=100,min_length=1)] = None
    file_format: str
    filesize: conint(le=settings.IMAGE_UPLOAD_MAXSIZE)
    path: constr(max_length=300,min_length=1)
    
    class Config:
        orm_mode = True
        
    @validator('file_format')
    def check_file_format(cls,value:str):
        """验证文件格式是否符合要求"""
        

        
    @validator('path')
    def check_path(cls,value:str):
        """验证文件路径是否符合要求"""
        if not value.startswith('/'):
            raise ValueError('路径格式错误')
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
    name: Optional[constr(max_length=100,min_length=1)] = None
    file_format: str
    filesize: conint(le=settings.FILE_UPLOAD_MAXSIZE)
    path: constr(max_length=300,min_length=1)
    
    class Config:
        orm_mode = True
        
    @validator('path')
    def check_path(cls,value:str):
        if not value.startswith('/'):
            raise ValueError('路径格式错误')
        return value


class AttachmentFileCreate(AttachmentFileBase):
    """站点栏目数据模型响应类"""
    pass


class AttachmentFileResponse(AttachmentFileBase):
    """站点栏目数据模型响应类"""
    id: int
    create_datetime: datetime
    modify_datetime: datetime