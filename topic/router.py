# 路由与视图

from typing import Dict
from fastapi import APIRouter, Depends
from .dependencies import create_topic_depends
from .schemas import TopicResponse

topic_router = APIRouter()


# 子站栏目
@topic_router.post('/create-topic/', summary='创建子站栏目', response_model=TopicResponse)
async def create_topic_route(topic: Dict = Depends(create_topic_depends)):
    """创建子站栏目"""
    return topic
