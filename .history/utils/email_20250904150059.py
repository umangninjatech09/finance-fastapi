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



