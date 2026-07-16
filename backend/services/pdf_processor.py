from pypdf import PdfReader

def extract_text_from_pdf(file_path: str, filename: str):
    reader = PdfReader(file_path)
    
    pages_data = []
    
    for page_number,page in enumerate(reader.pages,start = 1):
        
        text = page.extract_text()
        
        if text:
            cleaned_text = " ".join(text.split())
            
            pages_data.append(
                {
                    "text": cleaned_text,
                    "source": filename,
                    "page": page_number
                    }
            )
    return pages_data