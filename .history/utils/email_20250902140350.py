import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.config import EMAIL_HOST, EMAIL_PORT, EMAIL_USER, EMAIL_PASS

def send_email_alert(user_email: str, spent: float, goal: float):
    subject = "⚠️ Budget Alert - You exceeded your limit!"
    body = f"""
    Hello,

    You have exceeded your budget limit.

    💰 Goal Amount: {goal}
    💸 Spent Amount: {spent}

    Please review your expenses.

    Regards,
    Budget Tracker
    """

    # Create message
    msg = MIMEMultipart()
    msg["From"] = EMAIL_USER
    msg["To"] = user_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        server = smtplib.SMTP(EMAIL_HOST, EMAIL_PORT)
        server.starttls()
        server.login(EMAIL_USER, EMAIL_PASS)
        server.sendmail(EMAIL_USER, user_email, msg.as_string())
        server.quit()
        print(f"✅ Alert email sent to {user_email}")
    except Exception as e:
        print(f"❌ Error sending email: {e}")
