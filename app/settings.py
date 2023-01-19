import os
from functools import lru_cache
from pydantic import BaseSettings
from typing import List, Set
from fastapi.security import OAuth2PasswordBearer
from ipaddress import ip_address


class Settings(BaseSettings):
    # 服务IP与端口
    SERVER_HOST: str = '127.0.0.1'
    SERVER_PORT: int = 59999

    # 初始管理员账号密码
    AUTH_INIT_ADMIN_USERNAME: str
    AUTH_INIT_ADMIN_PASSWORD: str

    # 允许进行初始化服务的IP
    ALLOW_INIT_SERVER_IP = ['127.0.0.1', ]

    # 数据库配置
    # MYSQL
    MYSQL_URL: str
    # REDIS
    REDIS_HOST: str
    REDIS_PORT: int
    REDIS_PASSWORD: str
    REDIS_DB: int

    # JWT 身份验证配置
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 24 * 3600  # Token过期时间,单位:秒
    JWT_AUTH_SCHEMA = OAuth2PasswordBearer('auth/login')

    # CORS 配置
    CORS_ORIGINS: List[str] = [
        'http://127.0.0.1:59999', 'http://127.0.0.1:59998',
    ]
    CORS_ALLOW_METHODS: List[str] = ["*"]
    CORS_ALLOW_HEADERS: List[str] = ["*"]

    # 文件上传配置
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 项目根目录
    MEDIA_BASE_FOLDER_NAME = 'media'  # 文件上传文件夹名称
    MEDIA_BASE_PATH: str = os.path.join(BASE_DIR, MEDIA_BASE_FOLDER_NAME)  # 文件上传位置
    IMAGE_UPLOAD_MAXSIZE = 20 * 1024 * 1024  # 图片上传最大大小20MB(单位:字节)
    IMAGE_UPLOAD_ALLOW_FORMAT = [".gif", ".png", ".jpg", ".jpeg", ".bmp", ".webp"]  # 图片上传允许格式
    FILE_UPLOAD_MAXSIZE = 400 * 1024 * 1024  # 文件上传最大大小150MB(单位:字节)
    FILE_UPLOAD_ALLOW_FORMAT = [".rar", ".doc", ".docx", ".zip", ".7z", ".pdf", ".txt", ".swf", ".xlsx", ".xls", ".ppt",
                                ".gif", ".png", ".jpg", ".jpeg", ".bmp", ".mp4", ".flv", ".avi", ".mpg", ".wmv", ".3gp",
                                ".mov", ".asf", ".asx", ".vob", ".wmv9", ".rm", ".rmvb", ".mp3", ".wma", ".flac",
                                ".aac,", ".mmf", ".amr,", ".m4a", ".m4r", ".ogg", ".eav", ".wv", ".ofd"]

    # 分页配置
    PAGING_MAX_LIMIT: int = 2000  # 单页最大显示条数

    # EXCLUDE_CONTENT_FIELD: Set[str] = {
    #     # 不允许自定义的Content字段(ContentType的字段类型由枚举类动态构造)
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


# Tortoise-ORM 连接配置信息
settings = get_settings()

TORTOISE_ORM_CONFIG = {
    "connections": {"mysql_connect": settings.MYSQL_URL},
    "apps": {
        "models": {
            "models": ["auth.models", "subsite.models", "topic.models", "content.models", "attachment.models",
                       "aerich.models", ],
            "default_connection": "mysql_connect",
        },
    },
}
