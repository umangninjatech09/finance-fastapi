# tasks.py
from celery_app import celery_app
import smtplib
from email.mime.text import MIMEText

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USER = "umangninjatech09@gmail.com"
SMTP_PASS = "nspq bleo avgg osch"   # Use App Password for Gmail

@celery_app.task
def send_email_alert_task(to_email: str, subject: str, body: str):
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = SMTP_USER
    msg["To"] = to_email

    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
                        server.set_debuglevel(1)  # 👈 enable SMTP debug

            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.sendmail(SMTP_USER, [to_email], msg.as_string())
        return {"status": "success", "to": to_email}
    except Exception as e:
        return {"status": "failed", "error": str(e)}
