
from typing import Optional
from fastapi import Request, Depends, Query
from app.settings import get_settings
from auth.models import User
from auth.dependencies.login import get_current_user


settings = get_settings()

# 通用
def general_permission_verify_depends(*, request: Request, current_user: User = Depends(get_current_user)):
    """通用的获取 current_user 与 request 的依赖项"""
    return request, current_user


def general_paging_depends(*, page: Optional[int] = Query(default=1, ge=1, title='页数'),
                           limit: Optional[int] = Query(default=20, ge=1, le=settings.PAGING_MAX_LIMIT,
                                                        title='单页条目数')):
    """
    通用的获取分页参数的依赖项
        1.限制 page(页数) 参数必须大于等于1
        2.限制 limit(单页条目数) 参数必须小于1000
    """
    paging_data = {
        'page': page,
        'limit': limit,
    }
    return paging_data

