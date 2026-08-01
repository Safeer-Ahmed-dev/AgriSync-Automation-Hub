import shutil
import psutil
import socket
import emails

sender = "safeershaikhahmed@gmail.com"
receiver = "safeershaikhahmed@gmail.com"
app_password = "mnpv ftbs tqlb bxpa"
body= "Please check your system and resolve the issue as soon as possible"

def send_alert(subject):
    print(f"Triggering Alert: {subject}")
    msg = emails.generate_email(sender, receiver, subject, body)
    emails.send_email(msg, sender, app_password)
    
    
def check_health():
    du= shutil.disk_usage("C:\\")
    du_percent= (du.free/du.total)*100
    if du_percent < 20:
        send_alert("Error - Available disk is less than 20%")
        
    cpu_prsnt= psutil.cpu_percent(interval=1)
    if cpu_prsnt > 80:
        send_alert("Error - CPU usage is above 80")
        
    mem= psutil.virtual_memory()
    if mem.available < (100*1024*1024):
        send_alert("Error - Available memory is less than 100MB")
        
    try:
        hostname= socket.gethostbyname("localhost")
        if hostname != "127.0.0.1":
            send_alert("Error - Localhost cant be resolved to 127.0.0.1")
    except Exception:
        send_alert("Error - Localhost cant be resolved to 127.0.0.1")
        

if __name__ == "__main__":
    check_health()
    
         
        
        