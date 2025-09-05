from celery import Celery

celery_app = Celery(
    "finance_app",
    broker="redis://127.0.0.1:6379/0",
    backend="redis://127.0.0.1:6379/0"
)

# Discover tasks inside utils/
# celery_app.autodiscover_tasks(["utils"])
import utils.tasks
