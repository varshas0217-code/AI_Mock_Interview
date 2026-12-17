from PyPDF2 import PdfReader

def extract_resume_text(file_path):

    reader = PdfReader(file_path)

    resume_text = ""

    for page in reader.pages:

        text = page.extract_text()

        if text:
            resume_text += text + "\n"

    return resume_text