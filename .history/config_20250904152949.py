# SECRET_KEY = "mysecretkey"
# REFRESH_SECRET_KEY = "myrefreshsecretkey"
# ALGORITHM = "HS256"
# ACCESS_TOKEN_EXPIRE_MINUTES = 30


# EMAIL_HOST = "smtp.gmail.com"
# EMAIL_PORT = 587
# EMAIL_USER = "umangninjatech09@gmail.com"
# EMAIL_PASS = "nspq bleo avgg osch"


import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# JWT settings
SECRET_KEY = os.getenv("SECRET_KEY", "mysecretkey")
REFRESH_SECRET_KEY = os.getenv("REFRESH_SECRET_KEY", "myrefreshsecretkey")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))

# Email settings
EMAIL_HOST = os.getenv("EMAIL_HOST", "smtp.gmail.com")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", 587))
EMAIL_USER = os.getenv("EMAIL_USER", "umangninjatech09@gmail.com")
EMAIL_PASS = os.getenv("EMAIL_PASS", "nspq bleo avgg osch")

# Celery settings
CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")
