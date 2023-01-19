# 依赖项
from fastapi import Depends, HTTPException, status
from topic.schemas import TopicCreate, TopicDelete
from topic import curd as topic_curd
from subsite import curd as subsite_curd
from auth.dependencies.general import general_permission_verify_depends
from auth.utils.verify_user_permissions import VerifyUserPermissions
from auth.models import PermissionLevel


# 子站栏目
# 增
@VerifyUserPermissions(subsite_permission_level=PermissionLevel.super_admin.value)
async def create_topic_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                               subsite_data: TopicCreate):
    """
    创建子站栏目依赖项
        1.需要子站的最高权限才能创建对应子站的子站栏目
        2.为了配合权限验证装饰器进行权限检测,将传进来的schema 的名称改为 subsite_data
    """
    request, current_user = general_permission_verify
    try:
        topic = await topic_curd.create_topic(creator=current_user, topic_create_data=subsite_data)
    except (topic_curd.TopicExistException, topic_curd.TopicNotFindException, subsite_curd.SubSiteNotFindException) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return topic


# 删
@VerifyUserPermissions(topic_permission_level=PermissionLevel.super_admin.value)
async def delete_topic_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                               topic_data: TopicDelete):
    """
    删除子站栏目依赖项
        1.需要子站的最高权限才能删除对应子站的子站栏目
        2.为了配合权限验证装饰器进行权限检测,将传进来的schema 的名称改为 subsite_data
    """
    request, current_user = general_permission_verify
    try:
        topic = await topic_curd.delete_topic(topic_data.topic_id, request.app.state.redis)
    except topic_curd.TopicNotFindException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return topic



# 改
async def modify_topic_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                               ):
    """修改子站栏目依赖项"""
    request, current_user = general_permission_verify


# 查