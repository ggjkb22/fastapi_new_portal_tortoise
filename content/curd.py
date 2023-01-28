# 数据库curd逻辑
from datetime import datetime
from typing import Optional
import json
from fastapi.encoders import jsonable_encoder
from tortoise.expressions import Q, F
from tortoise.transactions import atomic
from tortoise import Tortoise
from content.models import ContentType, Content, ContentText, ContentStatus
from content.schemas import ContentTypeCreate, ContentCreate, ContentTypeDelete, ContentTypeModify, \
    AllContentTypeResponse, ContentModify, ContentDelete, ContentsResponse, ContentsBackGroundResponse
from auth.models import User
from topic import curd as topic_curd
from subsite import curd as subsite_curd


# curd 逻辑功能封装
# 内容类型
# 异常类
class ContentTypeNotFindException(Exception):
    """未找到内容类型的异常类"""
    pass


class ContentTypeExistException(Exception):
    """内容类型已存在的异常类"""
    pass


# CURD
# 查
async def get_content_type(content_type_id: Optional[int] = None, content_type_name: Optional[str] = None):
    """获取单个内容类型信息"""
    if content_type_id:
        db_query = await ContentType.get_or_none(id=content_type_id)
    elif content_type_name:
        db_query = await ContentType.get_or_none(name=content_type_name)
    else:
        raise ContentTypeNotFindException('未提供查询参数')
    return db_query


async def get_all_content_type():
    """获取所有内容类型"""
    all_content_type = await ContentType.all()
    all_content_type_total_count = len(all_content_type)
    all_content_type_res = AllContentTypeResponse(total_count=all_content_type_total_count,
                                                  content_types=all_content_type)
    return all_content_type_res


# 增
@atomic()
async def create_content_type(creator: User, content_type_create_data: ContentTypeCreate):
    """创建内容类型"""
    # 检查ContentType是否已存在
    if await get_content_type(content_type_name=content_type_create_data.name):
        raise ContentTypeExistException("该内容类型的名称已存在")
    content_type = await ContentType.create(creator=creator, name=content_type_create_data.name,
                                            description=content_type_create_data.description)
    return content_type


# 删
@atomic()
async def delete_content_type(delete_type_create_data: ContentTypeDelete):
    """删除内容类型"""
    content_type: Optional[ContentType] = await get_content_type(
        content_type_id=delete_type_create_data.content_type_id)
    if content_type is None:
        raise ContentTypeNotFindException('该内容类型不存在')
    # 如果存在则删除该内容类型
    await content_type.delete()
    return True


# 改
@atomic()
async def modify_content_type(creator: User, modify_content_type_create_data: ContentTypeModify):
    """修改内容类型"""
    content_type: Optional[ContentType] = await get_content_type(
        content_type_id=modify_content_type_create_data.content_type_id)
    if content_type is None:
        raise ContentTypeNotFindException('该内容类型不存在')
    # 如果存在则开始修改该内容类型
    content_type.creator = creator
    content_type.name = modify_content_type_create_data.name
    content_type.description = modify_content_type_create_data.description
    await content_type.save()
    return content_type


# 内容
# 异常类
class ContentNotFindException(Exception):
    """未找到内容的异常类"""
    pass


class ContentExistException(Exception):
    """内容已存在的异常类"""
    pass


class ContentStatusException(Exception):
    """内容状态错误的异常类"""
    pass


class ContentCreatorException(Exception):
    """非内容创建者异常类"""
    pass


# CURD
# 查
async def get_content(content_id: Optional[int] = None) -> Optional[Content]:
    """获取单个内容信息"""
    if content_id is None:
        raise ContentNotFindException('未提供查询参数')
    db_query = await Content.get_or_none(id=content_id)
    return db_query


async def get_subsite_contents_for_content_type(*, page, limit, subsite_id, subsite_prefix_path, content_type_id):
    """获取内容类型对应的某个子站下的内容"""
    content_type = await get_content_type(content_type_id=content_type_id)
    if content_type is None:
        raise ContentTypeNotFindException("该内容类型不存在")
    subsite = await subsite_curd.get_subsite(subsite_id=subsite_id, subsite_prefix_path=subsite_prefix_path)
    if subsite is None:
        raise subsite_curd.SubSiteNotFindException("该子站不存在")
    offset_arg = (page - 1) * limit
    now_datetime = datetime.now()
    content_type_contents_filter = content_type.contents.filter(subsite=subsite,
                                                                status=ContentStatus.check_approve.value,
                                                                sort_datetime__lte=now_datetime).order_by(
        '-sort_datetime', '-create_datetime', '-modify_datetime')
    content_type_contents_count = await content_type_contents_filter.count()
    content_type_contents = await content_type_contents_filter.all().offset(offset_arg).limit(limit)
    content_type_contents_res = ContentsResponse(total_count=content_type_contents_count,
                                                 contents=content_type_contents)
    return content_type_contents_res


