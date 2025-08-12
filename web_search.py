import os
import requests
from typing import List, Dict

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

class SearchAgent:
    def __init__(self, search_api_key: str = TAVILY_API_KEY):
        self.api_key = search_api_key

    def run_search(self, user_query: str, site_filters: List[str] = None) -> List[Dict]:
        """
        Uses Tavily to search the web and return shopping-related results.
        Filters by shopping domains if provided.
        """
        headers = {"Authorization": f"Bearer {self.api_key}"}
        base_url = "https://api.tavily.com/search"

        # Construct query
        query = user_query
        if site_filters:
            query += " site:" + " OR site:".join(site_filters)

        payload = {
            "query": query,
            "max_results": 15,
            "include_images": True,
        }

        response = requests.post(base_url, json=payload, headers=headers)
        response.raise_for_status()
        raw_results = response.json().get("results", [])

        return self._process_results(raw_results)

    def _process_results(self, results: List[Dict]) -> List[Dict]:
        """
        Clean up results and return 9 item dicts with title, price (if any), image, and source url.
        """
        clean_results = []
        for item in results:
            if not item.get("image_url"):
                continue

            clean_results.append({
                "title": item.get("title", "No title"),
                "image_url": item.get("image_url"),
                "url": item.get("url"),
                "source": item.get("source", "")
            })

            if len(clean_results) == 9:
                break

        return clean_results