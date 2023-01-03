## 数据库curd逻辑

from typing import Optional
from tortoise.expressions import Q,F
from tortoise.transactions import atomic
from .models import ContentType,Content,ContentText
from .schemas import ContentTypeCreate,ContentCreate
from auth.models import Permission,User
from topic import curd as topic_curd
from subsite import curd as subsite_curd


## curd 逻辑功能封装
## 内容类型
## 异常类
class ContentTypeNotFindException(Exception):
    """未找到内容类型的异常类"""
    pass

class ContentTypeExistException(Exception):
    """内容类型已存在的异常类"""
    pass

## CURD
async def get_content_type(content_type_id:Optional[int]=None,content_type_name:Optional[str]=None):
    """获取单个内容类型信息"""
    if content_type_id is None and content_type_name is None:
        raise ContentTypeNotFindException('未提供查询参数')
    db_query = await ContentType.get_or_none(Q(id=content_type_id) | Q(name=content_type_name))
    return db_query


@atomic()
async def create_content_type(creator:User,content_type_create_data:ContentTypeCreate):
    """创建内容类型"""
    ## 检查ContentType是否已存在
    if await get_content_type(content_type_name=content_type_create_data.name):
        raise ContentTypeExistException("该内容类型的名称已存在")
    content_type = await ContentType.create(creator=creator,name=content_type_create_data.name)
    return content_type


## 内容
## 异常类
class ContentNotFindException(Exception):
    """未找到内容的异常类"""
    pass

class ContentExistException(Exception):
    """内容已存在的异常类"""
    pass

## CURD
async def get_content(content_id:Optional[int]=None):
    """获取单个内容信息"""
    if content_id is None:
        raise ContentNotFindException('未提供查询参数')
    db_query = await Content.get_or_none(id=content_id)
    return db_query


@atomic()
async def create_content(creator:User,content_create_data:ContentCreate):
    """创建内容"""
    ## 检查Topic是否已存在
    topic = await topic_curd.get_topic(topic_id=content_create_data.topic)
    if topic is None:
        raise topic_curd.TopicNotFindException('该子站栏目不存在')
    ## 初始化content
    attachment_images = list(content_create_data.attachment_images) if isinstance(content_create_data.attachment_images,set) else None
    attachment_files = list(content_create_data.attachment_files) if isinstance(content_create_data.attachment_files,set) else None
    content = Content(creator=creator,title=content_create_data.title,
                    status=content_create_data.status,is_top=content_create_data.is_top,
                    is_top_datetime=content_create_data.is_top_datetime,sort_datetime=content_create_data.sort_datetime,
                    custom_template=content_create_data.custom_template,authors=list(content_create_data.authors),
                    attachment_images=attachment_images,attachment_files=attachment_files,
                    topic=topic)
    ## 检查content_type是否已存在
    content_type_id_list = [f"Q(id={content_type_id})" for content_type_id in content_create_data.content_types]
    if content_type_id_list:
        content_type_id_list_str = ' | '.join(content_type_id_list)
        content_types = await ContentType.filter(eval(content_type_id_list_str)).all()
        for content_type in content_types:
            content.content_types.add(content_type)
    await content.save()
    content_text = await ContentText.create(text=content_create_data.content_text,content=content)
    return {
        'id':content.id,
        'title': content.title,
        'status': content.status,
        'is_top': content.is_top,
        'is_top_datetime': content.is_top_datetime,
        'sort_datetime': content.sort_datetime,
        'custom_template': content.custom_template,
        'authors': content.authors,
        'attachment_images': content.attachment_images,
        'attachment_files': content.attachment_files,
        'topic': content.topic.id,
        'content_types': content_create_data.content_types,
        'content_text': content_text.text,
        'create_datetime': content.create_datetime,
        'modify_datetime': content.modify_datetime,
    }



# ## 内容模型
# ## 异常类
# class ContentModelNotFindException(Exception):
#     """未找到内容模型的异常类"""
#     pass

# class ContentModelExistException(Exception):
#     """内容模型已存在的异常类"""
#     pass

# ## CURD
# async def get_content_model(content_model_id:Optional[int]=None,content_model_name:Optional[str]=None):
#     """获取单个内容模型信息"""
#     if content_model_id is None and content_model_name is None:
#         raise ContentModelNotFindException('未提供查询参数')
#     db_query = await ConetntModel.get_or_none(Q(id=content_model_id) | Q(name=content_model_name))
#     return db_query


# @atomic()
# async def create_content_model(creator:User,content_model_create_data:ContentModelCreate):
#     """创建内容模型"""
#     ## 检查ContentModel是否已存在
#     if await get_content_model(content_model_name=content_model_create_data.name):
#         raise ContentModelExistException("该内容模型的名称已存在")
#     content_model = await ConetntModel.create(creator=creator,name=content_model_create_data.name)
#     for field,label in content_model_create_data.fields:
#         await ConetntModelField.create(field=field,label=label,model=content_model)
#     return {
#         'id':content_model.id,
#         'name':content_model.name,
#         'fields':content_model_create_data.fields,
#         'create_datetime': content_model.create_datetime,
#         'modify_datetime': content_model.modify_datetime,
#     }
