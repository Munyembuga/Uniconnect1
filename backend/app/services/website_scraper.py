import httpx
from bs4 import BeautifulSoup

from app.utils.text import sanitize_text


class WebsiteScraper:
    async def scrape(self, url: str) -> str:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.get(url)
            response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        for tag in soup(["script", "style", "noscript"]):
            tag.extract()

        text = soup.get_text(separator=" ")
        return sanitize_text(text)
