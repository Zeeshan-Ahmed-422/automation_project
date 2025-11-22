from fpdf import FPDF
import os
import logging
from datetime import datetime

def run(**kwargs):
    """
    Simple and reliable PDF generator using FPDF
    """
    # Handle different parameter names
    content = kwargs.get("content") or kwargs.get("input") or kwargs.get("data") or kwargs.get("summary_text") or "No content available"
    title = kwargs.get("title") or "AI Research Report"
    
    # Ensure outputs directory exists
    os.makedirs("outputs", exist_ok=True)
    
    # Create filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"outputs/research_report_{timestamp}.pdf"
    
    logging.info(f"📄 Creating PDF: {filename}")
    
    try:
        # Create PDF
        pdf = FPDF()
        pdf.add_page()
        
        # Add title
        pdf.set_font("Arial", "B", 16)
        pdf.cell(0, 10, title, 0, 1, "C")
        pdf.ln(10)
        
        # Add date
        pdf.set_font("Arial", "I", 10)
        current_date = datetime.now().strftime("%B %d, %Y at %H:%M")
        pdf.cell(0, 10, f"Generated on: {current_date}", 0, 1, "C")
        pdf.ln(15)
        
        # Add content
        pdf.set_font("Arial", "", 12)
        
        # Ensure content is string
        if not isinstance(content, str):
            content = str(content)
        
        # Add the content with proper multi_cell for word wrap
        pdf.multi_cell(0, 8, content)
        
        # Save PDF
        pdf.output(filename)
        
        # Verify file was created
        if os.path.exists(filename):
            file_size = os.path.getsize(filename)
            logging.info(f"✅ PDF created successfully: {filename} ({file_size} bytes)")
            
            # Print first few lines to verify content
            with open(filename, 'rb') as f:
                first_lines = f.read(200)  # Read first 200 bytes
                logging.info(f"📖 PDF preview: {first_lines[:100]}...")
            
            return {
                "pdf_path": filename,
                "status": "success",
                "file_size": f"{file_size} bytes"
            }
        else:
            logging.error("❌ PDF file was not created")
            return {
                "pdf_path": None,
                "status": "failed",
                "error": "PDF file was not created"
            }
        
    except Exception as e:
        logging.error(f"❌ PDF creation failed: {str(e)}")
        return {
            "pdf_path": None,
            "status": "failed",
            "error": str(e)
        }