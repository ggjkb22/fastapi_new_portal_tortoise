# 依赖项
from fastapi import Depends, HTTPException, status
from topic.schemas import TopicCreate, TopicDelete, TopicModify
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
    topic = await topic_curd.create_topic(creator=current_user, topic_create_data=subsite_data)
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
    topic = await topic_curd.delete_topic(topic_data.topic_id, request.app.state.redis)
    return topic



# 改
@VerifyUserPermissions(topic_permission_level=PermissionLevel.super_admin.value)
async def modify_topic_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                               topic_data: TopicModify):
    """修改子站栏目依赖项"""
    request, current_user = general_permission_verify
    topic_modify_res = await topic_curd.modify_topic(topic_data, request.app.state.redis)
    return topic_modify_res


# 查