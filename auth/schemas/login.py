from pydantic import BaseModel

# Token
class TokenResponse(BaseModel):
    """Token响应数据模型"""
    access_token: str
    token_type: str