async def get_approve_contents_for_topic(*, page, limit, topic_id, topic_prefix_path):
    """获取某个子站栏目下的终审内容"""
    topic = await topic_curd.get_topic(topic_id=topic_id, topic_prefix_path=topic_prefix_path)
    if topic is None:
        raise topic_curd.TopicNotFindException("该子站栏目不存在")
    offset_arg = (page - 1) * limit
    now_datetime = datetime.now()
    topic_contents_filter = topic.contents.filter(sort_datetime__lte=now_datetime,
                                                  status=ContentStatus.check_approve.value).order_by('-is_top',
                                                                                                     '-is_top_datetime',
                                                                                                     '-sort_datetime',
                                                                                                     '-create_datetime',
                                                                                                     '-modify_datetime')
    topic_contents_count = await topic_contents_filter.count()
    topic_contents = await topic_contents_filter.all().offset(offset_arg).limit(limit)
    topic_contents_res = ContentsResponse(total_count=topic_contents_count, contents=topic_contents)
    return topic_contents_res


async def get_contents_for_topic_exclude_draft(*, page, limit, topic_id, topic_prefix_path):
    """
    获取某个子站栏目下的所有内容(除了草稿和回收站中的内容)
        1.主要用户后台
    """
    topic = await topic_curd.get_topic(topic_id=topic_id, topic_prefix_path=topic_prefix_path)
    if topic is None:
        raise topic_curd.TopicNotFindException("该子站栏目不存在")
    offset_arg = (page - 1) * limit
    # 排除掉状态为草稿与回收站的内容
    topic_contents_filter = Content.filter(topic=topic).exclude(Q(status=ContentStatus.recycle_bin.value),
                                                                Q(status=ContentStatus.draft.value)).order_by('-is_top',
                                                                                                              '-is_top_datetime',
                                                                                                              '-sort_datetime',
                                                                                                              '-create_datetime',
                                                                                                              '-modify_datetime')
    topic_contents_count = await topic_contents_filter.count()
    topic_contents = await topic_contents_filter.all().offset(offset_arg).limit(limit).select_related('creator')
    topic_contents_result = []
    for topic_content in topic_contents:
        topic_content_dict = {
            'id': topic_content.id,
            'creator_username': topic_content.creator.username,
            'creator_desc': topic_content.creator.description,
            'title': topic_content.title,
            'external_link': topic_content.external_link,
            'status': topic_content.status,
            'is_top': topic_content.is_top,
            'is_top_datetime': topic_content.is_top_datetime,
            'sort_datetime': topic_content.sort_datetime,
            'custom_template': topic_content.custom_template,
            'authors': topic_content.authors,
            'attachment_images': topic_content.attachment_images,
            'attachment_files': topic_content.attachment_files
        }
        topic_contents_result.append(topic_content_dict)
    topic_contents_res = ContentsBackGroundResponse(total_count=topic_contents_count, contents=topic_contents_result)
    return topic_contents_res


async def get_contents_for_topic_my_draft(*, page, limit, topic_id, topic_prefix_path, current_user):
    """
    获取当前用户的草稿内容
        1.主要用户后台
    """
    topic = await topic_curd.get_topic(topic_id=topic_id, topic_prefix_path=topic_prefix_path)
    if topic is None:
        raise topic_curd.TopicNotFindException("该子站栏目不存在")
    offset_arg = (page - 1) * limit
    # 获取当前用户的草稿
    topic_contents_filter = Content.filter(Q(topic=topic), Q(status=ContentStatus.draft.value),
                                           Q(creator=current_user)).order_by('-is_top', '-is_top_datetime',
                                                                             '-sort_datetime', '-create_datetime',
                                                                             '-modify_datetime')
    topic_contents_count = await topic_contents_filter.count()
    topic_contents = await topic_contents_filter.all().offset(offset_arg).limit(limit).select_related('creator')
    topic_contents_result = []
    for topic_content in topic_contents:
        topic_content_dict = {
            'id': topic_content.id,
            'creator_username': topic_content.creator.username,
            'creator_desc': topic_content.creator.description,
            'title': topic_content.title,
            'external_link': topic_content.external_link,
            'status': topic_content.status,
            'is_top': topic_content.is_top,
            'is_top_datetime': topic_content.is_top_datetime,
            'sort_datetime': topic_content.sort_datetime,
            'custom_template': topic_content.custom_template,
            'authors': topic_content.authors,
            'attachment_images': topic_content.attachment_images,
            'attachment_files': topic_content.attachment_files
        }
        topic_contents_result.append(topic_content_dict)
    topic_contents_res = ContentsBackGroundResponse(total_count=topic_contents_count, contents=topic_contents_result)
    return topic_contents_res


