from fastapi import FastAPI, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from tortoise.contrib.fastapi import register_tortoise
from attachment.utils import init_media_folder
from app.utils.start_end_event import connect_redis_pool
from app.settings import get_settings, TORTOISE_ORM_CONFIG
from app.router import register_app_router
from app.error_handler import register_app_error_handler

settings = get_settings()


def get_app() -> FastAPI:
    """APP配置"""
    app = FastAPI()

    # 中间件配置
    # 配置跨域资源共享(CORS)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,  # 允许跨域请求的源列表
        allow_credentials=True,  # 允许跨域请求支持 cookies，默认是 False
        allow_methods=settings.CORS_ALLOW_METHODS,
        allow_headers=settings.CORS_ALLOW_HEADERS,
    )
    # 初始化 Tortoise 连接
    register_tortoise(app, config=TORTOISE_ORM_CONFIG)

    # 注册应用错误处理器
    register_app_error_handler(app)

    # 注册应用路由
    register_app_router(app)

    # 挂载静态文件路由(用于下载文件)
    init_media_folder()
    app.mount('/media', StaticFiles(directory="media"), name='media')

    # 注册静态资源文件

    # 服务开启函数
    @app.on_event("startup")
    async def startup_event():
        # # 检测管理员数据是否已初始化
        # await detection_admin_inited()
        # 创建redis连接池
        app.state.redis = await connect_redis_pool(1)
        # subsite_topics 的数据需要用哦那个pickle 进行二进制化,所以不允许aioredis自己解码(decode_responses为False)
        app.state.subsite_topics_redis = await connect_redis_pool(2, decode_responses=False)
        app.state.captcha_redis = await connect_redis_pool(3)
        print('redis连接池创建成功')

    # 服务关闭函数
    @app.on_event("shutdown")
    async def shutdown_event():
        # 关闭redis连接池
        await app.state.redis.close()
        await app.state.subsite_topics_redis.close()
        print('redis连接池关闭成功')

    return app
