# 入口文件
import uvicorn
from app import get_app
from app.settings import get_settings

settings = get_settings()

app = get_app()

if __name__ == "__main__":
    uvicorn.run("main:app", reload=True, port=settings.SERVER_PORT, host=settings.SERVER_HOST)
