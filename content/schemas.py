## 数据验证模型

from datetime import datetime
from typing import Optional,List,Set,Tuple
from pydantic import BaseModel,Field,validator,constr,conint
from .models import ContentStatus
from topic.models import CustomTemplate
from app.utils.xss_defense import xss_defense


##内容类型
class ContentTypeBase(BaseModel):
    """内容类型数据模型基类"""
    name: constr(max_length=100,min_length=1)

    class Config:
        orm_mode = True


class ContentTypeCreate(ContentTypeBase):
    """内容类型数据模型响应类"""
    pass


class ContentTypeResponse(ContentTypeBase):
    """内容类型数据模型响应类"""
    id: int
    create_datetime: datetime
    modify_datetime: datetime


## 内容
class ContentBase(BaseModel):
    title: constr(max_length=200,min_length=1)
    status: ContentStatus
    is_top: bool = False
    is_top_datetime: Optional[datetime] = None
    sort_datetime: datetime = datetime.utcnow()
    custom_template: CustomTemplate
    authors: Optional[Set[constr(max_length=15,min_length=1)]] = None
    attachment_images: Optional[Set[constr(max_length=100,min_length=1)]] = None
    attachment_files: Optional[Set[constr(max_length=100,min_length=1)]] = None
    topic: conint(ge=1)
    content_types: Optional[Set[conint(ge=1)]] = None
    content_text: str = ''

    class Config:
        orm_mode = True

    @validator('is_top_datetime')
    def check_logic(cls,v,values):
        """is_top参数与is_top_datetime参数逻辑错误检查"""
        if (values['is_top'] and v is not None) or (not values['is_top'] and v is None):
            return v
        else:
            raise ValueError('is_top参数与is_top_datetime参数逻辑错误')

    @validator('attachment_images','attachment_files')
    def check_attachment_path(cls,values:Optional[Set[constr(max_length=100,min_length=1)]] = None):
        """验证封面图与附件的路径格式"""
        if values is None:
            return values
        for value in values:
            if not value.startswith('/'):
                raise ValueError('存在路径参数格式错误')
        return values
    
    @validator('content_text')
    def check_xss(cls,value: str):
        """XSS防御"""
        if not xss_defense(value):
            raise ValueError('存在XSS风险')
        return value


class ContentCreate(ContentBase):
    """内容数据模型响应类"""
    pass


class ContentResponse(ContentBase):
    """内容数据模型响应类"""
    id: int
    create_datetime: datetime
    modify_datetime: datetime


# ## 内容模型
# class ContentModelBase(BaseModel):
#     """内容模型数据模型基类"""
#     name: constr(max_length=100,min_length=1)
#     fields: Set[Tuple[generate_content_modelfield_allow(),constr(max_length=50,min_length=1)]] = set()

#     class Config:
#         orm_mode = True


# class ContentModelCreate(ContentModelBase):
#     """内容类型数据模型响应类"""
#     pass


# class ContentModelResponse(ContentModelBase):
#     """内容类型数据模型响应类"""
#     id: int
#     create_datetime: datetime
#     modify_datetime: datetime