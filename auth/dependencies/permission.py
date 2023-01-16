
from fastapi import HTTPException, status, Depends
from auth.curd import group as auth_group_curd
from auth.curd import permission as auth_permission_curd
from auth.curd import user as auth_user_curd
from auth.schemas.group import GroupSelect
from auth.schemas.user import UserSelect
from auth.schemas.permission import GroupPermissionResponse, UserPermissionResponse
from auth.dependencies.general import general_permission_verify_depends
from auth.utils.verify_user_permissions import VerifyUserPermissions


# 权限
@VerifyUserPermissions(need_permissions={'all_site_permission': 8})
async def get_group_permission_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                       group_select_data: GroupSelect):
    """获取单个用户组的权限的依赖项"""
    request, current_user = general_permission_verify
    try:
        group = await auth_group_curd.get_group(group_id=group_select_data.id, group_name=group_select_data.name)
        if group is None:
            raise auth_group_curd.GroupNotFindException('未找到该用户组')
    except auth_group_curd.GroupNotFindException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.args[0])
    else:
        group_permissions = await auth_permission_curd.get_group_permissions(group, request.app)
        return GroupPermissionResponse(group_name=group.name, group_permissions=group_permissions)


@VerifyUserPermissions(need_permissions={'all_site_permission': 8})
async def get_user_permission_depends(*, general_permission_verify=Depends(general_permission_verify_depends),
                                      user_select_data: UserSelect):
    """获取单个用户的权限的依赖项"""
    request, current_user = general_permission_verify
    try:
        user = await auth_user_curd.get_user(user_id=user_select_data.id, username=user_select_data.username)
        if user is None:
            raise auth_user_curd.UserNotFindException('未找到该用户')
    except auth_user_curd.UserNotFindException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.args[0])
    else:
        user_permissions = await auth_permission_curd.get_user_permissions(user, request.app)
        return UserPermissionResponse(username=user.username, user_permissions=user_permissions)
