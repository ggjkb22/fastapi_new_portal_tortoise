# 数据库curd逻辑
import pickle
from typing import Optional, List, Dict
from tortoise.expressions import Q, F
from tortoise.transactions import atomic
from topic.models import Topic, TopicText
from topic.schemas import TopicCreate, TopicResponse, TopicModify, SubSiteTopicsResponse
from subsite import curd as subsite_curd
from subsite.models import Site
from auth.models import Permission, User
from auth.curd import permission as permission_curd


# curd 逻辑功能封装
# 子站栏目
# 异常类
class TopicNotFindException(Exception):
    """未找到子站栏目的异常类"""
    pass


class TopicExistException(Exception):
    """子站栏目已存在的异常类"""
    pass


# 将获取到的子站所属的所有子站栏目放进 redis 以加快读取速度
class SubsiteTopicsRedis:
    """将获取到的子站所属的所有子站栏目放进 redis 以加快读取速度"""
    def __init__(self, app, subsite_prefix_path):
        """初始化一些数据"""
        self.topics_hash_name = subsite_prefix_path + '_all_topics'
        self.redis = app.state.subsite_topics_redis

    async def save(self, topics_dict) -> bool:
        """将权限数据存入redis"""
        topics_dict = pickle.dumps(topics_dict)
        await self.redis.set(self.topics_hash_name,topics_dict)
        return True

    async def load(self) -> Dict:
        """从redis中读取子站的所有栏目数据"""
        tmp_topics = await self.redis.get(self.topics_hash_name)
        # 如果取回的dict的total_count的值为None,说明redis中没有这个子站的栏目数据
        if tmp_topics is None:
            return None
        # 如果total_count不为None,返回redis中的子站的栏目数据
        tmp_topics = pickle.loads(tmp_topics)
        return tmp_topics

    async def clear(self) -> bool:
        """从redis中删除子站的所有栏目数据"""
        await self.redis.delete(self.topics_hash_name)
        return True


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


async def get_topic_info(topic_id: Optional[int] = None, topic_prefix_path: Optional[str] = None):
    """查看单个子站栏目信息"""
    topic = await get_topic(topic_id=topic_id, topic_prefix_path=topic_prefix_path)
    if topic is None:
        raise TopicNotFindException("该子站栏目不存在")
    topic_text: TopicText = await topic.topic_text.first()
    topic_subsite = await topic.subsite.first()
    topic_parent = await topic.parent_topic.first()
    if topic_parent:
        topic_parent_id = topic_parent.id
    else:
        topic_parent_id = None
    result = {
        'id': topic.id,
        'title': topic.title,
        'prefix_path': topic.prefix_path,
        'has_text': topic.has_text,
        'custom_template': topic.custom_template,
        'parent_topic': topic_parent_id,
        'subsite_id': topic_subsite.id,
        'topic_text': topic_text.text,
        'create_datetime': topic.create_datetime,
        'modify_datetime': topic.modify_datetime,
    }
    return result


async def direct_subsite_all_topics(topics_list: List[Topic], tree_list: List):
    """
    递归出子站的所有子站栏目,并按等级和顺序返回dict
    :params topics_list: 子站栏目列表
    :params tree_list: 树列表结构
    """
    for topic in topics_list:
        tmp_dict = {'id': topic.id, 'title': topic.title,
                    'prefix_path':topic.prefix_path}
        tmp_topic_subtopics = await topic.subtopics
        if not tmp_topic_subtopics:
            tmp_dict['subtopics'] = None
            tree_list.append(tmp_dict)
        else:
            tmp_dict['subtopics'] = []
            tree_list.append(tmp_dict)
            await direct_subsite_all_topics(tmp_topic_subtopics, tmp_dict['subtopics'])
        

async def get_subsite_topics(*, subsite_id: Optional[int] = None, subsite_prefix_path: Optional[str] = None, app, update_redis: bool = False) -> SubSiteTopicsResponse:
    """获取某个子站下的所有子站栏目,并按父子顺序排列"""
    # 初始树列表结构
    result = []
    # 获取子站数据库实例
    subsite: Site = await subsite_curd.get_subsite_info(subsite_id=subsite_id,subsite_prefix_path=subsite_prefix_path)
    subsite_topics_redis = SubsiteTopicsRedis(app=app, subsite_prefix_path=subsite.prefix_path)
    # 从redis中取
    if not update_redis:
        subsite_topic_results_dict = await subsite_topics_redis.load()
        if not subsite_topic_results_dict is None:
            # 如果redis有权限数据则直接返回结果
            subsite_topic_results = SubSiteTopicsResponse.parse_obj(subsite_topic_results_dict)
            return subsite_topic_results
    # 从数据库中取
    # 获取子站的第一级别菜单
    subsite_topics_count = await subsite.topics.all().count()
    subsite_topics_no_parent = await subsite.topics.filter(parent_topic=None).all()
    await direct_subsite_all_topics(subsite_topics_no_parent, result)
    subsite_topic_results_dict = {'total_count':subsite_topics_count, 'topics': result}
    if update_redis:
        await subsite_topics_redis.clear()
    await subsite_topics_redis.save(subsite_topic_results_dict)
    subsite_topic_results = SubSiteTopicsResponse.parse_obj(subsite_topic_results_dict)
    return subsite_topic_results


