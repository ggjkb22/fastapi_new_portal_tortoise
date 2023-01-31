from passlib.context import CryptContext

# 创建用于密码哈希和身份校验的 PassLib 上下文
_pwd_context = CryptContext(schemes=["bcrypt"], deprecated='auto')


def verify_password(plain_password, hashed_password):
    """验证密码哈希"""
    return _pwd_context.verify(plain_password, hashed_password)


def generate_password_hash(plain_password):
    """生成密码哈希"""
    return _pwd_context.hash(plain_password)
