# 依赖项
from typing import Optional
from fastapi import Depends, Query
from content.schemas import ContentTypeCreate, ContentCreate, ContentTypeDelete, ContentTypeModify, ContentDelete, \
    ContentModify, ContentCheckApprove, ContentCheckBack
from content import curd as content_curd
from content.models import ContentStatus
from auth.dependencies.general import general_permission_verify_depends, general_paging_depends
from auth.utils.verify_user_permissions import VerifyUserPermissions
from auth.models import PermissionLevel


# 内容类型
# 增
@VerifyUserPermissions(need_permissions={'all_site_permission': 8})
async def create_content_type_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                      content_type_create_data: ContentTypeCreate):
    """
    创建内容类型依赖项
        1.通过全站管理员统一创建
        2.主要用于前端子站首页的排版展示
    """
    request, current_user = general_permission_verify
    content_type = await content_curd.create_content_type(creator=current_user,
                                                          content_type_create_data=content_type_create_data)
    return content_type


# 删
@VerifyUserPermissions(need_permissions={'all_site_permission': 8})
async def delete_content_type_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                      delete_content_type_create_data: ContentTypeDelete):
    """
    删除内容类型依赖项
        1.通过全站管理员统一管理
    """
    request, current_user = general_permission_verify
    content_type_delete_res = await content_curd.delete_content_type(delete_content_type_create_data)
    return content_type_delete_res


# 改
@VerifyUserPermissions(need_permissions={'all_site_permission': 8})
async def modify_content_type_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                      modify_content_type_create_data: ContentTypeModify):
    """
    修改内容类型依赖项
        1.通过全站管理员统一管理
    """
    request, current_user = general_permission_verify
    content_type_modify_res = await content_curd.modify_content_type(creator=current_user,
                                                                     modify_content_type_create_data=modify_content_type_create_data)
    return content_type_modify_res


# 查
async def get_all_content_type_depends():
    """
    查看所有内容类型依赖项
        1.没有做权限限制
    """
    all_content_type = await content_curd.get_all_content_type()
    return all_content_type


# 内容
# 增
@VerifyUserPermissions(topic_permission_level=PermissionLevel.can_publish.value)
async def draft_content_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                topic_data: ContentCreate):
    """
    发布内容(草稿)的依赖项
        1.至少拥有当前栏目的初审权限(等级2)
    """
    request, current_user = general_permission_verify
    content = await content_curd.create_content(creator=current_user, content_create_data=topic_data,
                                                status=ContentStatus.draft.value)
    return content


@VerifyUserPermissions(topic_permission_level=PermissionLevel.can_publish.value)
async def publish_content_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                  topic_data: ContentCreate):
    """
    发布内容(初审)的依赖项
        1.至少拥有当前栏目的初审权限(等级2)
    """
    request, current_user = general_permission_verify
    content = await content_curd.create_content(creator=current_user, content_create_data=topic_data,
                                                status=ContentStatus.check_pending.value)
    return content


@VerifyUserPermissions(topic_permission_level=PermissionLevel.can_last_judge.value)
async def approve_content_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                  topic_data: ContentCreate):
    """
    发布内容(终审)的依赖项
        1.至少拥有当前栏目的终审权限(等级4)
    """
    request, current_user = general_permission_verify
    content = await content_curd.create_content(creator=current_user, content_create_data=topic_data,
                                                status=ContentStatus.check_approve.value)
    return content


# 删
@VerifyUserPermissions(topic_permission_level=PermissionLevel.can_last_judge.value, content_topic_permission=True)
async def soft_delete_content_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                      content_data: ContentDelete):
    """
    删除内容(软删除)的依赖项
        1.至少拥有当前栏目的初审权限(等级4)或是自己创建的
        2.草稿状态下会被直接删除
        3.初审和终审状态下都会被放入回收站,在子站设置中的回收站清空时间时定期删除
    """
    request, current_user = general_permission_verify
    delete_content_res = await content_curd.soft_delete_content(content_data)
    return delete_content_res


