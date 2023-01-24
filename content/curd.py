# 数据库curd逻辑

from typing import Optional
from tortoise.expressions import Q, F
from tortoise.transactions import atomic
from content.models import ContentType, Content, ContentText
from content.schemas import ContentTypeCreate, ContentCreate, ContentTypeDelete, ContentTypeModify, \
    AllContentTypeResponse
from auth.models import Permission, User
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
    content_type = await ContentType.create(creator=creator, name=content_type_create_data.name)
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


# CURD
# 查
async def get_content(content_id: Optional[int] = None) -> Optional[Content]:
    """获取单个内容信息"""
    if content_id is None:
        raise ContentNotFindException('未提供查询参数')
    db_query = await Content.get_or_none(id=content_id)
    return db_query


async def get_subsite_contents_for_content_type():
    """获取内容类型对应的某个子站下的内容"""
    pass


# 增
@atomic()
async def create_content(creator: User, content_create_data: ContentCreate, status):
    """创建内容"""
    # 检查Topic是否已存在
    topic = await topic_curd.get_topic(topic_id=content_create_data.topic_id)
    if topic is None:
        raise topic_curd.TopicNotFindException('该子站栏目不存在')
    # 初始化content
    attachment_images = list(content_create_data.attachment_images) if isinstance(content_create_data.attachment_images,
                                                                                  set) else None
    attachment_files = list(content_create_data.attachment_files) if isinstance(content_create_data.attachment_files,
                                                                                set) else None
    content = await Content.create(creator=creator, title=content_create_data.title,
                                   status=status, is_top=content_create_data.is_top,
                                   is_top_datetime=content_create_data.is_top_datetime,
                                   sort_datetime=content_create_data.sort_datetime,
                                   custom_template=content_create_data.custom_template,
                                   authors=list(content_create_data.authors),
                                   attachment_images=attachment_images, attachment_files=attachment_files,
                                   topic=topic)
    # 检查content_type是否已存在
    content_type_id_list = [f"Q(id={content_type_id})" for content_type_id in content_create_data.content_types]
    if content_type_id_list:
        content_type_id_list_str = ' | '.join(content_type_id_list)
        content_types = await ContentType.filter(eval(content_type_id_list_str)).all()
        for content_type in content_types:
            await content.content_types.add(content_type)
    content_text = await ContentText.create(text=content_create_data.content_text, content=content)
    result = {
        'id': content.id,
        'title': content.title,
        'status': content.status,
        'is_top': content.is_top,
        'is_top_datetime': content.is_top_datetime,
        'sort_datetime': content.sort_datetime,
        'custom_template': content.custom_template,
        'authors': content_create_data.authors,
        'attachment_images': content_create_data.attachment_images,
        'attachment_files': content_create_data.attachment_files,
        'topic_id': topic.id,
        'content_types': content_types,
        'content_text': content_text.text,
        'create_datetime': content.create_datetime,
        'modify_datetime': content.modify_datetime,
    }
    return result

# 删


# 改
