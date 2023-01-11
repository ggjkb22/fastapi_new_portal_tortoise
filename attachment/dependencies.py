# 依赖项
import os
import time
from typing import Dict, Optional
from fastapi import Depends, HTTPException, status, UploadFile, File, Form, BackgroundTasks
from app.settings import get_settings
from auth.login.dependencies import get_current_user
from auth.models import User
from auth.dependencies import general_permission_verify_depends
from . import curd
from .schemas import AttachmentImageCreate, AttachmentFileCreate, UploadError
from .utils import GenerateAttachmentDatePath, async_save_file


# 图片上传
async def upload_image_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                               settings=Depends(get_settings),
                               background_tasks: BackgroundTasks,
                               image: UploadFile = File(..., description='图片上传'),
                               image_name: Optional[str] = Form(default=None, description='自定义图片名')):
    """上传单个图片依赖项"""
    request, current_user = general_permission_verify
    save_folder = GenerateAttachmentDatePath('images')()  # 生成当天日期的文件夹
    # save_image_name_uuid1 = str(uuid1())  # 生成 uuid1 用于重命名文件(防止重名覆盖)
    save_image_name_timestamp = int(time.time() * 1000)  # 生成 13 位时间戳用于重命名文件(防止重名覆盖)
    save_image_name_prefix, save_image_name_format = os.path.splitext(image.filename)  # 分离文件的拓展名
    save_image_name = f"{save_image_name_prefix}_{save_image_name_timestamp}{save_image_name_format}"  # 重新生成的文件名
    save_image_path = os.path.join(save_folder, save_image_name)  # 文件名及其保存位置
    image_content = await image.read()  # 先异步接受文件,然后才能进行计算大小等操作
    filesize = len(image_content)  # 文件大小,单位字节
    rel_save_path = '/' + str(os.path.relpath(save_image_path, settings.BASE_DIR)).replace('\\', '/')  # 文件保存的相对路径
    # 使用 pydantic 数据模型来验证文件的各个参数是否符合要求
    try:
        attachment_image_create = AttachmentImageCreate(name=image_name, file_format=save_image_name_format,
                                                        filesize=filesize, path=rel_save_path)
    except UploadError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    # 将文件信息写入数据库
    attachment_image = await curd.create_attachment_image(uploader=current_user,
                                                          attachment_image_create=attachment_image_create)
    # 异步读取和写入文件
    background_tasks.add_task(async_save_file, save_image_path, image_content)
    return_info = attachment_image_create.dict()
    return_info.update({"id": attachment_image.id, 'create_datetime': attachment_image.create_datetime,
                        'modify_datetime': attachment_image.modify_datetime})
    return return_info


# 文件上传
async def upload_file_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                              settings=Depends(get_settings),
                              background_tasks: BackgroundTasks,
                              file: UploadFile = File(..., description='文件上传'),
                              file_name: Optional[str] = Form(default=None, description='自定义文件名')):
    """上传单个文件依赖项"""
    request, current_user = general_permission_verify
    save_folder = GenerateAttachmentDatePath('files')()  # 生成当天日期的文件夹
    # save_file_name_uuid1 = str(uuid1())  # 生成 uuid1 用于重命名文件(防止重名覆盖)
    save_file_name_timestamp = int(time.time() * 1000)  # 生成 13 位时间戳用于重命名文件(防止重名覆盖)
    save_file_name_prefix, save_file_name_format = os.path.splitext(file.filename)  # 分离文件的拓展名
    save_file_name = f"{save_file_name_prefix}_{save_file_name_timestamp}{save_file_name_format}"  # 重新生成的文件名
    save_file_path = os.path.join(save_folder, save_file_name)  # 文件名及其保存位置
    file_content = await file.read()  # 先异步接受文件,然后才能进行计算大小等操作
    filesize = len(file_content)  # 文件大小,单位字节
    rel_save_path = '/' + str(os.path.relpath(save_file_path, settings.BASE_DIR)).replace('\\', '/')  # 文件保存的相对路径
    # 使用 pydantic 数据模型来验证文件的各个参数是否符合要求
    try:
        attachment_file_create = AttachmentFileCreate(name=file_name, file_format=save_file_name_format,
                                                      filesize=filesize, path=rel_save_path)
    except UploadError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    # 将文件信息写入数据库
    attachment_file = await curd.create_attachment_file(uploader=current_user,
                                                        attachment_file_create=attachment_file_create)
    # 异步读取和写入文件
    background_tasks.add_task(async_save_file, save_file_path, file_content)
    # import aiofiles
    # async with aiofiles.open(save_file_path, 'wb') as f:
    #     # 异步读取和写入文件
    #     await f.write(file_content)
    return_info = attachment_file_create.dict()
    return_info.update({"id": attachment_file.id, 'create_datetime': attachment_file.create_datetime,
                        'modify_datetime': attachment_file.modify_datetime})
    return return_info
