## 路由与视图

from fastapi import APIRouter,Depends
from .dependencies import create_group_depends,create_user_depends
from .models import User,Group
from .schemas import UserResponse,GroupResponse


auth_router = APIRouter()


## 用户
@auth_router.post('/register-user/',response_model=UserResponse)
async def register_user_route(user: User=Depends(create_user_depends)):
    # await asyncio.sleep(5)
    return user

## 用户组
@auth_router.post('/create-group/',response_model=GroupResponse)
async def create_group_route(group: Group=Depends(create_group_depends)):
    # await asyncio.sleep(5)
    return group


## 用户登录
@auth_router.post('/login/')
def auth_login():
    pass