@VerifyUserPermissions(topic_permission_level=PermissionLevel.can_last_judge.value, content_topic_permission=True)
async def delete_content_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                 content_data: ContentDelete):
    """
    删除内容(数据库删除)
        1.至少拥有当前栏目的初审权限(等级4)
        2.草稿状态下会被直接删除
        3.初审和终审状态下都会被放入回收站,在子站设置中的回收站清空时间时定期删除
    """
    request, current_user = general_permission_verify
    delete_content_res = await content_curd.delete_content(content_data)
    return delete_content_res


# 改
@VerifyUserPermissions(topic_permission_level=PermissionLevel.can_last_judge.value, content_topic_permission=True)
async def modify_content_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                 content_data: ContentModify):
    """修改内容的依赖项"""
    request, current_user = general_permission_verify
    modify_res = await content_curd.modify_content(content_data, current_user)
    return modify_res


@VerifyUserPermissions(topic_permission_level=PermissionLevel.can_publish.value, content_topic_relevance=True)
async def draft_check_pending_content_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                              content_data: ContentModify):
    """
    将内容草稿转为初审状态的依赖项
        1.至少拥有当前栏目的初审权限(等级2)
    """
    request, current_user = general_permission_verify
    check_pending_content_res = await content_curd.modify_content(content_data, current_user,
                                                                  draft_flag=ContentStatus.check_pending.value)
    return check_pending_content_res


@VerifyUserPermissions(topic_permission_level=PermissionLevel.can_last_judge.value, content_topic_relevance=True)
async def draft_check_approve_content_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                              content_data: ContentModify):
    """
    将内容草稿转为终审状态的依赖项
        1.至少拥有当前栏目的终审权限(等级4)
    """
    request, current_user = general_permission_verify
    check_approve_content_res = await content_curd.modify_content(content_data, current_user,
                                                                  draft_flag=ContentStatus.check_approve.value)
    return check_approve_content_res


@VerifyUserPermissions(topic_permission_level=PermissionLevel.can_last_judge.value, content_topic_relevance=True)
async def check_approve_content_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                        content_data: ContentCheckApprove):
    """
    对初审内容进行终审的依赖项
        1.至少拥有当前栏目的终审权限(等级4)
    """
    request, current_user = general_permission_verify
    check_approve_res = await content_curd.check_approve_content(content_data)
    return check_approve_res


@VerifyUserPermissions(topic_permission_level=PermissionLevel.can_last_judge.value, content_topic_relevance=True)
async def check_back_content_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                     content_data: ContentCheckBack):
    """
    对初审内容进行退回的依赖项
        1.至少拥有当前栏目的终审权限(等级4)
    """
    request, current_user = general_permission_verify
    check_back_res = await content_curd.check_back_content(content_data)
    return check_back_res


@VerifyUserPermissions(topic_permission_level=PermissionLevel.can_publish.value, content_topic_relevance=True)
async def back_content_pending_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                       content_data: ContentModify):
    """
    将退回的内容转为初审状态的依赖项
        1.至少拥有当前栏目的初审权限(等级2)
    """
    request, current_user = general_permission_verify
    back_content_pending_res = await content_curd.modify_content(content_data, current_user,
                                                                 back_flag=ContentStatus.check_pending.value)
    return back_content_pending_res


# 查
async def get_subsite_contents_for_content_type_depends(paging_data=Depends(general_paging_depends),
                                                        subsite_id: Optional[int] = Query(default=None, ge=1,
                                                                                          title='子站ID'),
                                                        subsite_prefix_path: Optional[str] = Query(default=None,
                                                                                                   max_length=80,
                                                                                                   min_length=1,
                                                                                                   regex='^[A-Za-z0-9\-]+$',
                                                                                                   title='子站前缀'),
                                                        content_type_id: int = Query(default=..., ge=1,
                                                                                     title='内容类型ID')):
    """
    获取内容类型对应的某个子站下的内容的依赖项(分页)
        1.不做权限限制
    """
    page, limit = paging_data['page'], paging_data['limit']
    subsite_contents_for_content_type_res = await content_curd.get_subsite_contents_for_content_type(page=page,
                                                                                                     limit=limit,
                                                                                                     subsite_id=subsite_id,
                                                                                                     subsite_prefix_path=subsite_prefix_path,
                                                                                                     content_type_id=content_type_id)
    return subsite_contents_for_content_type_res


