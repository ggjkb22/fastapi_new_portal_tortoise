# 路由与视图

from typing import Dict, List
from fastapi import APIRouter, Depends
from topic.dependencies import create_topic_depends, delete_topic_depends, modify_topic_depends, get_topic_info_depends,\
    get_subsite_topics_depends
from topic.schemas import TopicResponse
from topic.models import Topic

topic_router = APIRouter()


# 子站栏目
# 增
@topic_router.post('/create-topic/', summary='创建子站栏目', response_model=TopicResponse)
async def create_topic_route(topic: Dict = Depends(create_topic_depends)):
    """
    创建子站栏目
        1.至少拥有该子站的最高权限(等级8)
    """
    return topic


# 删
@topic_router.delete('/delete-topic/', summary='删除子站栏目')
async def delete_topic_route(delete_topic_res: bool = Depends(delete_topic_depends)):
    """
    删除子站栏目
        1.至少拥有该子站栏目的最高权限(等级8)
    """
    return delete_topic_res


# 改
@topic_router.put('/modify-topic/', summary='修改子站栏目', response_model=TopicResponse)
async def delete_topic_route(modify_topic_res: Topic = Depends(modify_topic_depends)):
    """
    修改子站栏目
        1.至少拥有该子站栏目的最高权限(等级8)
    """
    return modify_topic_res


# 查
@topic_router.get('/get-topic-info/', summary='查看单个子站栏目信息', response_model=TopicResponse)
async def get_topic_info_route(topic_info_res: Topic = Depends(get_topic_info_depends)):
    """查看单个子站栏目信息"""
    return topic_info_res


@topic_router.get('/get-subsite-topics/', summary='查看某个子站下的所有子站栏目')
async def get_subsite_topics_route(subsite_topics_res: List = Depends(get_subsite_topics_depends)):
    """
    查看某个子站下的所有子站栏目
        1.至少拥有该子站的初审权限(等级2)
    """
    return subsite_topics_res