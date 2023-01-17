# 数据模型

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, constr, validator, conint
from app.settings import get_settings

settings = get_settings()


class SiteBase(BaseModel):
    """站点数据模型基类"""
    name: constr(max_length=80, min_length=1)
    prefix_path: str = Field(default=..., max_length=80, min_length=1, regex='^[A-Za-z0-9\-]+$')
    reception_logo: Optional[str] = Field(default=None, max_length=200, min_length=1,
                                          regex=f'^/{settings.MEDIA_BASE_FOLDER_NAME}/images/')
    backstage_logo: Optional[str] = Field(default=None, max_length=200, min_length=1,
                                          regex=f'^/{settings.MEDIA_BASE_FOLDER_NAME}/files/')
    recycled_delete_days: int = Field(default=30, le=180, gt=0)

    class Config:
        orm_mode = True

    # 路径验证器
    @validator('reception_logo', 'backstage_logo')
    def check_path(cls, value: str):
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


class SitesOneResponse(SiteResponse):
    creator:

class SitesResponse(BaseModel):
    """子站列表响应数据模型"""
    total_count: int
    result: Optional[List[SitesOneResponse]] = None


class CurrentUserSiteResponse(BaseModel):
    id: int
    name: constr(max_length=80, min_length=1)
    prefix_path: str = Field(default=..., max_length=80, min_length=1, regex='^[A-Za-z0-9\-]+$')
    reception_logo: Optional[str] = Field(default=None, max_length=200, min_length=1,
                                          regex=f'^/{settings.MEDIA_BASE_FOLDER_NAME}/images/')
    backstage_logo: Optional[str] = Field(default=None, max_length=200, min_length=1,
                                          regex=f'^/{settings.MEDIA_BASE_FOLDER_NAME}/files/')


class CurrentUserSitesResponse(BaseModel):
    """当前用户有权访问的子站列表响应数据模型"""
    total_count: int
    result: Optional[List[CurrentUserSiteResponse]] = None


class SiteDelete(BaseModel):
    """删除站点请求体"""
    subsite_id: conint(ge=1)


class SiteModify(SiteBase):
    """修改站点请求体"""
    subsite_id: conint(ge=1)