async def get_approve_contents_for_topic_depends(paging_data=Depends(general_paging_depends),
                                                 topic_id: Optional[int] = Query(default=None, ge=1,
                                                                                 title='子站栏目ID'),
                                                 topic_prefix_path: Optional[str] = Query(default=None, max_length=80,
                                                                                          min_length=1,
                                                                                          regex='^[A-Za-z0-9\-]+$',
                                                                                          title='子站栏目前缀')):
    """
    获取某个子站栏目下的终审内容的依赖项(分页)
        1.没有做权限限制
    """
    page, limit = paging_data['page'], paging_data['limit']
    get_contents_for_topic_res = await content_curd.get_approve_contents_for_topic(page=page, limit=limit,
                                                                                   topic_id=topic_id,
                                                                                   topic_prefix_path=topic_prefix_path, )
    return get_contents_for_topic_res


@VerifyUserPermissions(topic_permission_level=PermissionLevel.can_publish.value)
async def get_contents_for_topic_exclude_draft_depends(*, general_permission_verify=Depends(
    general_permission_verify_depends),
                                                       paging_data=Depends(general_paging_depends),
                                                       topic_id: Optional[int] = Query(default=None, ge=1,
                                                                                       title='子站栏目ID'),
                                                       topic_prefix_path: Optional[str] = Query(default=None,
                                                                                                max_length=80,
                                                                                                min_length=1,
                                                                                                regex='^[A-Za-z0-9\-]+$',
                                                                                                title='子站栏目前缀')):
    """
    获取某个子站栏目下的所有内容的依赖项(除了非当前用户创建的草稿和回收站中的内容)
        1.主要用户后台
    """
    request, current_user = general_permission_verify
    page, limit = paging_data['page'], paging_data['limit']
    get_contents_for_topic_exclude_draft_res = await content_curd.get_contents_for_topic_exclude_draft(page=page,
                                                                                                       limit=limit,
                                                                                                       topic_id=topic_id,
                                                                                                       topic_prefix_path=topic_prefix_path)
    return get_contents_for_topic_exclude_draft_res


@VerifyUserPermissions(topic_permission_level=PermissionLevel.can_publish.value)
async def get_contents_for_topic_my_draft_depends(*,
                                                  general_permission_verify=Depends(general_permission_verify_depends),
                                                  paging_data=Depends(general_paging_depends),
                                                  topic_id: Optional[int] = Query(default=None, ge=1,
                                                                                  title='子站栏目ID'),
                                                  topic_prefix_path: Optional[str] = Query(default=None, max_length=80,
                                                                                           min_length=1,
                                                                                           regex='^[A-Za-z0-9\-]+$',
                                                                                           title='子站栏目前缀')):
    """
    获取当前用户的草稿内容的依赖项
        1.主要用户后台
    """
    request, current_user = general_permission_verify
    page, limit = paging_data['page'], paging_data['limit']
    get_contents_for_topic_my_draft_res = await content_curd.get_contents_for_topic_my_draft(page=page, limit=limit,
                                                                                             topic_id=topic_id,
                                                                                             topic_prefix_path=topic_prefix_path,
                                                                                             current_user=current_user)
    return get_contents_for_topic_my_draft_res


@VerifyUserPermissions(topic_permission_level=PermissionLevel.can_last_judge.value)
async def get_contents_for_topic_recycle_depends(*,
                                                 general_permission_verify=Depends(general_permission_verify_depends),
                                                 paging_data=Depends(general_paging_depends),
                                                 topic_id: Optional[int] = Query(default=None, ge=1,
                                                                                 title='子站栏目ID'),
                                                 topic_prefix_path: Optional[str] = Query(default=None, max_length=80,
                                                                                          min_length=1,
                                                                                          regex='^[A-Za-z0-9\-]+$',
                                                                                          title='子站栏目前缀')):
    """
    获取某个子站栏目下的回收站内的内容的依赖项
        1.主要用户后台
    """
    request, current_user = general_permission_verify
    page, limit = paging_data['page'], paging_data['limit']
    get_contents_for_topic_recycle_res = await content_curd.get_contents_for_topic_recycle(page=page, limit=limit,
                                                                                           topic_id=topic_id,
                                                                                           topic_prefix_path=topic_prefix_path)
    return get_contents_for_topic_recycle_res
