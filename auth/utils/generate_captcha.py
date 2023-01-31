import gvcode


def generate_captcha_base64():
    """
    生成Base64编码的图片验证码
        1.修改了源码GraphicVerificationCode.generate中的一些参数(size,font_size,length,line_range,self.chars)
            size=(260, 60)
            font_size=28
            length=5
            line_range=(4, 4)
        2.修改self.chars后,英文统一以大写字母出现
    @:return [0]: 图片的base64编码
    @:return [1]: 图片的对应的值
    """
    img_base64, value = gvcode.base64()
    return img_base64, value
    print("*" * 30)
    print(value)
    print(img_base64)


