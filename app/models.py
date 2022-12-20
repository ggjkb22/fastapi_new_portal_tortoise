## 数据模型
## 一般是用于继承

from datetime import timedelta
from tortoise import fields,models


class AbstractPKModel(models.Model):
    """
    用于继承的主键抽象类
        1.当表里所有属性都没设置pk时,默认生成一个IntField类型 id 的主键
    """
    # 
    id = fields.IntField(pk=True)

    class Meta:
        # 抽象模型，不生成表
        abstract = True
        

class MixinTimeFiled:
    """
    用于继承时间的 MixIn
        1.创建时间与修改时间
        2.Tortoise的auto_now与auto_now_add参数,插入的是UTC时间
    """
    create_datetime = fields.DatetimeField(auto_now_add=True,description='创建时间')
    modify_datetime = fields.DatetimeField(auto_now=True,description='修改时间')
    
    
class MixinViewCountFiled:
    """
    用于继承访问量字段的 MixIn
        1.通过中间件写入redis,再定期写入该数据库字段
    """
    views_total = fields.IntField(default=0,description='总访问量')
    views_month = fields.IntField(default=0,description='月访问量')
    views_week = fields.IntField(default=0,description='周访问量')
    views_today = fields.IntField(default=0,description='当日访问量')  