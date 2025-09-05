# import smtplib
# from email.mime.text import MIMEText
# from email.mime.multipart import MIMEMultipart

# EMAIL_HOST = "smtp.gmail.com"
# EMAIL_PORT = 587
# EMAIL_USER = "umangninjatech09@gmail.com"
# EMAIL_PASS = "nspq bleo avgg osch"

# def send_email_alert(to_email: str, subject: str, body: str):
#     try:
#         msg = MIMEMultipart()
#         msg["From"] = EMAIL_USER
#         msg["To"] = to_email
#         msg["Subject"] = str(subject)  # ensure subject is string
#         msg.attach(MIMEText(str(body), "plain"))  # ensure body is string

#         server = smtplib.SMTP(EMAIL_HOST, EMAIL_PORT)
#         server.starttls()
#         server.login(EMAIL_USER, EMAIL_PASS)
#         server.sendmail(EMAIL_USER, to_email, msg.as_string())
#         server.quit()
#         print("✅ Email sent successfully!")
#     except Exception as e:
#         print(f"❌ Error sending email: {e}")


from celery import Celery
from utils.email import send_email_alert  # import your existing SMTP function

celery_app = Celery(
    "worker",
    broker="redis://localhost:6379/0",   # change if RabbitMQ or other broker
    backend="redis://localhost:6379/0"
)

# Wrap your existing function as a Celery task
@celery_app.task
def send_email_alert_task(to_email: str, subject: str, body: str):
    send_email_alert(to_email, subject, body)
