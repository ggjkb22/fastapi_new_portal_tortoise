from fastapi import FastAPI,Depends
from fastapi.middleware.cors import CORSMiddleware
from tortoise.contrib.fastapi import register_tortoise
from .settings import Settings,get_settings,TORTOISE_ORM_CONFIG


# settings = get_settings()

def get_app(settings: Settings=Depends(get_settings)) -> FastAPI:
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
    
    ## 注册静态资源文件
    return app
