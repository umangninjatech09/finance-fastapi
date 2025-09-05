from celery_app import celery_app
import smtplib
from email.mime.text import MIMEText


@celery_app.task(name="utils.send_email_alert_celery")
def send_email_alert_celery(to_email: str, subject: str, body: str):
    print(f"[TASK] Sending email to {to_email} with subject {subject}")  # debug log
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = "noreply@example.com"
    msg["To"] = to_email

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            # ⚠️ use an App Password for Gmail, not your raw password
            server.login("your_email@gmail.com", "your_app_password")
            server.sendmail("your_email@gmail.com", [to_email], msg.as_string())
        print(f"[TASK] Email sent successfully to {to_email}")
    except Exception as e:
        print(f"[TASK ERROR] Failed to send email: {e}")
