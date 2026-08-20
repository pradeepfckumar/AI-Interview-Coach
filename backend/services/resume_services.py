from pathlib import Path
from pypdf import PdfReader
from docx import Document

##Extract Text from Pdf

def extract_text_from_pdf(file_path:str) -> str:
    text = []

    reader=PdfReader(file_path)
    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text.append(page_text)

    return "\n".join(text).strip()


#Extract text from docs

def extract_text_from_docs(file_path:str) -> str:
    text = []

    document = Document(file_path)
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text.append(
                paragraph.text.strip()
            )

    return "\n".join(text).strip()


#Extract Resume Text

def extract_resume_text(
        file_path:str
)-> str:

    path = Path(file_path)

    extension = path.suffix.lower()

    if extension == ".pdf":

        return extract_text_from_pdf(
            file_path
        )

    elif extension == ".docx":
        return extract_text_from_docs(
            file_path
        )

    else:

        raise ValueError(
            "Unsupported file format"
            "Please upload a PDF or Docx File"
        )
