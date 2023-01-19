# 数据库curd逻辑

from typing import Optional
from tortoise.expressions import Q, F
from tortoise.transactions import atomic
from .models import Topic, TopicText
from topic.schemas import TopicCreate, TopicResponse
from auth.models import Permission, User
from subsite import curd as subsite_curd


# curd 逻辑功能封装
# 子站栏目
# 异常类
class TopicNotFindException(Exception):
    """未找到子站栏目的异常类"""
    pass


class TopicExistException(Exception):
    """子站栏目已存在的异常类"""
    pass


# CURD
# 查
async def get_topic(topic_id: Optional[int] = None, topic_title: Optional[str] = None,
                    topic_prefix_path: Optional[str] = None):
    """获取单个子站栏目信息"""
    if topic_id:
        db_query = await Topic.get_or_none(id=topic_id)
    elif topic_title:
        db_query = await Topic.get_or_none(title=topic_title)
    elif topic_prefix_path:
        db_query = await Topic.get_or_none(prefix_path=topic_prefix_path)
    else:
        raise TopicNotFindException('未提供查询参数')
    return db_query


# 增
@atomic()
async def create_topic(creator: User, topic_create_data: TopicCreate):
    """创建子站栏目"""
    # 检查Topic是否已存在
    if await get_topic(topic_prefix_path=topic_create_data.prefix_path):
        raise TopicExistException("该子站栏目的路径前缀已存在")
    elif await get_topic(topic_title=topic_create_data.title):
        raise TopicExistException("该子站栏目的名称已存在")
    # 检查Subsite是否已存在
    subsite = await subsite_curd.get_subsite(subsite_id=topic_create_data.subsite_id)
    if subsite is None:
        raise subsite_curd.SubSiteNotFindException('该子站不存在')
    # 检查parent_topic是否存在
    if topic_create_data.parent_topic is None:
        parent_topic = None
    else:
        parent_topic = await get_topic(topic_id=topic_create_data.parent_topic)
        if parent_topic is None:
            raise TopicNotFindException('该父栏目不存在')
    parent_topic_id = None if parent_topic is None else parent_topic.id  # 用于最后返回父栏目ID
    topic = await Topic.create(title=topic_create_data.title,
                               prefix_path=topic_create_data.prefix_path,
                               has_text=topic_create_data.has_text,
                               custom_template=topic_create_data.custom_template,
                               parent_topic=parent_topic,
                               subsite=subsite, creator=creator)
    # 用于最后返回栏目内容
    if topic.has_text:
        topic_text = await TopicText.create(text=topic_create_data.topic_text, topic=topic)
        topic_text = topic_text.text
    else:
        topic_text = None
    # 创建子站栏目对应的权限
    await Permission.create(name=f'{subsite.name}_{topic.title}_子站栏目权限',
                            code_name=f'{subsite.prefix_path}_{topic.prefix_path}_permission', site=subsite,
                            topic=topic)
    result = {
        'id': topic.id,
        'title': topic.title,
        'prefix_path': topic.prefix_path,
        'has_text': topic.has_text,
        'custom_template': topic.custom_template,
        'parent_topic': parent_topic_id,
        'subsite_id': topic.subsite.id,
        'topic_text': topic_text,
        'create_datetime': topic.create_datetime,
        'modify_datetime': topic.modify_datetime,
    }
    create_res = TopicResponse.parse_obj(result)
    return create_res


# 删
async def delete_topic(topic_id: int, redis):
    """删除子站栏目"""
    topic: Topic = await get_topic(topic_id=topic_id)
    if topic is None:
        raise TopicNotFindException("该子站栏目不存在")
    await topic.delete()
    # 图方便,直接把权限的缓存全清了
    await redis.flushdb()
    return True


# 改