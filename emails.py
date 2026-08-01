import email.message
import mimetypes
import os.path
import smtplib

def generate_email(sender, recipient, subject, body, attachment_path=None):
    message= email.message.EmailMessage()
    message["From"]= sender
    message["To"]= recipient
    message["Subject"]= subject
    message.set_content(body)
    
    
    if attachment_path:
        attachment_filename= os.path.basename(attachment_path)
        mime_type, _= mimetypes.guess_type(attachment_path)
        mime_type, mime_subtype= mime_type.split('/', 1)
        
        with open(attachment_path, 'rb') as ap:
            message.add_attachment(
                ap.read(),
                maintype= mime_type,
                subtype= mime_subtype,
                filename= attachment_filename
            )
            
    return message
    

def send_email(message, sender_email, sender_password):
    smtp_server= "smtp.gmail.com"
    port= 587
    
    try:
        server= smtplib.SMTP(smtp_server, port)
        server.starttls()
        server.login(sender_email, sender_password)
        server.send_message(message)
        server.quit()
        print("Email sent successfully.")
    except Exception as e:
        print(f"Failed to send email: {e}")
        
        
    