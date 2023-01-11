# 一些上传文件会用到的综合方法
import os
import aiofiles
from datetime import datetime
from app.settings import get_settings

settings = get_settings()


# 初始化media文件夹
def init_media_folder():
    """初始化media文件夹"""
    temp_dir = os.path.join(settings.MEDIA_BASE_PATH)
    if not os.path.exists(temp_dir):
        os.makedirs(temp_dir)


# 按日期生成存放图片或文件的文件夹
class GenerateAttachmentDatePath:
    """按日期生成存放图片或文件的文件夹"""

    def __init__(self, one_folder):
        self.one_folder = one_folder

    def __call__(self):
        now_datetime = datetime.now()
        now_date_str = f"{now_datetime.year}{now_datetime.month}{now_datetime.day}"
        temp_dir = os.path.join(settings.MEDIA_BASE_PATH, self.one_folder, now_date_str)
        if not os.path.exists(temp_dir):
            os.makedirs(temp_dir)
        return temp_dir


# 异步保存上传的文件
async def async_save_file(save_file_path, file_content):
    """异步保存上传的文件"""
    async with aiofiles.open(save_file_path, 'wb') as f:
        # 异步读取和写入文件
        await f.write(file_content)
