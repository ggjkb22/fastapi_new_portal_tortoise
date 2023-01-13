from fastapi import Request
from auth.router import auth_router
from subsite.router import subsite_router
from topic.router import topic_router
from content.router import content_router
from attachment.router import attachment_router
from app.utils.start_end_event import detection_admin_inited


def register_app_router(app):
    """注册应用路由"""
    app.include_router(auth_router, prefix='/auth', tags=['用户认证相关'])
    app.include_router(subsite_router, prefix='/subsite', tags=['子站相关'])
    app.include_router(topic_router, prefix='/topic', tags=['子站栏目相关'])
    app.include_router(content_router, prefix='/content', tags=['内容相关'])
    app.include_router(attachment_router, prefix='/attachment', tags=['附件上传相关'])

    @app.get('/init-server/', summary='初始化服务', tags=['初始化服务相关'])
    async def init_server(request: Request):
        """初始化服务"""
        init_res = await detection_admin_inited(request.app)
        return init_res
