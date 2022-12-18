"""
子站栏目内容的数据库模型
    ** 内容模型数据库模型(content_model)
        1. 栏目的内容字段有很多,所以需要使用模型构造表单来筛选出需要的内容字段
        2. 模型用于匹配栏目使用的内容字段,用于动态创建表单

    ** 内容数据库模型(content)
        1. 栏目内容的数据库模型中设置尽可能多的字段,供栏目content_model定制

    ** 内容类型数据库模型(content_type)
        1.指明内容的类型(图文、焦点等),供前端进行特殊内容的显示
"""

from tortoise import fields
from app.models import AbstractPKModel,MixinTimeFiled


class Content(AbstractPKModel,MixinTimeFiled):
    """
    内容数据库模型
        **内容审核状态及信息
            1. is_deleted 表示是否删除(软删除),标记删除的content会放进回收站并定期删除
            2. 如果是置顶信息,则放在

        **内容访问数量

        **内容文本
            1. 内容文本大多含有大量内容,虽然也可以使用ORM的only、defer等方法按需加载
            2. 但为了保证不影响速度,还是将其单独分出来

        **内容拓展信息
            1. 内容的字段较多,为了加快前端的渲染,我们通过分表将不需要在后台第一个页面显示的数据单独分出去
    """
    pass