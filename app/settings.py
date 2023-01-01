
import os
from functools import lru_cache
from pydantic import BaseSettings
from typing import List,Set
from fastapi.security import OAuth2PasswordBearer


base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class Settings(BaseSettings):
    ## JWT 身份验证配置
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 24 * 3600    ## Token过期时间,单位:秒
    JWT_AUTH_SCHEMA = OAuth2PasswordBearer('auth/login')
    ## 初始管理员账号密码
    AUTH_INIT_ADMIN_USERNAME: str
    AUTH_INIT_ADMIN_PASSWORD: str
    ## 数据库配置
    MYSQL_URL: str
    ## CORS 配置
    CORS_ORIGINS: List[str] = [
        'http://127.0.0.1:59999','http://127.0.0.1:59998',
    ]
    CORS_ALLOW_METHODS: List[str] = ["*"]
    CORS_ALLOW_HEADERS: List[str] = ["*"]
    
    ## 自定义配置
    MEDIA_BASE_PATH:str = os.path.join(base_dir,'media')        ## 文件上传位置

    # EXCLUDE_CONTENT_FIELD: Set[str] = {
    #     ## 不允许自定义的Content字段(ContentType的字段类型由枚举类动态构造)
    #     'id',
    #     'status',
    #     'check_back_reason',
    #     'check_back_datetime',
    #     'check_approve_datetime',
    #     'recycle_bin_datetime',
    #     'creator',
    #     'topic',
    # }    

    
    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    """缓存配置文件,这样只需要从文件中读取一次配置即可"""
    return Settings()


## Tortoise-ORM 连接配置信息
settings = get_settings()

TORTOISE_ORM_CONFIG = {
    "connections": {"mysql_connect": settings.MYSQL_URL},
    "apps": {
        "models": {
            "models": ["auth.models","subsite.models","topic.models","content.models","attachment.models","aerich.models",],
            "default_connection": "mysql_connect",
        },
    },
}
