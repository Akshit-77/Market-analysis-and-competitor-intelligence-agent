from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field
import requests
from bs4 import BeautifulSoup

class CustomScrapperToolInput(BaseModel):
    """Input schema for CustomScrapperTool."""
    url: str = Field(..., description="URL of the webpage to scrape.")

class CustomScrapperTool(BaseTool):
    name: str = "Custom Web Scraper"
    description: str = (
        "Scrapes the main content from a given URL. Use this tool to extract meaningful text from web pages."
    )
    args_schema: Type[BaseModel] = CustomScrapperToolInput

    def _run(self, url: str) -> str:
        """
        Fetches the page and returns main text content.
        Uses Playwright headless browser as the primary method for robust scraping.
        Falls back to requests with browser emulation if Playwright is unavailable or fails.
        Requires: playwright (pip install playwright) and playwright install
        """
        page_html = None
        # --- Playwright method (preferred) ---
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto(url, timeout=30000)
                # Wait for network to be idle or a reasonable delay
                page.wait_for_load_state('networkidle', timeout=15000)
                page_html = page.content()
                browser.close()
        except Exception as e:
            page_html = None
            playwright_error = str(e)
        # --- Fallback: requests with browser emulation ---
        if not page_html:
            import requests
            session = requests.Session()
            headers = {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/114.0.0.0 Safari/537.36"
                ),
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9",
                "Connection": "keep-alive",
                "DNT": "1",
                "Upgrade-Insecure-Requests": "1",
                "Referer": url.split("/", 3)[0] + "//" + url.split("/", 3)[2] if url.startswith("http") else None,
            }
            try:
                response = session.get(url, headers=headers, timeout=15, allow_redirects=True)
                response.raise_for_status()
                if response.status_code in (403, 429) or "Access Denied" in response.text or "robot" in response.text.lower():
                    return f"Blocked or denied by site (status {response.status_code}). Playwright error: {playwright_error if 'playwright_error' in locals() else ''}"
                page_html = response.text
            except requests.RequestException as e:
                return f"Error fetching URL (browser emulation): {e}. Playwright error: {playwright_error if 'playwright_error' in locals() else ''}"
        # --- Parse with BeautifulSoup ---
        try:
            soup = BeautifulSoup(page_html, 'html.parser')
            # Prefer main, then body, then whole document
            main = soup.find('main')
            if main:
                text = main.get_text(separator='\n', strip=True)
            else:
                body = soup.find('body')
                text = body.get_text(separator='\n', strip=True) if body else soup.get_text(separator='\n', strip=True)
            # Return all visible text, preserving structure (paragraphs, breaks)
            return text[:20000] + ('...' if len(text) > 20000 else '')
        except Exception as e:
            return f"Error parsing page content: {e}"


if __name__ == "__main__":
    # Example usage of CustomScrapperTool
    example_url = input("Enter a URL to scrape (or press enter for example.com): ") or "https://example.com"
    tool = CustomScrapperTool()
    result = tool._run(url=example_url)
    print("\nScraped Content:\n", result)
