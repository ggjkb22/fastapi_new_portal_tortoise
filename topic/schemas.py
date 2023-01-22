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
        if (values['has_text'] and v is not None) or (not values['has_text'] and v is None):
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
    create_datetime: datetime
    modify_datetime: datetime


class TopicDelete(BaseModel):
    topic_id: conint(ge=1)


class TopicModify(TopicBase):
    topic_id: conint(ge=1)


class SubSiteTopicResponse(BaseModel):
    """子站的单个一级栏目"""
    id: int
    title: constr(max_length=50, min_length=1)
    prefix_path: str = Field(default=..., max_length=100, min_length=1, regex='^[A-Za-z0-9\-]+$')
    subtopics: Optional[List['SubSiteTopicResponse']]

class SubSiteTopicsResponse(BaseModel):
    """子站的所有栏目"""
    total_count: int
    topics: Optional[List[SubSiteTopicResponse]]