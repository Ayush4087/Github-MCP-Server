import httpx
from typing import List, Optional, Dict, Any
from .common import HEADERS

async def create_pull_request(repo_full_name: str, title: str, head: str, base: str, body: Optional[str] = None, draft: bool = False, maintainer_can_modify: bool = True) -> str:
    """Create a pull request."""
    url = f"https://api.github.com/repos/{repo_full_name}/pulls"
    data = {"title": title, "head": head, "base": base, "draft": draft, "maintainer_can_modify": maintainer_can_modify}
    if body: data["body"] = body
    
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.post(url, json=data)
            response.raise_for_status()
            pr = response.json()
            return f"Pull Request created: {pr['html_url']}"
        except httpx.HTTPError as e:
            return f"Error creating PR: {str(e)}"

async def list_pull_requests(repo_full_name: str, state: str = "open", head: Optional[str] = None, base: Optional[str] = None, sort: str = "created", direction: str = "desc") -> str:
    """List pull requests."""
    url = f"https://api.github.com/repos/{repo_full_name}/pulls"
    params = {"state": state, "sort": sort, "direction": direction}
    if head: params["head"] = head
    if base: params["base"] = base
    
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.get(url, params=params)
            response.raise_for_status()
            prs = response.json()
            if not prs: return "No pull requests found."
            return "\n".join([f"#{pr['number']} {pr['title']} ({pr['state']})" for pr in prs])
        except httpx.HTTPError as e:
            return f"Error listing PRs: {str(e)}"

async def get_pull_request(repo_full_name: str, pr_number: int) -> str:
    """Get details of a pull request."""
    url = f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_number}"
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.get(url)
            response.raise_for_status()
            pr = response.json()
            return f"Title: {pr['title']}\nState: {pr['state']}\nURL: {pr['html_url']}\nBody: {pr['body']}"
        except httpx.HTTPError as e:
            return f"Error getting PR: {str(e)}"

async def update_pull_request_branch(repo_full_name: str, pr_number: int) -> str:
    """Update a pull request branch with the base branch."""
    url = f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_number}/update-branch"
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.put(url)
            response.raise_for_status()
            return "Branch update initiated."
        except httpx.HTTPError as e:
            return f"Error updating branch: {str(e)}"

async def create_pull_request_review(repo_full_name: str, pr_number: int, event: str = "COMMENT", body: Optional[str] = None, comments: Optional[List[Dict[str, Any]]] = None) -> str:
    """Create a review for a pull request."""
    url = f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_number}/reviews"
    data = {"event": event}
    if body: data["body"] = body
    if comments: data["comments"] = comments
    
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.post(url, json=data)
            response.raise_for_status()
            review = response.json()
            return f"Review created: {review['html_url']}"
        except httpx.HTTPError as e:
            return f"Error creating review: {str(e)}"

async def merge_pull_request(repo_full_name: str, pr_number: int, commit_title: Optional[str] = None, commit_message: Optional[str] = None, merge_method: str = "merge") -> str:
    """Merge a pull request."""
    url = f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_number}/merge"
    data = {"merge_method": merge_method}
    if commit_title: data["commit_title"] = commit_title
    if commit_message: data["commit_message"] = commit_message
    
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.put(url, json=data)
            response.raise_for_status()
            result = response.json()
            return f"Merge successful: {result['merged']}"
        except httpx.HTTPError as e:
            return f"Error merging PR: {str(e)}"

async def get_pull_request_files(repo_full_name: str, pr_number: int) -> str:
    """List files in a pull request."""
    url = f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_number}/files"
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.get(url)
            response.raise_for_status()
            files = response.json()
            return "\n".join([f"{f['filename']} ({f['status']})" for f in files])
        except httpx.HTTPError as e:
            return f"Error getting PR files: {str(e)}"

async def get_pull_request_status(repo_full_name: str, pr_number: int) -> str:
    """Get the status of a pull request (mergeable state)."""
    # This is essentially getting the PR details, which includes mergeable state
    url = f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_number}"
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.get(url)
            response.raise_for_status()
            pr = response.json()
            return f"Mergeable: {pr['mergeable']}\nState: {pr['mergeable_state']}"
        except httpx.HTTPError as e:
            return f"Error getting PR status: {str(e)}"

async def get_pull_request_comments(repo_full_name: str, pr_number: int) -> str:
    """Get comments on a pull request (review comments)."""
    # /pulls/:number/comments gets review comments on code.
    url = f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_number}/comments"
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.get(url)
            response.raise_for_status()
            comments = response.json()
            return "\n".join([f"{c['user']['login']}: {c['body']} (on {c['path']})" for c in comments])
        except httpx.HTTPError as e:
            return f"Error getting PR comments: {str(e)}"

async def get_pull_request_reviews(repo_full_name: str, pr_number: int) -> str:
    """Get reviews of a pull request."""
    url = f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_number}/reviews"
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.get(url)
            response.raise_for_status()
            reviews = response.json()
            return "\n".join([f"{r['user']['login']}: {r['state']} - {r.get('body', '')}" for r in reviews])
        except httpx.HTTPError as e:
            return f"Error getting PR reviews: {str(e)}"
