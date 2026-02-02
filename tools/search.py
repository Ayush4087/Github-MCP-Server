import httpx
from .common import HEADERS

async def search_code(query: str) -> str:
    """Search for code in repositories."""
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.get(
                "https://api.github.com/search/code",
                params={"q": query, "per_page": 5}
            )
            response.raise_for_status()
            results = response.json()
            
            if "items" not in results:
                return "No results found."
                
            formatted_results = []
            for item in results["items"]:
                repo_name = item["repository"]["full_name"]
                file_path = item["path"]
                formatted_results.append(f"{repo_name}: {file_path}")
            
            return "\n".join(formatted_results)
        except httpx.HTTPError as e:
            return f"Error searching code: {str(e)}"

async def search_users(query: str) -> str:
    """Search for users."""
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.get(
                "https://api.github.com/search/users",
                params={"q": query, "per_page": 5}
            )
            response.raise_for_status()
            results = response.json()
            return "\n".join([f"{u['login']} ({u['html_url']})" for u in results.get("items", [])])
        except httpx.HTTPError as e:
            return f"Error searching users: {str(e)}"
