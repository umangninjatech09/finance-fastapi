import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

SMTP_SERVER = "smtp.example.com"
SMTP_PORT = 587
SENDER_EMAIL = "umangninjatech09@gmail.com"
SENDER_PASSWORD = "nspq bleo avgg osch"


def send_budget_alert(to_email: str, username: str, month: str, goal_amount: float, spent_amount: float):
    subject = "Budget Exceeded Alert"
    body = f"""
    Hello {username},

    You have exceeded your budget for {month}.

    Goal Amount: ${goal_amount:.2f}
    Spent Amount: ${spent_amount:.2f}

    Please review your expenses.

    Best regards,
    Your Finance App Team
    """


    msg = MIMEMultipart()
    msg['From'] = SENDER_EMAIL
    msg['To'] = to_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))


    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, to_email, msg.as_string())




#nspq bleo avgg osch
