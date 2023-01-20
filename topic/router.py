# 路由与视图

from typing import Dict
from fastapi import APIRouter, Depends
from topic.dependencies import create_topic_depends, delete_topic_depends, modify_topic_depends
from topic.schemas import TopicResponse
from topic.models import Topic

topic_router = APIRouter()


# 子站栏目
# 增
@topic_router.post('/create-topic/', summary='创建子站栏目', response_model=TopicResponse)
async def create_topic_route(topic: Dict = Depends(create_topic_depends)):
    """创建子站栏目"""
    return topic


# 删
@topic_router.delete('/delete-topic/', summary='删除子站栏目')
async def delete_topic_route(delete_topic_res: bool = Depends(delete_topic_depends)):
    """删除子站栏目"""
    return delete_topic_res


# 改
@topic_router.put('/modify-topic/', summary='修改子站栏目', response_model=TopicResponse)
async def delete_topic_route(modify_topic_res: Topic = Depends(modify_topic_depends)):
    """修改子站栏目"""
    return modify_topic_res


# 查
