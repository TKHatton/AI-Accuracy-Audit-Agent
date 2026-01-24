"""
Document Parser for Company Information Extraction
Extracts structured company data from PDF, DOCX, and TXT files
"""

import os
from pathlib import Path
from typing import Dict, Optional
import anthropic
from docx import Document
import PyPDF2


class DocumentParser:
    """Parse documents and extract company information using AI"""

    def __init__(self):
        self.anthropic_client = anthropic.Anthropic(
            api_key=os.environ.get("ANTHROPIC_API_KEY")
        )

    def parse_document(self, file_path: str) -> Dict[str, any]:
        """
        Parse document and extract company information

        Returns dict with:
        - company_name
        - industry
        - website
        - description
        - products_services (list)
        - value_props (list)
        """
        # Extract text based on file type
        text = self._extract_text(file_path)

        if not text or len(text.strip()) < 50:
            raise ValueError("Document contains insufficient text")

        # Use Claude to extract structured information
        extracted_info = self._extract_with_ai(text)

        return extracted_info

    def _extract_text(self, file_path: str) -> str:
        """Extract text from PDF, DOCX, or TXT file"""
        file_path = Path(file_path)
        extension = file_path.suffix.lower()

        if extension == '.pdf':
            return self._extract_from_pdf(file_path)
        elif extension in ['.docx', '.doc']:
            return self._extract_from_docx(file_path)
        elif extension == '.txt':
            return self._extract_from_txt(file_path)
        else:
            raise ValueError(f"Unsupported file type: {extension}")

    def _extract_from_pdf(self, file_path: Path) -> str:
        """Extract text from PDF"""
        text = []
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text.append(page.extract_text())
        except Exception as e:
            raise ValueError(f"Error reading PDF: {str(e)}")

        return "\n".join(text)

    def _extract_from_docx(self, file_path: Path) -> str:
        """Extract text from DOCX"""
        try:
            doc = Document(file_path)
            text = [paragraph.text for paragraph in doc.paragraphs]
            return "\n".join(text)
        except Exception as e:
            raise ValueError(f"Error reading DOCX: {str(e)}")

    def _extract_from_txt(self, file_path: Path) -> str:
        """Extract text from TXT"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except Exception as e:
            raise ValueError(f"Error reading TXT: {str(e)}")

    def _extract_with_ai(self, text: str) -> Dict[str, any]:
        """Use Claude to extract structured company information"""

        prompt = f"""Extract company information from the following document and return it in a structured format.

Document:
{text[:8000]}

Please extract and return the following information:
1. Company Name (full official name)
2. Industry (one of: SaaS/Software, E-commerce/Retail, Healthcare, Finance/Banking, Manufacturing, Consulting/Services, Education, Real Estate, Marketing/Advertising, Other)
3. Website (if mentioned)
4. Company Description (1-2 sentence overview)
5. Key Products/Services (list up to 5)
6. Unique Value Propositions (list up to 3)

Return ONLY a valid JSON object with this exact structure:
{{
    "company_name": "string",
    "industry": "string",
    "website": "string or null",
    "description": "string",
    "products_services": ["string", "string"],
    "value_props": ["string", "string"]
}}

If information is not found, use null or empty arrays. Be concise and accurate."""

        try:
            response = self.anthropic_client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1024,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            # Parse the JSON response
            import json
            response_text = response.content[0].text.strip()

            # Remove markdown code blocks if present
            if response_text.startswith("```"):
                response_text = response_text.split("```")[1]
                if response_text.startswith("json"):
                    response_text = response_text[4:]
                response_text = response_text.strip()

            extracted = json.loads(response_text)

            # Validate and clean data
            return {
                "company_name": extracted.get("company_name") or "",
                "industry": extracted.get("industry") or "Other",
                "website": extracted.get("website") or "",
                "description": extracted.get("description") or "",
                "products_services": extracted.get("products_services") or [],
                "value_props": extracted.get("value_props") or []
            }

        except Exception as e:
            raise ValueError(f"Error extracting information with AI: {str(e)}")
