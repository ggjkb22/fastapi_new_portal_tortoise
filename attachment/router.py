## 路由与视图

import os
from uuid import uuid1
from typing import Dict,List,Optional
from pydantic import constr
from fastapi import APIRouter,Depends,UploadFile,File,Form
import aiofiles
from .utils import GenerateAttachmentDatePath
from app.settings import get_settings


attachment_router = APIRouter()

## 上传图片
@attachment_router.post('/upload-image/')
async def upload_images(*,settings=Depends(get_settings),image: UploadFile=File(...,description='图片上传'),image_name: Optional[str]=Form(default=None,description='自定义图片名')):
    """上传单个图片"""
    ## 生成当天日期的文件夹
    save_folder = GenerateAttachmentDatePath('images')()
    save_image_name_uuid1 = str(uuid1())    ## 生成 uuid1 用于重命名文件(防止重名覆盖)
    save_image_name_prefix,save_image_name_format = os.path.splitext(image.filename)     ## 分离文件的拓展名
    save_image_name = f"{save_image_name_prefix}_{save_image_name_uuid1[:8]}{save_image_name_uuid1[19:23]}{save_image_name_format}"   ## 重新生成的文件名
    save_image_path = os.path.join(save_folder,save_image_name)     ##文件名及其保存位置
    rel_save_path = '/' + str(os.path.relpath(save_image_path,settings.BASE_DIR)).replace('\\','/') ## 文件保存的相对路径
    async with aiofiles.open(save_image_path,'wb') as f:
        ## 异步读取和写入文件
        await f.write(await image.read())
        # filesize = await f.tell()
    filesize = image.file.tell()
    return {
        'filename':image.filename,
        'filesize': filesize,
        'content_type':image.content_type,
        'rel_path': rel_save_path,
    }



## 上传文件
@attachment_router.post('/upload-file/')
async def upload_files(*,file: UploadFile=File(...,description='文件上传'),file_name: Optional[str]=Form(default=None,description='自定义文件名')):
    """上传单个文件"""
    ## 生成当天日期的文件夹
    save_folder = GenerateAttachmentDatePath('files')()

    
