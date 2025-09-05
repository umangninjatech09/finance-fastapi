SECRET_KEY = "mysecretkey"
REFRESH_SECRET_KEY = "myrefreshsecretkey"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


EMAIL_HOST = "smtp.gmail.com"
EMAIL_PORT = 587
EMAIL_USER = "umangninjatech09@gmail.com"
EMAIL_PASS = "nspq bleo avgg osch"

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 465

# Replace with your sender email and password (or app password for Gmail)
SENDER_EMAIL = "umangninjatech09@gmail.com"
SENDER_PASSWORD = "nspq bleo avgg osch"

# --- Other Configurations ---
# Celery Broker and Backend URLs
CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/0"