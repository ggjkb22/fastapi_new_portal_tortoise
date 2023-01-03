## 路由与视图

from typing import Dict
from fastapi import APIRouter,Depends
from .dependencies import create_content_type_depends,create_content_depends
from .models import ContentType,Content
from .schemas import ContentTypeResponse,ContentResponse

## 内容相关路由
content_router = APIRouter()

## 内容类型
@content_router.post('/create-content-type/',summary='创建内容类型',response_model=ContentTypeResponse)
async def create_content_type_route(content_type: ContentType=Depends(create_content_type_depends)):
    """创建内容类型"""
    return content_type


## 内容
@content_router.post('/create-content/',summary='创建内容',response_model=ContentResponse)
async def create_content_route(content:Dict=Depends(create_content_depends)):
    """创建内容"""
    return content


# ## 内容模型相关路由
# content_model_router = APIRouter()

# ## 内容模型
# @content_model_router.post('/create-content-model/',response_model=ContentModelResponse)
# async def create_content_model_route(content_model: Dict=Depends(create_content_model_depends)):
#     return content_model

