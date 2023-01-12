## 依赖项
from fastapi import Depends,HTTPException,status
from .schemas import ContentTypeCreate,ContentCreate
from . import curd
from auth.dependencies.general import general_permission_verify_depends
from auth.models import User



## 内容类型
async def create_content_type_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                        content_type_create_data: ContentTypeCreate):
    """创建内容类型依赖项"""
    request, current_user = general_permission_verify
    try:
        content_type = await curd.create_content_type(creator=current_user,content_type_create_data=content_type_create_data)
    except (curd.ContentTypeNotFindException,curd.ContentTypeExistException) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=e.args[0])
    return content_type


## 内容
async def create_content_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                content_create_data: ContentCreate):
    """创建内容依赖项"""
    request, current_user = general_permission_verify
    try:
        content = await curd.create_content(creator=current_user,content_create_data=content_create_data)
    except (curd.ContentNotFindException,curd.ContentExistException) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=e.args[0])
    return content


# ## 内容模型
# async def create_content_model_depends(*,current_user: User=Depends(get_current_user),content_model_create_data: ContentModelCreate):
#     """创建内容模型依赖项"""
#     try:
#         content_model = await curd.create_content_model(creator=current_user,content_model_create_data=content_model_create_data)
#     except (curd.ContentModelNotFindException,curd.ContentModelExistException) as e:
#         raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=e.args[0])
#     return content_model