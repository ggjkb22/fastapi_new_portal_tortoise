# 路由与视图

from typing import Dict, List
from fastapi import APIRouter, Depends
from content.dependencies import create_content_type_depends, delete_content_type_depends, \
    modify_content_type_depends, get_all_content_type_depends, get_subsite_contents_for_content_type_depends, \
    draft_content_depends, publish_content_depends, approve_content_depends, soft_delete_content_depends, \
    delete_content_depends, modify_content_depends, get_approve_contents_for_topic_depends, \
    check_approve_content_depends, \
    check_back_content_depends, get_contents_for_topic_exclude_draft_depends, draft_check_pending_content_depends, \
    draft_check_approve_content_depends, get_contents_for_topic_my_draft_depends, back_content_pending_depends, \
    get_contents_for_topic_recycle_depends
from content.models import ContentType, Content
from content.schemas import ContentTypeResponse, ContentResponse, AllContentTypeResponse, ContentsResponse, \
    ContentsBackGroundResponse, ContentNonTextResponse

# 内容相关路由
content_router = APIRouter()


# 内容类型
# 增
@content_router.post('/create-content-type/', summary='创建内容类型', response_model=ContentTypeResponse)
async def create_content_type_route(content_type: ContentType = Depends(create_content_type_depends)):
    """
    创建内容类型
        1.通过全站管理员统一创建
        2.主要用于前端子站首页的排版展示
    """
    return content_type


# 删
@content_router.delete('/delete-content-type/', summary='删除内容类型')
async def delete_content_type_route(content_delete_res: bool = Depends(delete_content_type_depends)):
    """
    删除内容类型
        1.通过全站管理员统一管理
    """
    return content_delete_res


# 改
@content_router.put('/modify-content-type/', summary='修改内容类型', response_model=ContentTypeResponse)
async def delete_content_type_route(content_modify_res: bool = Depends(modify_content_type_depends)):
    """
    修改内容类型
        1.通过全站管理员统一管理
    """
    return content_modify_res


# 查
@content_router.get('/get-all-content-type/', summary='获取所有内容类型', response_model=AllContentTypeResponse)
async def get_all_content_type_route(all_content_type: AllContentTypeResponse = Depends(get_all_content_type_depends)):
    """
    获取所有内容类型
        1.没有做权限限制
    """
    return all_content_type


# 内容
# 增
@content_router.post('/draft-content/', summary='发布内容(草稿)', response_model=ContentResponse)
async def draft_content_route(content: Dict = Depends(draft_content_depends)):
    """
    发布内容(草稿)
        1.至少拥有当前栏目的初审权限(等级2)
    """
    return content


@content_router.post('/publish-content/', summary='发布内容(初审)', response_model=ContentResponse)
async def publish_content_route(content: Dict = Depends(publish_content_depends)):
    """
    发布内容(初审)
        1.至少拥有当前栏目的初审权限(等级2)
    """
    return content


@content_router.post('/approve-content/', summary='发布内容(终审)', response_model=ContentResponse)
async def approve_content_route(content: Dict = Depends(approve_content_depends)):
    """
    发布内容(终审)
        1.至少拥有当前栏目的终审权限(等级4)
    """
    return content


# 删
@content_router.delete('/soft-delete-content/', summary='删除内容(软删除)')
async def soft_delete_content_route(delete_content_res: bool = Depends(soft_delete_content_depends)):
    """
    删除内容(软删除)
        1.至少拥有当前栏目的终审权限(等级4)或是自己创建的
        2.草稿状态下会被直接删除
        3.初审和终审状态下都会被放入回收站,在子站设置中的回收站清空时间时定期删除
    """
    return delete_content_res


@content_router.delete('/delete-content/', summary='删除内容(数据库删除)')
async def delete_content_route(delete_content_res: bool = Depends(delete_content_depends)):
    """
    删除内容(数据库删除)
        1.至少拥有当前栏目的初审权限(等级2)
        2.草稿状态下会被直接删除
        3.初审和终审状态下都会被放入回收站,在子站设置中的回收站清空时间时定期删除
    """
    return delete_content_res


# 改
@content_router.put('/modify-content/', summary='修改内容', response_model=ContentResponse)
async def modify_content_route(modify_content_res: bool = Depends(modify_content_depends)):
    """
    修改内容
        1.拥有
    """
    return modify_content_res