# 增
@atomic()
async def create_topic(*, creator: User, topic_create_data: TopicCreate, app):
    """创建子站栏目"""
    # 检查Subsite是否已存在
    subsite = await subsite_curd.get_subsite(subsite_id=topic_create_data.subsite_id)
    if subsite is None:
        raise subsite_curd.SubSiteNotFindException('该子站不存在')
    # 自动更新子站栏目的prefix_path
    topic_prefix_path = f"{subsite.prefix_path}-{topic_create_data.prefix_path}"
    # 检查Topic是否已存在
    if await get_topic(topic_prefix_path=topic_prefix_path):
        raise TopicExistException("该子站栏目的路径前缀已存在")
    # 检查parent_topic是否存在
    if topic_create_data.parent_topic is None:
        parent_topic = None
    else:
        parent_topic = await get_topic(topic_id=topic_create_data.parent_topic)
        if parent_topic is None:
            raise TopicNotFindException('该父栏目不存在')
    parent_topic_id = None if parent_topic is None else parent_topic.id  # 用于最后返回父栏目ID
    topic = await Topic.create(title=topic_create_data.title,
                               prefix_path=topic_prefix_path,
                               has_text=topic_create_data.has_text,
                               custom_template=topic_create_data.custom_template,
                               parent_topic=parent_topic,
                               subsite=subsite, creator=creator)
    # 用于最后返回栏目内容
    topic_text_obj = TopicText(topic=topic)
    if topic.has_text:
        # 如果子站栏目有内容,则更新TopicText实例的text
        topic_text = topic_create_data.topic_text
    else:
        topic_text = None
    topic_text_obj.text = topic_text
    await topic_text_obj.save()
    # 创建子站栏目对应的权限
    await Permission.create(name=f'{subsite.name}_{topic.title}_子站栏目权限',
                            code_name=f'{subsite.prefix_path}_{topic_prefix_path}_permission', site=subsite,
                            topic=topic)
    result = {
        'id': topic.id,
        'title': topic.title,
        'prefix_path': topic.prefix_path,
        'has_text': topic.has_text,
        'custom_template': topic.custom_template,
        'parent_topic': parent_topic_id,
        'subsite_id': subsite.id,
        'topic_text': topic_text,
        'create_datetime': topic.create_datetime,
        'modify_datetime': topic.modify_datetime,
    }
    create_res = TopicResponse.parse_obj(result)
    # 清空对应子站的redis栏目缓存记录
    subsite_redis = SubsiteTopicsRedis(app=app, subsite_prefix_path=subsite.prefix_path)
    await subsite_redis.clear()
    return create_res


# 删
@atomic()
async def delete_topic(*, topic_id: int, redis, app):
    """删除子站栏目"""
    topic: Topic = await get_topic(topic_id=topic_id)
    if topic is None:
        raise TopicNotFindException("该子站栏目不存在")
    await topic.delete()
    # 图方便,直接把权限的redis缓存全清了
    await redis.flushdb()
    # 清理对应子站的栏目redis缓存
    subsite = await topic.subsite.first()
    subsite_redis = SubsiteTopicsRedis(app=app, subsite_prefix_path=subsite.prefix_path)
    await subsite_redis.clear()
    return True


# 改
@atomic()
async def modify_topic(*, topic_modify_data: TopicModify, redis, app):
    """
    修改子站栏目
        1.最后要清空一下redis的权限缓存
    """
    # 查找站点数据库对象
    topic: Topic = await get_topic(topic_id=topic_modify_data.topic_id)
    if topic is None:
        raise TopicNotFindException("该子站栏目不存在")
    original_topic_prefix_path = topic.prefix_path
    original_topic_title = topic.title
    # 组合出新的topic路径前缀
    subsite = await topic.subsite.first()
    now_topic_prefix_path = f"{subsite.prefix_path}-{topic_modify_data.prefix_path}"
    if original_topic_prefix_path != now_topic_prefix_path and await get_topic(
            topic_prefix_path=now_topic_prefix_path):
        raise TopicExistException("该子站栏目的路径前缀已存在")
    elif original_topic_title != topic_modify_data.title and await get_topic(topic_title=topic_modify_data.title):
        raise TopicExistException("该子站栏目的名称已存在")
    # 修改子站栏目信息
    topic_modify_dict = topic_modify_data.dict(exclude={'topic_id', 'topic_text'})
    topic_modify_dict.update({'prefix_path':now_topic_prefix_path})
    topic.update_from_dict(topic_modify_dict)
    await topic.save()
    # 用于最后返回栏目内容
    topic_text_obj: TopicText = await topic.topic_text.first()
    if topic_modify_data.has_text:
        topic_text = topic_modify_data.topic_text
    else:
        topic_text = None
    topic_text_obj.text = topic_text
    await topic_text_obj.save()
    # 修改站点相关的权限名称
    await permission_curd.modify_permission_topic_prefix_path(topic, original_topic_prefix_path,
                                                            original_topic_title)
    # 图方便,直接把权限的redis缓存全清了
    await redis.flushdb()
    # 清理对应子站的栏目redis缓存
    subsite = await topic.subsite.first()
    subsite_redis = SubsiteTopicsRedis(app=app, subsite_prefix_path=subsite.prefix_path)
    await subsite_redis.clear()
    result = {
        'id': topic.id,
        'title': topic.title,
        'prefix_path': topic.prefix_path,
        'has_text': topic.has_text,
        'custom_template': topic.custom_template,
        'parent_topic': topic.parent_topic,
        'subsite_id': subsite.id,
        'topic_text': topic_text,
        'create_datetime': topic.create_datetime,
        'modify_datetime': topic.modify_datetime,
    }
    return result

