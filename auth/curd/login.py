from auth.utils.generate_captcha import generate_captcha_base64
from app.settings import get_settings

settings = get_settings()


# 验证码Redis异常类
class CaptchaKeyException(Exception):
    """验证码Key未找到异常类"""
    pass


class CaptchaValueException(Exception):
    """验证码验证错误异常类"""
    pass


# 验证码Redis操控类
class CaptchaRedis:
    """验证码Key与Value在Redis中存取"""

    def __init__(self, redis, captcha_key):
        self.redis = redis
        self.captcha_key = captcha_key

    async def save(self, captcha_value):
        """
        将验证码数据存入redis
            1.有失效时间,在配置文件中设置
        """
        await self.redis.setex(self.captcha_key, settings.CAPTCHA_EX_TIMEDELTA, captcha_value)
        return True

    async def check(self, captcha_value):
        """
        验证验证码
            1.验证成功后删除redis的对应key
        """
        tmp_captcha = await self.redis.get(self.captcha_key)
        print(tmp_captcha)
        if tmp_captcha is None:
            raise CaptchaKeyException("验证码Key验证异常")
        tmp_captcha, captcha_value = tmp_captcha.lower(), captcha_value.lower()
        if tmp_captcha != captcha_value:
            raise CaptchaValueException("验证码错误")
        # 验证成功后删除redis的对应key
        await self.redis.delete(self.captcha_key)
        return True


async def get_login_captcha(app):
    """获取登录使用的验证码"""
    key, img_base64, value = generate_captcha_base64()
    # 将本次验证码的key和value存进redis中
    captcha_redis = app.state.captcha_redis
    captcha_redis_cls = CaptchaRedis(redis=captcha_redis, captcha_key=key)
    await captcha_redis_cls.save(value)
    result = {
        "key": key,
        "img_base64": img_base64
    }
    return result


async def check_login_captcha(redis, captcha_key, captcha_value):
    """验证登录使用的验证码"""
    captcha_redis_cls = CaptchaRedis(redis=redis, captcha_key=captcha_key)
    check_result = await captcha_redis_cls.check(captcha_value)
    return check_result
