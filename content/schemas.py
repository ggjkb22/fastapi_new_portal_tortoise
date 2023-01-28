## 数据验证模型
import re
from datetime import datetime
from typing import Optional, Set, List
from pydantic import BaseModel, Field, validator, constr, conint, HttpUrl
from topic.models import CustomTemplate
from content.models import ContentStatus
from app.utils.xss_defense import xss_defense
from app.settings import get_settings

settings = get_settings()


# 内容类型
class ContentTypeBase(BaseModel):
    """内容类型数据模型基类"""
    name: constr(max_length=100, min_length=1)
    description: Optional[str] = Field(default=None, max_length=300)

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


class ContentTypeDelete(BaseModel):
    """删除内容模型的请求体"""
    content_type_id: conint(ge=1)


class ContentTypeModify(ContentTypeCreate):
    """修改内容模型的请求体"""
    content_type_id: conint(ge=1)


class AllContentTypeResponse(BaseModel):
    """所有内容类型的数据模型响应类"""
    total_count: int
    content_types: List[ContentTypeResponse]


# 内容
class ContentBase(BaseModel):
    title: constr(max_length=200, min_length=1)
    external_link: Optional[HttpUrl] = None
    # status: ContentStatus
    is_top: bool = False
    is_top_datetime: Optional[datetime] = None
    sort_datetime: Optional[datetime] = None
    custom_template: CustomTemplate
    authors: Optional[Set[constr(max_length=15, min_length=1)]] = None
    attachment_images: Optional[Set[constr(max_length=300, min_length=1)]] = None
    attachment_files: Optional[Set[constr(max_length=300, min_length=1)]] = None
    content_types: Optional[Set[conint(ge=1)]] = None
    content_text: str = ''

    class Config:
        orm_mode = True

    @validator('is_top_datetime')
    def check_logic(cls, v, values):
        """is_top参数与is_top_datetime参数逻辑错误检查"""
        bool_v = bool(v)
        is_top_value = values['is_top']
        if (is_top_value and bool_v) or (is_top_value is False and bool_v is False):
            return v
        else:
            raise ValueError('is_top参数与is_top_datetime参数逻辑错误')

    @validator('attachment_images')
    def check_attachment_images_path(cls, values):
        """验证封面图(集合)的路径格式"""
        if values is None:
            return values
        for value in values:
            if not re.match(f"^/{settings.MEDIA_BASE_FOLDER_NAME}/images/", value):
                raise ValueError('图片路径参数格式不符合要求')
        return values

    @validator('attachment_files')
    def check_attachment_files_path(cls, values):
        """验证附件(集合)的路径格式"""
        if values is None:
            return values
        for value in values:
            if not re.match(f"^/{settings.MEDIA_BASE_FOLDER_NAME}/files/", value):
                raise ValueError('文件路径参数格式不符合要求')
        return values

    @validator('content_text')
    def check_xss(cls, value: str):
        """XSS防御"""
        if not xss_defense(value):
            raise ValueError('存在XSS风险')
        return value


class ContentCreate(ContentBase):
    """内容数据模型响应类"""
    topic_id: conint(ge=1)

    class Config:
        orm_mode = True
        schema_extra = {
            "example": {
                "title": "测试",
                "external_link": "https://www.baidu.com",
                "is_top": False,
                "is_top_datetime": datetime.now(),
                "sort_datetime": datetime.now(),
                "custom_template": CustomTemplate.default.value,
                "authors": set(["aaa", "bbb", "测试作者1", "测试作者2"]),
                "attachment_images": set(["/media/images/aaa.jpg", "/media/images/bbb.jpg"]),
                "attachment_files": set(["/media/files/aaa.pdf", "/media/files/bbb.mp4"]),
                "topic_id": 1,
                "content_types": set([1, 2, 3, 4, 5]),
                "content_text": "内容测试亲卫队请问大家看轻微的轻微的轻微的jlksasdjasd_qwhdjkd1276&*^&*^(3jkhas"
            }
        }


class ContentResponse(ContentCreate):
    """内容数据模型响应类"""
    id: int
    content_types: Optional[List[ContentTypeResponse]] = None
    check_back_reason: Optional[str] = None
    check_back_datetime: Optional[datetime] = None
    recycle_bin_datetime: Optional[datetime] = None
    create_datetime: datetime
    modify_datetime: datetime


class ContentDelete(BaseModel):
    """删除内容的请求体"""
    content_id: conint(ge=1)


class ContentCheckApprove(BaseModel):
    """对内容进行终审的请求体"""
    content_id: conint(ge=1)


class ContentCheckBack(BaseModel):
    """对内容进行退回的请求体"""
    content_id: conint(ge=1)
    back_reason: Optional[constr(max_length=500, min_length=1)] = None


class ContentModify(ContentBase):
    """修改内容的请求体"""
    content_id: conint(ge=1)

    class Config:
        orm_mode = True
        schema_extra = {
            "example": {
                "content_id": 1,
                "title": "测试",
                "external_link": "https://www.baidu.com",
                "is_top": False,
                "is_top_datetime": datetime.now(),
                "sort_datetime": datetime.now(),
                "custom_template": CustomTemplate.default.value,
                "authors": set(["aaa", "bbb", "测试作者1", "测试作者2"]),
                "attachment_images": set(["/media/images/aaa.jpg", "/media/images/bbb.jpg"]),
                "attachment_files": set(["/media/files/aaa.pdf", "/media/files/bbb.mp4"]),
                "content_types": set([1, 2, 3, 4, 5]),
                "content_text": "内容测试亲卫队请问大家看轻微的轻微的轻微的jlksasdjasd_qwhdjkd1276&*^&*^(3jkhas"
            }
        }


class ContentNonTextResponse(BaseModel):
    """无内容text的内容的响应类"""
    id: int
    title: constr(max_length=200, min_length=1)
    external_link: Optional[HttpUrl] = None
    status: ContentStatus
    is_top: bool = False
    is_top_datetime: Optional[datetime] = None
    sort_datetime: Optional[datetime] = None
    custom_template: CustomTemplate
    authors: Optional[Set[constr(max_length=15, min_length=1)]] = None
    attachment_images: Optional[Set[constr(max_length=300, min_length=1)]] = None
    attachment_files: Optional[Set[constr(max_length=300, min_length=1)]] = None


class ContentNonTextBackGroundResponse(ContentNonTextResponse):
    """无内容text的内容的后台的响应类"""
    creator_username: str
    creator_desc: str


class ContentsResponse(BaseModel):
    """内容列表的响应类"""
    total_count: int
    contents: Optional[List[ContentNonTextResponse]] = None


class ContentsBackGroundResponse(BaseModel):
    """内容列表后台的响应类"""
    total_count: int
    contents: Optional[List[ContentNonTextBackGroundResponse]] = None