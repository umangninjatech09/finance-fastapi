# import os
# from celery import Celery

# # Configure Celery
# # You would typically get this from environment variables
# CELERY_BROKER_URL = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
# CELERY_RESULT_BACKEND = os.environ.get("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")

# app = Celery("tasks", broker=CELERY_BROKER_URL, backend=CELERY_RESULT_BACKEND)

# # This is the Celery task. The `@app.task` decorator makes it callable asynchronously.
# # This function will be executed by a Celery worker.
# @app.task
# def send_email_alert(recipient_email: str, subject: str, body: str):
#     """
#     A dummy task to simulate sending an email.
#     In a real application, you would put the actual email sending logic here.
#     """
#     print(f"Attempting to send email to: {recipient_email}")
#     print(f"Subject: {subject}")
#     print(f"Body:\n{body}")
#     # Placeholder for actual email sending logic (e.g., using a library like smtplib or a service API)
#     # try:
#     #     send_email(recipient_email, subject, body)
#     #     print("Email sent successfully!")
#     # except Exception as e:
#     #     print(f"Failed to send email: {e}")
#     return "Email sending task completed"


import os
import smtplib
import ssl
from celery import Celery
from email.message import EmailMessage

# --- Celery Configuration ---
CELERY_BROKER_URL = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
CELERY_RESULT_BACKEND = os.environ.get("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")

app = Celery("tasks", broker=CELERY_BROKER_URL, backend=CELERY_RESULT_BACKEND)

app.conf.update(
    task_serializer='json',
    result_serializer='json',
    accept_content=['json']
)

# --- Email Server Configuration (from environment variables) ---
# It's crucial to store sensitive data like passwords outside of your code.
SMTP_SERVER = os.environ.get("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("SMTP_PORT", 465))
SENDER_EMAIL = os.environ.get("umangninjatech09@gmail.com")
SENDER_PASSWORD = os.environ.get("nspq bleo avgg osch")

# --- Celery Task for Sending Email ---
@app.task
def send_email_alert(recipient_email: str, subject: str, body: str):
    """
    Sends an email alert to the user.
    This function is executed asynchronously by a Celery worker.
    """
    if not SENDER_EMAIL or not SENDER_PASSWORD:
        print("SENDER_EMAIL or SENDER_PASSWORD not set in environment variables. Email will not be sent.")
        return

    try:
        # Create a secure SSL context
        context = ssl.create_default_context()
        
        # Connect to the SMTP server and send the email
        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, context=context) as server:
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            
            # Create the email message object
            msg = EmailMessage()
            msg.set_content(body)
            msg['Subject'] = subject
            msg['From'] = SENDER_EMAIL
            msg['To'] = recipient_email

            server.send_message(msg)
            
        print(f"Email sent successfully to {recipient_email}")
        
    except Exception as e:
        print(f"Failed to send email: {e}")
        raise # Re-raise the exception to be captured by Celery for logging/retries