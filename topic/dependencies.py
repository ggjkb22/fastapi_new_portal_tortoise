# 依赖项
from fastapi import Depends, HTTPException, status
from .schemas import TopicCreate
from . import curd
from subsite import curd as subsite_curd
from auth.dependencies.general import general_permission_verify_depends
from auth.utils.verify_user_permissions import VerifyUserPermissions


# 子站栏目
async def create_topic_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                               topic_create_data: TopicCreate):
    """创建子站栏目依赖项"""
    request, current_user = general_permission_verify
    try:
        topic = await curd.create_topic(creator=current_user, topic_create_data=topic_create_data)
    except (curd.TopicExistException, curd.TopicNotFindException, subsite_curd.SubSiteNotFindException) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return topic
