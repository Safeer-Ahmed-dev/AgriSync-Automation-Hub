from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

def generate_report(filename, title, paragraph_text):
    styles= getSampleStyleSheet()
    report= SimpleDocTemplate(filename)
    report_title= Paragraph(title, styles['Heading1'])
    report_info= Paragraph(paragraph_text, styles['BodyText'])
    empty_line= Spacer(1, 20)
    
    
    report.build([report_title, empty_line, report_info])
    