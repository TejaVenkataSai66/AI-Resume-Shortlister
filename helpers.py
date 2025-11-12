import os
import spacy
import docx
from PyPDF2 import PdfReader
import re

# Load the spaCy model
# Run this command in your terminal first: python -m spacy download en_core_web_sm
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Downloading 'en_core_web_sm' model. Please run: \n")
    print("python -m spacy download en_core_web_sm")
    nlp = None

def extract_text_from_pdf(file_path):
    """Extracts text from a PDF file."""
    try:
        with open(file_path, 'rb') as f:
            reader = PdfReader(f)
            text = ""
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text
            
            # Clean up excessive newlines and spaces
            text = re.sub(r'\s+', ' ', text).strip()
            return text
    except Exception as e:
        print(f"Error reading PDF {file_path}: {e}")
        return ""

def extract_text_from_docx(file_path):
    """Extracts text from a DOCX file."""
    try:
        doc = docx.Document(file_path)
        text = ""
        for para in doc.paragraphs:
            text += para.text + "\n"
        
        # Clean up excessive newlines and spaces
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    except Exception as e:
        print(f"Error reading DOCX {file_path}: {e}")
        return ""

def extract_text_from_txt(file_path):
    """Extracts text from a TXT file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
            # Clean up excessive newlines and spaces
            text = re.sub(r'\s+', ' ', text).strip()
            return text
    except Exception as e:
        print(f"Error reading TXT {file_path}: {e}")
        return ""

def extract_text_from_file(file_path):
    """
    Extracts text from a file (PDF, DOCX, or TXT) based on its extension.
    """
    _, file_extension = os.path.splitext(file_path)
    
    if file_extension == '.pdf':
        return extract_text_from_pdf(file_path)
    elif file_extension == '.docx':
        return extract_text_from_docx(file_path)
    elif file_extension == '.txt':
        return extract_text_from_txt(file_path)
    else:
        print(f"Unsupported file type: {file_extension}")
        return ""

def preprocess_text(text):
    """
    Preprocesses text using spaCy:
    - Removes stop words
    - Removes punctuation
    - Lemmatizes
    - Converts to lowercase
    """
    if nlp is None:
        raise ImportError("spaCy model 'en_core_web_sm' not loaded. Please run 'python -m spacy download en_core_web_sm'")
        
    doc = nlp(text.lower())
    processed_tokens = []
    for token in doc:
        if not token.is_stop and not token.is_punct and token.is_alpha:
            processed_tokens.append(token.lemma_)
    return " ".join(processed_tokens)