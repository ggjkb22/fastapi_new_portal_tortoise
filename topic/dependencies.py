# 依赖项
from typing import Optional
from fastapi import Depends, Query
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
        1.至少拥有该子站的最高权限(等级8)
        2.为了配合权限验证装饰器进行权限检测,将传进来的schema 的名称改为 subsite_data
    """
    request, current_user = general_permission_verify
    topic = await topic_curd.create_topic(creator=current_user, topic_create_data=subsite_data ,app=request.app)
    return topic


# 删
@VerifyUserPermissions(topic_permission_level=PermissionLevel.super_admin.value)
async def delete_topic_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                               topic_data: TopicDelete):
    """
    删除子站栏目依赖项
        1.至少拥有该子站栏目的最高权限(等级8)
        2.为了配合权限验证装饰器进行权限检测,将传进来的schema 的名称改为 subsite_data
    """
    request, current_user = general_permission_verify
    topic = await topic_curd.delete_topic(topic_id=topic_data.topic_id, redis=request.app.state.redis, app=request.app)
    return topic


# 改
@VerifyUserPermissions(topic_permission_level=PermissionLevel.super_admin.value)
async def modify_topic_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                               topic_data: TopicModify):
    """
    修改子站栏目依赖项
        1.至少拥有该子站栏目的最高权限(等级8)
    """
    request, current_user = general_permission_verify
    topic_modify_res = await topic_curd.modify_topic(topic_modify_data=topic_data, redis=request.app.state.redis, app=request.app)
    return topic_modify_res


# 查
async def get_topic_info_depends(topic_id: Optional[int] = Query(default=None, ge=1, title='子站栏目ID'),
                                topic_prefix_path: Optional[str] = Query(default=None, max_length=200, min_length=1, regex='^[A-Za-z0-9\-]+$', title='子站栏目前缀')):
    """查看单个子站栏目信息依赖项"""
    topic_info = await topic_curd.get_topic_info(topic_id=topic_id, topic_prefix_path=topic_prefix_path)
    return topic_info


@VerifyUserPermissions(subsite_permission_level=PermissionLevel.can_publish.value)
async def get_subsite_topics_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                    subsite_id: Optional[int] = Query(default=None, ge=1, title='子站ID'),
                                    subsite_prefix_path: Optional[str] = Query(default=None, max_length=80, min_length=1, regex='^[A-Za-z0-9\-]+$', title='子站前缀'),):
    """
    获取某个子站下的所有子站栏目依赖项
        1.至少拥有该子站的初审权限(等级2)
    """
    request, current_user = general_permission_verify
    subsite_topics_res = await topic_curd.get_subsite_topics(subsite_id=subsite_id, subsite_prefix_path=subsite_prefix_path, app=request.app)
    return subsite_topics_res