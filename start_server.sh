source ~/fastapi_new_portal_tortoise/fastapi_virtual/bin/activate
cd ~/fastapi_new_portal_tortoise
gunicorn main:app -c gunicorn_config.py
