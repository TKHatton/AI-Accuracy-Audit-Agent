"""
Website Scraper for Company Information Extraction
Fetches and extracts structured company data from websites
"""

import os
import requests
from bs4 import BeautifulSoup
from typing import Dict, Optional
import anthropic
from urllib.parse import urljoin, urlparse


class WebsiteScraper:
    """Scrape company websites and extract structured information using AI"""

    def __init__(self):
        self.anthropic_client = anthropic.Anthropic(
            api_key=os.environ.get("ANTHROPIC_API_KEY")
        )
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def scrape_website(self, url: str) -> Dict[str, any]:
        """
        Scrape website and extract company information

        Returns dict with:
        - company_name
        - industry
        - website
        - description
        - products_services (list)
        - value_props (list)
        """
        # Ensure URL has protocol
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url

        # Fetch homepage content
        text_content = self._fetch_and_parse(url)

        if not text_content or len(text_content.strip()) < 100:
            raise ValueError("Unable to extract sufficient content from website")

        # Use Claude to extract structured information
        extracted_info = self._extract_with_ai(text_content, url)

        return extracted_info

    def _fetch_and_parse(self, url: str) -> str:
        """Fetch website and extract text content"""
        try:
            # Set timeout for request
            response = self.session.get(url, timeout=10, allow_redirects=True)
            response.raise_for_status()

            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')

            # Remove script and style elements
            for script in soup(['script', 'style', 'nav', 'footer', 'header']):
                script.decompose()

            # Get text content
            text = soup.get_text(separator='\n', strip=True)

            # Clean up extra whitespace
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            text = '\n'.join(lines)

            # Limit to first 10000 characters for AI processing
            return text[:10000]

        except requests.exceptions.RequestException as e:
            raise ValueError(f"Error fetching website: {str(e)}")
        except Exception as e:
            raise ValueError(f"Error parsing website: {str(e)}")

    def _extract_with_ai(self, text: str, url: str) -> Dict[str, any]:
        """Use Claude to extract structured company information"""

        # Extract domain name as fallback company name
        domain = urlparse(url).netloc.replace('www.', '')

        prompt = f"""Extract company information from the following website content and return it in a structured format.

Website URL: {url}

Content:
{text[:8000]}

Please extract and return the following information:
1. Company Name (full official name - look for "About Us", hero section, or meta tags)
2. Industry (choose one: SaaS/Software, E-commerce/Retail, Healthcare, Finance/Banking, Manufacturing, Consulting/Services, Education, Real Estate, Marketing/Advertising, Other)
3. Company Description (1-2 sentence overview of what the company does)
4. Key Products/Services (list up to 5 main offerings)
5. Unique Value Propositions (list up to 3 - what makes them different/better)

Return ONLY a valid JSON object with this exact structure:
{{
    "company_name": "string",
    "industry": "string",
    "website": "{url}",
    "description": "string",
    "products_services": ["string", "string"],
    "value_props": ["string", "string"]
}}

If information is not clearly found, make reasonable inferences from context. Be concise and accurate."""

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
                "company_name": extracted.get("company_name") or domain.split('.')[0].title(),
                "industry": extracted.get("industry") or "Other",
                "website": url,
                "description": extracted.get("description") or "",
                "products_services": extracted.get("products_services") or [],
                "value_props": extracted.get("value_props") or []
            }

        except Exception as e:
            raise ValueError(f"Error extracting information with AI: {str(e)}")
