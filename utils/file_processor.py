"""Simple file processing utilities"""

from pathlib import Path
import PyPDF2
import docx


class FileProcessor:
    """Simple file text extraction"""
    
    def __init__(self):
        self.supported_types = {'.pdf', '.docx', '.txt'}
    
    def extract_text(self, file_path: str) -> str:
        """Extract text from file"""
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        extension = path.suffix.lower()
        
        if extension == '.pdf':
            return self._extract_pdf(file_path)
        elif extension == '.docx':
            return self._extract_docx(file_path)
        elif extension == '.txt':
            return self._extract_txt(file_path)
        else:
            raise ValueError(f"Unsupported file type: {extension}")
    
    def _extract_pdf(self, file_path: str) -> str:
        """Extract text from PDF"""
        try:
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                return text.strip()
        except Exception as e:
            raise ValueError(f"Error reading PDF: {e}")
    
    def _extract_docx(self, file_path: str) -> str:
        """Extract text from DOCX"""
        try:
            doc = docx.Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text.strip()
        except Exception as e:
            raise ValueError(f"Error reading DOCX: {e}")
    
    def _extract_txt(self, file_path: str) -> str:
        """Extract text from TXT"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read().strip()
        except Exception as e:
            raise ValueError(f"Error reading TXT: {e}")
    
    def validate_file(self, file_path: str) -> bool:
        """Simple file validation"""
        path = Path(file_path)
        
        if not path.exists():
            return False
        
        if path.suffix.lower() not in self.supported_types:
            return False
        
        # Check file size (max 5MB)
        if path.stat().st_size > 5 * 1024 * 1024:
            return False
        
        return True