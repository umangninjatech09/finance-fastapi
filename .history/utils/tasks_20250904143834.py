from celery_app import celery_app
import smtplib
from email.mime.text import MIMEText
from config import EMAIL_HOST, EMAIL_PORT, EMAIL_USER, EMAIL_PASS


@celery_app.task(name="utils.send_email_alert_task")
def send_email_alert_task(to_email: str, subject: str, body: str):
    print(f"[TASK] Sending email to {to_email} with subject {subject}")  # debug log
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = EMAIL_USER
    msg["To"] = to_email

    try:
        with smtplib.SMTP(EMAIL_HOST, EMAIL_PORT) as server:
            server.starttls()
            server.login(EMAIL_USER, EMAIL_PASS)
            server.sendmail(EMAIL_USER, [to_email], msg.as_string())
        print(f"[TASK] Email sent successfully to {to_email}")
    except Exception as e:
        print(f"[TASK ERROR] Failed to send email: {e}")
