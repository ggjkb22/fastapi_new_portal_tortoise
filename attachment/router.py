## 路由与视图

import os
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
    save_image_name_uuid1 = str(uuid1())
    save_image_name_list = image.filename.rsplit('.',maxsplit=1)
    save_image_name = f"{save_image_name_list[0]}{save_image_name_uuid1[:8]}{save_image_name_uuid1[19:23]}.{save_image_name_list[1]}"
    save_image_path = os.path.join(save_folder,save_image_name)
    async with aiofiles.open(save_image_path,'wb') as f:
        await f.write(await image.read())
    return {
        'filename':image.filename,
        'content_type':image.content_type,
    }



## 上传文件
@attachment_router.post('/upload-file/')
async def upload_files(*,file: UploadFile=File(...,description='文件上传'),file_name: Optional[str]=Form(default=None,description='自定义文件名')):
    """上传单个文件"""
    ## 生成当天日期的文件夹
    save_folder = GenerateAttachmentDatePath('files')()

    
