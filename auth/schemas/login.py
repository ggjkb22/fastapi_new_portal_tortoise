from pydantic import BaseModel
from uuid import UUID


# Token
class TokenResponse(BaseModel):
    """Token响应数据模型"""
    access_token: str
    token_type: str


class CaptchaResponse(BaseModel):
    key: str
    img_base64: str
