## 路由与视图

from typing import Dict
from fastapi import APIRouter,Depends
from .dependencies import create_topic_depends
from .schemas import TopicResponse


topic_router = APIRouter()

## 子站
@topic_router.post('/create-topic/',response_model=TopicResponse)
async def create_topic_route(topic: Dict=Depends(create_topic_depends)):
    return topic
