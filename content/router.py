# 路由与视图

from typing import Dict, List
from fastapi import APIRouter, Depends
from content.dependencies import create_content_type_depends, delete_content_type_depends, \
    modify_content_type_depends, get_all_content_type_depends, get_subsite_contents_for_content_type_depends, \
    draft_content_depends, publish_content_depends, approve_content_depends, soft_delete_content_depends, \
    delete_content_depends, modify_content_depends
from content.models import ContentType, Content
from content.schemas import ContentTypeResponse, ContentResponse, AllContentTypeResponse, ContentsResponse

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
        1.至少拥有当前栏目的初审权限(等级4)或是自己创建的
        2.草稿状态下会被直接删除
        3.初审和终审状态下都会被放入回收站,在子站设置中的回收站清空时间时定期删除
    """
    return delete_content_res


@content_router.delete('/delete-content/', summary='删除内容(数据库删除)')
async def delete_content_route(delete_content_res: bool = Depends(delete_content_depends)):
    """
    删除内容(数据库删除)
        1.至少拥有当前栏目的初审权限(等级4)
        2.草稿状态下会被直接删除
        3.初审和终审状态下都会被放入回收站,在子站设置中的回收站清空时间时定期删除
    """
    return delete_content_res


# 改
@content_router.put('/modify-content/', summary='修改内容', response_model=ContentResponse)
async def modify_content_route(modify_content_res: bool = Depends(modify_content_depends)):
    """修改内容"""
    return modify_content_res


# 查
@content_router.get('/get-subsite-contents-for-content-type/', summary='获取内容类型对应的某个子站下的内容(分页)', response_model=ContentsResponse)
async def get_subsite_contents_for_content_type_route(subsite_contents_for_content_type_res=Depends(get_subsite_contents_for_content_type_depends)):
    """
    获取内容类型对应的某个子站下的内容(分页)
        1.没有做权限限制
    """
    return subsite_contents_for_content_type_res
