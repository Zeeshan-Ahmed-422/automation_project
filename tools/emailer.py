import smtplib
import os
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv

load_dotenv()

def run(**kwargs):
    # Handle different parameter names
    to_email = kwargs.get("to_email") or kwargs.get("to") or kwargs.get("recipient")
    pdf_path_input = kwargs.get("pdf_path") or kwargs.get("file_path") or kwargs.get("attachment")
    
    logging.info(f"📧 Emailer received pdf_path_input type: {type(pdf_path_input)}")
    
    # Extract PDF path from step 5 result
    pdf_path = None
    
    if isinstance(pdf_path_input, dict):
        logging.info(f"📧 Step 5 result structure: {pdf_path_input}")
        
        if "pdf_path" in pdf_path_input:
            pdf_path = pdf_path_input["pdf_path"]
        else:
            # Try to find any PDF path in the dictionary
            for key, value in pdf_path_input.items():
                if isinstance(value, str) and (value.endswith('.pdf') or 'outputs/' in value):
                    pdf_path = value
                    break
        
        if pdf_path:
            logging.info(f"✅ Extracted PDF path: {pdf_path}")
        else:
            return {"status": "failed", "error": f"Could not extract PDF path from: {list(pdf_path_input.keys())}"}
    else:
        pdf_path = pdf_path_input
    
    if not to_email:
        return {"status": "failed", "error": "No recipient email provided"}
    
    if not pdf_path:
        return {"status": "failed", "error": "No PDF path provided"}
    
    # Check if file exists
    if not os.path.exists(pdf_path):
        return {"status": "failed", "error": f"PDF file not found: {pdf_path}"}

    try:
        # Gmail SMTP Configuration
        smtp_server = "smtp.gmail.com"
        smtp_port = 587
        gmail_email = os.getenv("GMAIL_EMAIL")  # Your Gmail address
        gmail_password = os.getenv("GMAIL_APP_PASSWORD")  # Gmail App Password
        
        if not gmail_email or not gmail_password:
            return {"status": "failed", "error": "Missing GMAIL_EMAIL or GMAIL_APP_PASSWORD in environment"}
        
        logging.info(f"📧 Setting up Gmail SMTP connection...")
        logging.info(f"📧 From: {gmail_email}")
        logging.info(f"📧 To: {to_email}")
        logging.info(f"📧 PDF: {pdf_path}")

        # Create message
        msg = MIMEMultipart()
        msg['From'] = gmail_email
        msg['To'] = to_email
        msg['Subject'] = kwargs.get("subject") or "AI Research Report "
        
        # Add body
        body = kwargs.get("body") or "Your requested research report is attached.\n\nThis report was generated automatically by AI Research Agent."
        msg.attach(MIMEText(body, 'plain'))
        
        # Attach PDF
        logging.info(f"📧 Attaching PDF file...")
        with open(pdf_path, "rb") as attachment:
            part = MIMEBase('application', 'pdf')
            part.set_payload(attachment.read())
        
        encoders.encode_base64(part)
        part.add_header(
            'Content-Disposition',
            f'attachment; filename=research_report.pdf'
        )
        msg.attach(part)
        
        # Send email via Gmail SMTP
        logging.info(f"📧 Connecting to Gmail SMTP server...")
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()  # Enable security
        logging.info(f"📧 Logging in to Gmail...")
        server.login(gmail_email, gmail_password)
        
        text = msg.as_string()
        logging.info(f"📧 Sending email...")
        server.sendmail(gmail_email, to_email, text)
        server.quit()
        
        logging.info(f"✅ Email sent successfully via Gmail to: {to_email}")
        return {
            "status": "success", 
            "to": to_email,
            "method": "gmail_smtp",
            "pdf_path": pdf_path,
            "message": "Email sent successfully with PDF attachment"
        }
        
    except smtplib.SMTPAuthenticationError as e:
        error_msg = f"Gmail authentication failed: {str(e)}. Check your Gmail App Password."
        logging.error(error_msg)
        return {"status": "failed", "error": error_msg}
    except Exception as e:
        error_msg = f"Email failed: {str(e)}"
        logging.error(error_msg)
        return {"status": "failed", "error": error_msg}