# 数据验证模型

from datetime import datetime
from typing import Optional, List, Set, Tuple
from pydantic import BaseModel, Field, validator, constr, conint
from .models import CustomTemplate
from app.utils.xss_defense import xss_defense


class TopicBase(BaseModel):
    """站点栏目数据模型基类"""
    title: constr(max_length=50, min_length=1)
    prefix_path: str = Field(default=..., max_length=100, min_length=1, regex='^[A-Za-z0-9\-]+$')
    has_text: bool = False
    custom_template: CustomTemplate
    topic_text: Optional[constr(min_length=1)] = None

    class Config:
        orm_mode = True

    @validator('topic_text')
    def check_logic(cls, v: str, values):
        """has_text参数与topic_text参数逻辑错误检查"""
        bool_v = bool(v)
        has_text_value = values['has_text']
        if (has_text_value and bool_v) or (has_text_value is False and bool_v is False):
            return v
        else:
            raise ValueError('has_text参数与topic_text参数逻辑错误')

    @validator('topic_text')
    def check_xss(cls, value: str):
        """XSS防御"""
        if value is None:
            return value
        if not xss_defense(value):
            raise ValueError('存在XSS风险')
        return value


class TopicCreate(TopicBase):
    """站点栏目数据模型响应类"""
    parent_topic: Optional[conint(ge=1)] = None
    subsite_id: conint(ge=1)


class TopicResponse(TopicBase):
    """站点栏目数据模型响应类"""
    id: int
    prefix_path: str = Field(default=..., max_length=200, min_length=1, regex='^[A-Za-z0-9\-]+$')
    parent_topic: Optional[conint(ge=1)] = None
    create_datetime: datetime
    modify_datetime: datetime


class TopicDelete(BaseModel):
    """删除子站栏目的请求体"""
    topic_id: conint(ge=1)


class TopicModify(TopicBase):
    """修改子站栏目的请求体"""
    topic_id: conint(ge=1)


class SubSiteTopicResponse(BaseModel):
    """子站的单个一级栏目的响应模型"""
    id: int
    title: constr(max_length=50, min_length=1)
    prefix_path: str = Field(default=..., max_length=200, min_length=1, regex='^[A-Za-z0-9\-]+$')
    subtopics: Optional[List['SubSiteTopicResponse']]


class SubSiteTopicsResponse(BaseModel):
    """子站的所有栏目的响应模型"""
    total_count: int
    topics: Optional[List[SubSiteTopicResponse]]