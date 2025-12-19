from email import message
import smtplib
from email.message import EmailMessage
import sys, requests
from urllib.parse import urlencode

class Notification :

    def send_email(subject, body, to) :
        message = EmailMessage()
        message["Subject"] = subject
        message["From"] = "MediHub"
        message["To"] = to
        message.set_content(body)

        user = "notifications.medihubco@gmail.com"
        password = "uffvpxrpocpcylqu"

        with smtplib.SMTP("smtp.gmail.com", 587) as smtp :
            smtp.starttls()
            smtp.login(user, password)
            smtp.send_message(message)
            smtp.quit()

    # def send_sms(message, number) :
    #     print("Sending SMS...")
    #     API_KEY = "852050026a0621d2f2db0a9fc0ed00da"
    #     sender = "MediHub"
        
    #     params = (
    #         ("apikey", API_KEY),
    #         ("numbers", number),
    #         ("sender", sender),
    #         ("message", message)
    #     )

        # path = 'https://semaphore.co/api/v4/messages?' + urlencode(params)
        # requests.post(path)
        # print("SMS sent successfully")
        