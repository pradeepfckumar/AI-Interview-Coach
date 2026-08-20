from pathlib import Path
from pypdf import PdfReader
from docx import Document

# Pdf Text Extraction

def extract_text_from_pdf(file_path:str)-> str:
    text = []
    reader = PdfReader(file_path)

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text.append(page_text)

    return "\n".join(text).strip()


# Document Text Extraction

def extract_text_from_docs(file_path:str)->str:

    document = Document(file_path)

    text = []

    for paragraph in document.paragraphs:

        if paragraph.text.strip():
            text.append(
                paragraph.text.strip()
            )

    return "\n".join(text).strip()


# Job Description text Extraction

def extract_job_from_description(file_path:str)->str:
    path = Path(file_path)

    extension = path.suffix.lower()

    if extension == ".pdf":
        return extract_text_from_pdf(file_path)

    elif extension == ".docx":

        return extract_text_from_docs(file_path)

    elif extension == ".txt":

        return path.read_text(
            encoding="utf-8"
        ).strip()

    else:

        raise ValueError(
            "Unsupport File Format."
            "Please Upload Pdf, Docx or Txt."
        )
