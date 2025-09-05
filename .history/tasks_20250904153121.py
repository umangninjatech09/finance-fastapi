from celery import Celery
from finance_fastapi.config import CELERY_BROKER_URL, CELERY_RESULT_BACKEND
from finance_fastapi.utils.email import send_email_alert

celery_app = Celery(
    "finance_fastapi",
    broker=CELERY_BROKER_URL,
    backend=CELERY_RESULT_BACKEND,
)

@celery_app.task(name="send_email_alert_task")
def send_email_alert_task(to_email: str, subject: str, body: str):
    send_email_alert(to_email, subject, body)
    return f"Email sent to {to_email}"
