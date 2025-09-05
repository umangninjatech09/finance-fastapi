from celery_app import celery_app
from utils.email import send_email_alert

@celery_app.task
def send_email_alert_task(email: str, subject: str, body: str):
    send_email_alert(email, subject, body)
