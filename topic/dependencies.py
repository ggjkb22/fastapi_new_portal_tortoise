## 依赖项
from fastapi import Depends,HTTPException,status
from .schemas import TopicCreate
from . import curd
from subsite import curd as subsite_curd
from auth.login.dependencies import get_current_user
from auth.models import User


## 子站栏目
async def create_topic_depends(*,current_user: User=Depends(get_current_user),topic_create_data: TopicCreate):
    """创建子站栏目依赖项"""
    try:
        topic = await curd.create_topic(creator=current_user,topic_create_data=topic_create_data)
    except (curd.TopicExistException,curd.TopicNotFindException,subsite_curd.SubSiteNotFindException) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=e.args[0])
    return topic