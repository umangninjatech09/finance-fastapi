from celery import Celery
from utils.email import send_email_alert  # reuse your SMTP function

celery_app = Celery(
    "worker",
    broker="redis://localhost:6379/0",   # Change if using RabbitMQ
    backend="redis://localhost:6379/0"
)

# Wrap your existing email sender in a Celery task
@celery_app.task
def send_email_alert_task(to_email: str, subject: str, body: str):
    send_email_alert(to_email, subject, body)
