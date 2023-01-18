from fastapi import Request,  Depends, HTTPException, status
from auth.router import auth_router
from subsite.router import subsite_router
from topic.router import topic_router
from content.router import content_router
from attachment.router import attachment_router
from app.utils.start_end_event import detection_admin_inited
from app.settings import get_settings


def register_app_router(app):
    """注册应用路由"""
    app.include_router(auth_router, prefix='/auth', tags=['用户认证相关'])
    app.include_router(subsite_router, prefix='/subsite', tags=['子站相关'])
    app.include_router(topic_router, prefix='/topic', tags=['子站栏目相关'])
    app.include_router(content_router, prefix='/content', tags=['内容相关'])
    app.include_router(attachment_router, prefix='/attachment', tags=['附件上传相关'])

    @app.get('/init-server/', summary='初始化服务', tags=['初始化服务相关'])
    async def init_server(request: Request, settings=Depends(get_settings)):
        """初始化服务"""
        if request.client.host in settings.ALLOW_INIT_SERVER_IP:
            init_res = await detection_admin_inited(request.app)
            return init_res
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='当前ip无权进行服务初始化')