async def get_contents_for_topic_recycle(*, page, limit, topic_id, topic_prefix_path):
    """
    获取某个子站栏目下的回收站内的内容
        1.主要用户后台
    """
    topic = await topic_curd.get_topic(topic_id=topic_id, topic_prefix_path=topic_prefix_path)
    if topic is None:
        raise topic_curd.TopicNotFindException("该子站栏目不存在")
    offset_arg = (page - 1) * limit
    # 获取当前用户的草稿
    topic_contents_filter = Content.filter(Q(topic=topic), Q(status=ContentStatus.recycle_bin.value),).order_by('-is_top', '-is_top_datetime',
                                                                             '-sort_datetime', '-create_datetime',
                                                                             '-modify_datetime')
    topic_contents_count = await topic_contents_filter.count()
    topic_contents = await topic_contents_filter.all().offset(offset_arg).limit(limit).select_related('creator')
    topic_contents_result = []
    for topic_content in topic_contents:
        topic_content_dict = {
            'id': topic_content.id,
            'creator_username': topic_content.creator.username,
            'creator_desc': topic_content.creator.description,
            'title': topic_content.title,
            'external_link': topic_content.external_link,
            'status': topic_content.status,
            'is_top': topic_content.is_top,
            'is_top_datetime': topic_content.is_top_datetime,
            'recycle_bin_datetime': topic_content.recycle_bin_datetime,
            'sort_datetime': topic_content.sort_datetime,
            'custom_template': topic_content.custom_template,
            'authors': topic_content.authors,
            'attachment_images': topic_content.attachment_images,
            'attachment_files': topic_content.attachment_files,
            'check_back_reason': topic_content.check_back_reason,
            'check_back_datetime': topic_content.check_back_datetime,
        }
        topic_contents_result.append(topic_content_dict)
    topic_contents_res = ContentsBackGroundResponse(total_count=topic_contents_count, contents=topic_contents_result)
    return topic_contents_res


# 增
@atomic()
async def create_content(creator: User, content_create_data: ContentCreate, status):
    """创建内容"""
    # 检查Topic是否已存在
    topic = await topic_curd.get_topic(topic_id=content_create_data.topic_id)
    if topic is None:
        raise topic_curd.TopicNotFindException('该子站栏目不存在')
    # 获取子站栏目所属的子站
    subsite = await topic.subsite.first()
    # 初始化content
    attachment_images = list(content_create_data.attachment_images) if isinstance(content_create_data.attachment_images,
                                                                                  set) else None
    attachment_files = list(content_create_data.attachment_files) if isinstance(content_create_data.attachment_files,
                                                                                set) else None
    authors = list(content_create_data.authors) if isinstance(content_create_data.authors, set) else None
    content = await Content.create(creator=creator, title=content_create_data.title,
                                   status=status, is_top=content_create_data.is_top,
                                   is_top_datetime=content_create_data.is_top_datetime,
                                   sort_datetime=content_create_data.sort_datetime,
                                   custom_template=content_create_data.custom_template,
                                   authors=authors, external_link=content_create_data.external_link,
                                   attachment_images=attachment_images, attachment_files=attachment_files,
                                   topic=topic, subsite=subsite)
    # 插入指定的 content_type
    content_type_id_list = [f"Q(id={content_type_id})" for content_type_id in content_create_data.content_types]
    if content_type_id_list:
        content_type_id_list_str = ' | '.join(content_type_id_list)
        content_types = await ContentType.filter(eval(content_type_id_list_str)).all()
        for content_type in content_types:
            await content.content_types.add(content_type)
    # 生成 content_text
    content_text = await ContentText.create(text=content_create_data.content_text, content=content)
    result = {
        'id': content.id,
        'title': content.title,
        'external_link': content.external_link,
        'status': content.status,
        'is_top': content.is_top,
        'is_top_datetime': content.is_top_datetime,
        'sort_datetime': content.sort_datetime,
        'custom_template': content.custom_template,
        'authors': content.authors,
        'attachment_images': content.attachment_images,
        'attachment_files': content.attachment_files,
        'topic_id': topic.id,
        'content_types': content_types,
        'content_text': content_text.text,
        'check_back_reason': content.check_back_reason,
        'check_back_datetime': content.check_back_datetime,
        'create_datetime': content.create_datetime,
        'modify_datetime': content.modify_datetime,
    }
    return result


# 删
@atomic()
async def soft_delete_content(content_data: ContentDelete):
    """
    删除内容(软删除)
        1.草稿状态下直接删除
    """
    content = await get_content(content_id=content_data.content_id)
    if content is None:
        raise ContentNotFindException("该栏目内容不存在")
    # 草稿状态下直接从数据库中删除
    if content.status == ContentStatus.draft.value:
        await content.delete()
    else:
        now_datetime = datetime.now()
        content.status = ContentStatus.recycle_bin.value
        content.recycle_bin_datetime = now_datetime
        await content.save()
    return True


