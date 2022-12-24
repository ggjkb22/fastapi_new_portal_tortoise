## 数据验证模型

from datetime import datetime,timedelta
from typing import Optional,List,Set,Tuple
from pydantic import BaseModel,Field,validator,constr
from .models import CustomTemplate
from app.utils.xss_defense import xss_defense


class TopicBase(BaseModel):
    """站点栏目数据模型基类"""
    title: constr(max_length=50,min_length=1)
    has_text: bool = False
    custom_template: int = 1
    parent_topic: Optional[int] = None
    subsite: int
    topic_text: str

    class Config:
        orm_mode = True

    @validator('topic_text')
    def check_xss(cls,value: str):
        """XSS防御"""
        if not xss_defense(value):
            raise ValueError('存在XSS风险')
        return value

class TopicCreate(TopicBase):
    """站点栏目数据模型响应类"""
    pass


class TopicResponse(TopicBase):
    """站点栏目数据模型响应类"""
    id: int
    create_datetime: datetime
    modify_datetime: datetime
        




        


    