@content_router.put('/draft-check-pending-content/', summary='将内容草稿转为初审状态', response_model=ContentResponse)
async def draft_check_pending_content_route(
        draft_check_pending_content_res=Depends(draft_check_pending_content_depends)):
    """
    将内容草稿转为初审状态
        1.至少拥有当前栏目的初审权限(等级2)
    """
    return draft_check_pending_content_res


@content_router.put('/draft-check-approve-content/', summary='将内容草稿转为终审状态', response_model=ContentResponse)
async def draft_check_approve_content_route(
        draft_check_approve_content_res=Depends(draft_check_approve_content_depends)):
    """
    将内容草稿转为终审状态
        1.至少拥有当前栏目的终审权限(等级4)
    """
    return draft_check_approve_content_res


@content_router.put('/back-content-pending/', summary='将退回的内容转为初审状态', response_model=ContentResponse)
async def back_content_pending_route(back_content_pending_res=Depends(back_content_pending_depends)):
    """
    将退回的内容转为初审状态
        1.至少拥有当前栏目的初审权限(等级2)
    """
    return back_content_pending_res


@content_router.put('/check-approve-content/', summary='对初审内容进行终审操作', response_model=ContentNonTextResponse)
async def check_approve_content_route(check_approve_content_res=Depends(check_approve_content_depends)):
    """
    对初审内容进行终审操作
        1.至少拥有当前栏目的终审权限(等级4)
    """
    return check_approve_content_res


@content_router.put('/check-back-content/', summary='对初审内容进行退回操作', response_model=ContentNonTextResponse)
async def check_back_content_route(check_back_content_res=Depends(check_back_content_depends)):
    """
    对初审内容进行退回操作
        1.至少拥有当前栏目的终审权限(等级4)
    """
    return check_back_content_res


# 查
@content_router.get('/get-subsite-contents-for-content-type/', summary='获取内容类型对应的某个子站下的终审内容(分页)',
                    response_model=ContentsResponse)
async def get_subsite_contents_for_content_type_route(
        subsite_contents_for_content_type_res=Depends(get_subsite_contents_for_content_type_depends)):
    """
    获取内容类型对应的某个子站下的终审内容(分页)
        1.没有做权限限制
    """
    return subsite_contents_for_content_type_res


@content_router.get('/get-approve-contents-for-topic/', summary='获取某个子站栏目下的终审内容(分页)',
                    response_model=ContentsResponse)
async def get_approve_contents_for_topic_route(
        get_approve_contents_for_topic_res=Depends(get_approve_contents_for_topic_depends)):
    """
    获取某个子站栏目下的终审内容(分页)
        1.没有做权限限制
    """
    return get_approve_contents_for_topic_res


@content_router.get('/get-contents-for-topic-exclude-draft/',
                    summary='获取某个子站栏目下的所有内容(除了非当前用户创建的草稿和回收站中的内容)',
                    response_model=ContentsBackGroundResponse)
async def get_contents_for_topic_exclude_draft_route(
        get_contents_for_topic_exclude_draft_res=Depends(get_contents_for_topic_exclude_draft_depends)):
    """
    获取某个子站栏目下的所有内容(除了非当前用户创建的草稿和回收站中的内容)
        1.至少拥有当前栏目的初审权限(等级2)
    """
    return get_contents_for_topic_exclude_draft_res


@content_router.get('/get-contents-for-topic-my-draft/', summary='获取当前用户的草稿内容',
                    response_model=ContentsBackGroundResponse)
async def get_contents_for_topic_my_draft_route(
        get_contents_for_topic_my_draft_res=Depends(get_contents_for_topic_my_draft_depends)):
    """
    获取当前用户的草稿内容
        1.至少拥有当前栏目的初审权限(等级2)
    """
    return get_contents_for_topic_my_draft_res


@content_router.get('/get-contents-for-topic-recycle/', summary='获取某个子站栏目下的回收站内的内容',
                    response_model=ContentsBackGroundResponse)
async def get_contents_for_topic_recycle_route(
        get_contents_for_topic_recycle_res=Depends(get_contents_for_topic_recycle_depends)):
    """
    获取某个子站栏目下的回收站内的内容
        1.至少拥有当前栏目的终审权限(等级4)
    """
    return get_contents_for_topic_recycle_res
