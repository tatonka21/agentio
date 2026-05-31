"""
Web Search Tool - Allows agents to search the web for research.
Uses DuckDuckGo (no API key needed) for free web search.
"""
import aiohttp
import asyncio
from typing import List, Dict, Optional
from bs4 import BeautifulSoup

class WebSearch:
    """Web search and content extraction tool using DuckDuckGo."""

    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"
        }

    async def search(self, query: str, max_results: int = 5) -> List[Dict]:
        """Search the web using DuckDuckGo HTML search."""
        url = f"https://html.duckduckgo.com/html/?q={query}"
        results = []

        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(url, headers=self.headers, timeout=15) as resp:
                    if resp.status == 200:
                        html = await resp.text()
                        soup = BeautifulSoup(html, "html.parser")
                        for result in soup.select(".result")[:max_results]:
                            title_el = result.select_one(".result__title a")
                            snippet_el = result.select_one(".result__snippet")
                            if title_el:
                                results.append({
                                    "title": title_el.get_text(strip=True),
                                    "url": title_el.get("href", ""),
                                    "snippet": snippet_el.get_text(strip=True) if snippet_el else ""
                                })
            except Exception as e:
                results.append({"error": f"Search failed: {str(e)}"})

        return results

    async def extract_text(self, url: str, max_chars: int = 3000) -> str:
        """Extract readable text content from a URL."""
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(url, headers=self.headers, timeout=15) as resp:
                    if resp.status == 200:
                        html = await resp.text()
                        soup = BeautifulSoup(html, "html.parser")

                        # Remove script/style tags
                        for tag in soup(["script", "style", "nav", "footer", "header"]):
                            tag.decompose()

                        # Get text from paragraphs and headings
                        text_parts = []
                        for tag in soup.find_all(["p", "h1", "h2", "h3", "h4", "li"]):
                            text = tag.get_text(strip=True)
                            if text and len(text) > 20:
                                text_parts.append(text)

                        full_text = "\n\n".join(text_parts)
                        return full_text[:max_chars]
                    return f"Error: HTTP {resp.status}"
            except Exception as e:
                return f"Error extracting text: {str(e)}"

    async def search_and_extract(self, query: str, max_results: int = 3) -> List[Dict]:
        """Search and extract content from top results."""
        results = await self.search(query, max_results)
        enriched = []

        for r in results:
            if "error" in r:
                enriched.append(r)
                continue

            content = await self.extract_text(r.get("url", ""))
            enriched.append({
                "title": r.get("title", ""),
                "url": r.get("url", ""),
                "snippet": r.get("snippet", ""),
                "content": content
            })
            await asyncio.sleep(0.5)  # Be polite between requests

        return enriched

    async def search_multiple_queries(self, queries: List[str]) -> Dict[str, List[Dict]]:
        """Search multiple queries in parallel."""
        tasks = [self.search(q) for q in queries]
        results = await asyncio.gather(*tasks)
        return {q: r for q, r in zip(queries, results)}