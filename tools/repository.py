import httpx
from typing import Optional
from .common import HEADERS

async def list_repositories() -> str:
    """
    List ALL repositories accessible by the configured token.
    """
    all_repos = []
    page = 1

    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            while True:
                response = await client.get(
                    "https://api.github.com/user/repos",
                    params={
                        "sort": "updated",
                        "per_page": 100,
                        "page": page,
                    },
                )
                response.raise_for_status()

                repos = response.json()
                if not repos:
                    break  # no more pages

                all_repos.extend(repos)
                page += 1

            return "\n".join(repo["full_name"] for repo in all_repos)

        except httpx.HTTPError as e:
            return f"Error listing repositories: {str(e)}"

async def search_repositories(query: str) -> str:
    """
    Search for repositories.
    """
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.get(
                "https://api.github.com/search/repositories",
                params={"q": query}
            )
            response.raise_for_status()
            data = response.json()
            return "\n".join([f"{item['full_name']} - {item.get('description', 'No description')}" for item in data.get("items", [])])
        except httpx.HTTPError as e:
            return f"Error searching repositories: {str(e)}"

async def create_repository(name: str, description: str = "", private: bool = False) -> str:
    """
    Create a new repository.
    """
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.post(
                "https://api.github.com/user/repos",
                json={
                    "name": name,
                    "description": description,
                    "private": private
                }
            )
            response.raise_for_status()
            repo = response.json()
            return f"Repository created: {repo['html_url']}"
        except httpx.HTTPError as e:
            return f"Error creating repository: {str(e)}"

async def fork_repository(owner: str, repo: str, organization: Optional[str] = None) -> str:
    """
    Fork a repository.
    """
    url = f"https://api.github.com/repos/{owner}/{repo}/forks"
    data = {}
    if organization:
        data["organization"] = organization
        
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.post(url, json=data)
            response.raise_for_status()
            fork = response.json()
            return f"Fork created: {fork['html_url']}"
        except httpx.HTTPError as e:
            return f"Error forking repository: {str(e)}"
