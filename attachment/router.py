# 路由与视图
from typing import Dict, List, Optional
from fastapi import APIRouter, Depends, UploadFile, Form, File
from .schemas import AttachmentFileResponse, AttachmentImageResponse
from .dependencies import upload_image_depends, upload_file_depends

attachment_router = APIRouter()


# 上传图片
@attachment_router.post('/upload-image/', summary='上传单个图片', response_model=AttachmentImageResponse)
async def upload_image(upload_image_info: AttachmentImageResponse = Depends(upload_image_depends)):
    """上传单个图片"""
    return upload_image_info


# 上传文件
@attachment_router.post('/upload-file/', summary='上传单个文件', response_model=AttachmentFileResponse)
async def upload_file(upload_file_info: AttachmentImageResponse = Depends(upload_file_depends)):
    """上传单个文件"""
    return upload_file_info
