from fastapi import Request,status
from fastapi.responses import JSONResponse 
from tortoise.exceptions import IntegrityError
from auth.curd import user as user_curd
from auth.curd import group as group_curd
from subsite import curd as subsite_curd
from topic import curd as topic_curd


def register_app_error_handler(app):
    """注册应用的异常处理器"""
    # 数据库数据关联异常
    # @app.exception_handler(IntegrityError)
    # async def integrity_exception_handler(request: Request, exc: IntegrityError):
    #     """处理用户未找到异常"""
    #     return JSONResponse(
    #         status_code=status.HTTP_400_BAD_REQUEST,
    #         content={"detail": "存在数据关联,无法删除该数据"},
    #     )

    # 用户异常
    @app.exception_handler(user_curd.UserNotFindException)
    async def usernotfind_exception_handler(request: Request, exc: user_curd.UserNotFindException):
        """处理用户未找到异常"""
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": str(exc)},
        )
    
    @app.exception_handler(user_curd.UserExistException)
    async def userexisted_exception_handler(request: Request, exc: user_curd.UserExistException):
        """处理用户已存在异常"""
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": str(exc)},
        )
    
    # 用户组异常
    @app.exception_handler(group_curd.GroupNotFindException)
    async def groupnotfind_exception_handler(request: Request, exc: group_curd.GroupNotFindException):
        """处理用户组未找到异常"""
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": str(exc)},
        )
    
    @app.exception_handler(group_curd.GroupExistException)
    async def groupexisted_exception_handler(request: Request, exc: group_curd.GroupExistException):
        """处理用户组已存在异常"""
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": str(exc)},
        )

    # 子站异常
    @app.exception_handler(subsite_curd.SubSiteNotFindException)
    async def subsitenotfind_exception_handler(request: Request, exc: subsite_curd.SubSiteNotFindException):
        """处理子站未找到异常"""
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": str(exc)},
        )

    @app.exception_handler(subsite_curd.SubSiteExistException)
    async def subsiteexisted_exception_handler(request: Request, exc: subsite_curd.SubSiteExistException):
        """处理子站已存在异常"""
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": str(exc)},
        )
    
    # 子站栏目异常
    @app.exception_handler(topic_curd.TopicNotFindException)
    async def topicnotfind_exception_handler(request: Request, exc: topic_curd.TopicNotFindException):
        """处理子站栏目未找到异常"""
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": str(exc)},
        )

    @app.exception_handler(topic_curd.TopicExistException)
    async def topicexisted_exception_handler(request: Request, exc: topic_curd.TopicExistException):
        """处理子站栏目已存在异常"""
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": str(exc)},
        )

    # 内容类型异常

    # 内容异常

    # 上传图片异常

    # 上传附件异常