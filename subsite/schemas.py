## 数据模型

from datetime import datetime
from pydantic import BaseModel,Field,constr,validator
from typing import List,Optional


class SiteBase(BaseModel):
    """站点数据模型基类"""
    name: constr(max_length=100,min_length=1)
    prefix_path: constr(max_length=100,min_length=1)
    reception_logo: Optional[constr(max_length=200,min_length=1)] = None
    backstage_logo: Optional[constr(max_length=200,min_length=1)] = None
    recycled_delete_days: int = Field(default=30,le=180,gt=0)

    class Config:
        orm_mode = True
    
    ## 路径验证器
    @validator('reception_logo','backstage_logo')
    def check_path(cls,value: str):
        if value is None:
            return value
        if not value.startswith('/'):
            raise ValueError('路径格式错误')
        return value
    
class SiteCreate(SiteBase):
    """站点数据模型响应类"""
    pass


class SiteResponse(SiteBase):
    """站点数据模型响应类"""
    id: int
    create_datetime: datetime
    modify_datetime: datetime
        