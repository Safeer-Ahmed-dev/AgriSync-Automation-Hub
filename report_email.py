import os
import datetime
import reports
import emails

def process_data(desc_dir):
    summary_lines= []
    for file in sorted(os.listdir(desc_dir)):
        if file.endswith(".txt"):
            file_path= os.path.join(desc_dir, file)
            with open(file_path, 'r', encoding="utf-8") as f:
                lines= [line.strip() for line in f.readlines() if line.strip()]
                if len(lines) >= 3:
                    name= lines[0]
                    weight= lines[1]
                    summary_lines.append(f"name: {name}<br/>weight: {weight} <br/><br/>")
                    
    return " ".join(summary_lines)

if __name__ == "__main__":
    desc_dir= os.path.join(os.path.dirname(__file__), "supplier-data", "descriptions")
    summary= process_data(desc_dir)
    today= datetime.date.today().strftime("%B %d, %Y")
    title= f"Processed Update on {today}"
    attachment_path= os.path.join(os.path.dirname(__file__), "processed.pdf")
    
    reports.generate_report(attachment_path, title, summary)
    print("PDF report generated successfully.")
    
    sender= "safeershaikhahmed@gmail.com"
    receiver= "safeershaikhahmed@gmail.com"
    app_password= "mnpv ftbs tqlb bxpa"
    subject= "Upload complete - Online Fruit Store"
    body= "All fruits are uploaded to our website successfully. A detailed list is attached to this email."
    
    message= emails.generate_email(sender, receiver, subject, body, attachment_path)
    emails.send_email(message, sender, app_password)