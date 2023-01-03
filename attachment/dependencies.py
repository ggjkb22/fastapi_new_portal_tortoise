## 依赖项
import os
import aiofiles
from uuid import uuid1
from typing import Dict,Optional
from fastapi import Depends,HTTPException,status,UploadFile,File,Form
from app.settings import get_settings
from auth.login.dependencies import get_current_user
from auth.models import User
from . import curd
from .schemas import AttachmentImageCreate,AttachmentFileCreate,UploadError
from .utils import GenerateAttachmentDatePath
from .models import AttachmentFile,AttachmentImage



## 图片上传
async def upload_image_depends(*,current_user: User=Depends(get_current_user),settings=Depends(get_settings),image: UploadFile=File(...,description='图片上传'),image_name: Optional[str]=Form(default=None,description='自定义图片名')):
    """上传单个图片依赖项"""
    save_folder = GenerateAttachmentDatePath('images')()        ## 生成当天日期的文件夹
    save_image_name_uuid1 = str(uuid1())                        ## 生成 uuid1 用于重命名文件(防止重名覆盖)
    save_image_name_prefix,save_image_name_format = os.path.splitext(image.filename)     ## 分离文件的拓展名
    save_image_name = f"{save_image_name_prefix}_{save_image_name_uuid1[:8]}{save_image_name_uuid1[19:23]}{save_image_name_format}"   ## 重新生成的文件名
    save_image_path = os.path.join(save_folder,save_image_name)     ##文件名及其保存位置
    image_content = await image.read()                   ## 先异步接受文件,然后才能进行计算大小等操作
    filesize = len(image_content)                        ## 文件大小,单位字节
    rel_save_path = '/' + str(os.path.relpath(save_image_path,settings.BASE_DIR)).replace('\\','/') ## 文件保存的相对路径
    ## 使用 pydantic 数据模型来验证文件的各个参数是否符合要求
    try:
        attachment_image_create = AttachmentImageCreate(name=image_name,file_format=save_image_name_format,filesize=filesize,path=rel_save_path)
    except UploadError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=e.message_)
    ## 将文件信息写入数据库
    attachment_image = await curd.create_attachment_image(uploader=current_user,attachment_image_create=attachment_image_create)
    async with aiofiles.open(save_image_path,'wb') as f:
        ## 异步读取和写入文件
        await f.write(image_content)
    return_info = attachment_image_create.dict().update({"id":attachment_image.id,'create_datetime':attachment_image.create_datetime,'modify_datetime':attachment_image.modify_datetime})
    return return_info


## 文件上传
async def upload_file_depends(*,current_user: User=Depends(get_current_user),settings=Depends(get_settings),file: UploadFile=File(...,description='文件上传'),file_name: Optional[str]=Form(default=None,description='自定义文件名')):
    """上传单个文件依赖项"""
    save_folder = GenerateAttachmentDatePath('files')()         ## 生成当天日期的文件夹
    save_file_name_uuid1 = str(uuid1())                        ## 生成 uuid1 用于重命名文件(防止重名覆盖)
    save_file_name_prefix,save_file_name_format = os.path.splitext(file.filename)     ## 分离文件的拓展名
    save_file_name = f"{save_file_name_prefix}_{save_file_name_uuid1[:8]}{save_file_name_uuid1[19:23]}{save_file_name_format}"   ## 重新生成的文件名
    save_file_path = os.path.join(save_folder,save_file_name)     ##文件名及其保存位置
    file_content = await file.read()                   ## 先异步接受文件,然后才能进行计算大小等操作
    filesize = len(file_content)                       ## 文件大小,单位字节
    rel_save_path = '/' + str(os.path.relpath(save_file_path,settings.BASE_DIR)).replace('\\','/') ## 文件保存的相对路径
    ## 使用 pydantic 数据模型来验证文件的各个参数是否符合要求
    try:
        attachment_file_create = AttachmentFileCreate(name=file_name,file_format=save_file_name_format,filesize=filesize,path=rel_save_path)
    except UploadError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=e.message_)
    ## 将文件信息写入数据库
    attachment_file = await curd.create_attachment_file(uploader=current_user,attachment_file_create=attachment_file_create)
    async with aiofiles.open(save_file_path,'wb') as f:
        ## 异步读取和写入文件
        await f.write(file_content)
    return_info = attachment_file_create.dict()
    return_info.update({"id":attachment_file.id,'create_datetime':attachment_file.create_datetime,'modify_datetime':attachment_file.modify_datetime})
    return return_info
