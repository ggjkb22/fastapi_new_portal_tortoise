## 路由与视图

from uuid import uuid1
from typing import Dict,List,Optional
from pydantic import constr
from fastapi import APIRouter,Depends,UploadFile,File,Form
import aiofiles
import filetype
from .utils import GenerateAttachmentDatePath


attachment_router = APIRouter()

## 上传图片
@attachment_router.post('/upload-image/')
async def upload_images(*,image: UploadFile=File(...,description='图片上传'),image_name: Optional[str]=Form(default=None,description='自定义图片名')):
    """上传单个图片"""
    ## 生成当天日期的文件夹
    save_folder = GenerateAttachmentDatePath('images')()
    save_image_name = 
    async with aiofiles.open()
    return {
        'filename':image.filename,
        'content_type':image.content_type,
        'guess_content_type':
    }



## 上传文件
@attachment_router.post('/upload-file/')
async def upload_files(*,file: UploadFile=File(...,description='文件上传'),file_name: Optional[str]=Form(default=None,description='自定义文件名')):
    """上传单个文件"""
    ## 生成当天日期的文件夹
    save_folder = GenerateAttachmentDatePath('files')()

    
