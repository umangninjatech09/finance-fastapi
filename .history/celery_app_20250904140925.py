from celery import Celery

celery_app = Celery(
    "worker",
    broker="redis://localhost:6379/0",   # or RabbitMQ etc.
    backend="redis://localhost:6379/0"
)

celery_app.conf.update(
    task_routes={
        "tasks.send_email_alert_task": {"queue": "emails"}
    }
)
import tasks
