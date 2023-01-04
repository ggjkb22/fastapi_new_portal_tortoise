from fastapi import FastAPI,Depends
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from tortoise.contrib.fastapi import register_tortoise
from auth.router import auth_router
from subsite.router import subsite_router
from topic.router import topic_router
from content.router import content_router
from attachment.router import attachment_router
from attachment.utils import init_media_folder
from .utils.start_end_event import detection_admin_inited,connect_redis_pool
from .settings import get_settings,TORTOISE_ORM_CONFIG


settings = get_settings()


def get_app() -> FastAPI:
    """APP配置"""
    app = FastAPI()

    ## 中间件配置
    ## 配置跨域资源共享(CORS)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,      ## 允许跨域请求的源列表
        allow_credentials=True,     ## 允许跨域请求支持 cookies，默认是 False
        allow_methods=settings.CORS_ALLOW_METHODS,
        allow_headers=settings.CORS_ALLOW_HEADERS,
    )
    ## 初始化 Tortoise 连接
    register_tortoise(app, config=TORTOISE_ORM_CONFIG)

    ## 注册应用路由
    app.include_router(auth_router,prefix='/auth',tags=['用户认证相关'])
    app.include_router(subsite_router,prefix='/subsite',tags=['子站相关'])
    app.include_router(topic_router,prefix='/topic',tags=['子站栏目相关'])
    app.include_router(content_router,prefix='/content',tags=['内容相关'])
    app.include_router(attachment_router,prefix='/attachment',tags=['附件上传相关'])
    ## 挂载静态文件路由
    init_media_folder()
    app.mount('/media',StaticFiles(directory="media"),name='media')
    
    ## 注册静态资源文件
    
    ## 服务开启函数
    @app.on_event("startup")
    async def startup_event():
        ## 检测管理员数据是否已初始化
        await detection_admin_inited()
        ## 创建redis连接池
        app.state.redis = await connect_redis_pool()
        print('redis连接池创建成功')
        
    ## 服务关闭函数
    @app.on_event("shutdown")
    async def shutdown_event():
        ## 关闭redis连接池
        await app.state.redis.close()
        print('redis连接池关闭成功')
        
    return app
