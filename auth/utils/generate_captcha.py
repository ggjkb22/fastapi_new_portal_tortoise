import gvcode
from uuid import uuid1


def generate_captcha_base64():
    """
    生成Base64编码的图片验证码
        1.修改了源码GraphicVerificationCode.generate中的一些参数(size,font_size,length,line_range,self.chars)
            size=(260, 60)
            font_size=28
            length=5
            line_range=(4, 4)
        2.修改self.chars后,英文统一以大写字母出现
        3.该任务为CPU密集型任务,应该放进cerely等消息队列将其交给其他进程去处理，否则它将可能阻塞我们的异步事件循环
    @:return [0]: 本次验证码的唯一键,用于redis存取
    @:return [1]: 图片的base64编码
    @:return [2]: 图片的对应的值
    """
    img_base64, value = gvcode.base64()
    key = str(uuid1())
    img_base64 = f"data:image/png;base64,{img_base64}"
    return key, img_base64, value
