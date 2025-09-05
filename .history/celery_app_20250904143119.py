from celery import Celery

celery_app = Celery(
    "worker",
    broker="redis://127.0.0.1:6379/0",   # Redis broker
    backend="redis://127.0.0.1:6379/0"   # Redis backend
)

# Autodiscover tasks inside utils package
celery_app.autodiscover_tasks(["Finance_FastAPI.utils"])