@atomic()
async def delete_content(content_data: ContentDelete):
    """删除内容(数据库中删除)"""
    content = await get_content(content_id=content_data.content_id)
    if content is None:
        raise ContentNotFindException("该栏目内容不存在")
    await content.delete()
    return True


# 改
@atomic()
async def modify_content(content_data: ContentModify, current_user: User, draft_flag=False, back_flag=False):
    """
    修改内容
        1.draft_flag表示是将内容草稿改为初审状态
    """
    content: Content = await get_content(content_id=content_data.content_id)
    if content is None:
        raise ContentNotFindException("该栏目内容不存在")
    # 修改内容的附件
    attachment_images = list(content_data.attachment_images) if isinstance(content_data.attachment_images,
                                                                           set) else None
    attachment_files = list(content_data.attachment_files) if isinstance(content_data.attachment_files,
                                                                         set) else None
    authors = list(content_data.authors) if isinstance(content_data.authors, set) else None
    # 清空并插入指定的 content_type
    await content.content_types.clear()
    content_type_id_list = [f"Q(id={content_type_id})" for content_type_id in content_data.content_types]
    if content_type_id_list:
        content_type_id_list_str = ' | '.join(content_type_id_list)
        content_types = await ContentType.filter(eval(content_type_id_list_str)).all()
        for content_type in content_types:
            await content.content_types.add(content_type)
    # 修改 content_text
    content_text: ContentText = await content.content_text.first()
    content_text.text = content_data.content_text
    await content_text.save()
    # 更新content 的其他信息
    content.title = content_data.title
    content.external_link = content_data.external_link
    content.is_top = content_data.is_top
    content.is_top_datetime = content_data.is_top_datetime
    content.sort_datetime = content_data.sort_datetime
    content.custom_template = content_data.custom_template
    content.authors = authors
    content.attachment_images = attachment_images
    content.attachment_files = attachment_files
    # 内容草稿可同时对status进行修改
    if draft_flag:
        # 检查当前内容是否为草稿状态
        if content.status != ContentStatus.draft.value:
            raise ContentStatusException("该内容非草稿状态")
        # 检查当前草稿是否为当前用户创建，只有用户才能修改自己的草稿
        content_creator = await content.creator.first()
        if content_creator.id != current_user.id:
            raise ContentCreatorException("该草稿非当前用户创建")
        # 修改草稿为指定状态
        if draft_flag == ContentStatus.check_pending.value:
            content.status = ContentStatus.check_pending.value
        elif draft_flag == ContentStatus.check_approve.value:
            content.status = ContentStatus.check_approve.value
    # 修改退回的内容为初审状态
    elif back_flag == ContentStatus.check_pending.value:
        # 检查当前内容是否为退回状态
        if content.status != ContentStatus.check_back.value:
            raise ContentStatusException("该内容非退回状态")
        content.status = ContentStatus.check_pending.value
    await content.save()
    # 获取一下topic用于返回结果
    topic = await content.topic.first()
    result = {
        'id': content.id,
        'title': content.title,
        'external_link': content.external_link,
        'status': content.status,
        'is_top': content.is_top,
        'is_top_datetime': content.is_top_datetime,
        'sort_datetime': content.sort_datetime,
        'custom_template': content.custom_template,
        'authors': content.authors,
        'attachment_images': content.attachment_images,
        'attachment_files': content.attachment_files,
        'topic_id': topic.id,
        'content_types': content_types,
        'content_text': content_text.text,
        'check_back_reason': content.check_back_reason,
        'check_back_datetime': content.check_back_datetime,
        'create_datetime': content.create_datetime,
        'modify_datetime': content.modify_datetime,
    }
    return result


@atomic()
async def check_approve_content(content_data):
    """对初审内容进行终审"""
    content: Content = await get_content(content_id=content_data.content_id)
    if content is None:
        raise ContentNotFindException("该栏目内容不存在")
    if content.status != ContentStatus.check_pending.value:
        raise ContentStatusException("该内容为非待审核状态")
    now_datetime = datetime.now()
    content.status = ContentStatus.check_approve.value
    content.check_approve_datetime = now_datetime
    await content.save()
    return content


@atomic()
async def check_back_content(content_data):
    """对初审内容进行退回"""
    content: Content = await get_content(content_id=content_data.content_id)
    if content is None:
        raise ContentNotFindException("该栏目内容不存在")
    if content.status != ContentStatus.check_pending.value:
        raise ContentStatusException("该内容为非待审核状态")
    now_datetime = datetime.now()
    content.status = ContentStatus.check_back.value
    content.check_back_reason = content_data.back_reason
    content.check_back_datetime = now_datetime
    await content.save()
    return content

