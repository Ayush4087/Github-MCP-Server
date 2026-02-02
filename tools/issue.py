import httpx
from typing import List, Optional
from .common import HEADERS

async def create_issue(repo_full_name: str, title: str, body: str = "", assignees: Optional[List[str]] = None, labels: Optional[List[str]] = None, milestone: Optional[int] = None) -> str:
    """Create an issue in a repository."""
    url = f"https://api.github.com/repos/{repo_full_name}/issues"
    data = {"title": title, "body": body}
    if assignees: data["assignees"] = assignees
    if labels: data["labels"] = labels
    if milestone: data["milestone"] = milestone
    
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.post(url, json=data)
            response.raise_for_status()
            issue = response.json()
            return f"Issue created: {issue['html_url']}"
        except httpx.HTTPError as e:
            return f"Error creating issue: {str(e)}"

async def list_issues(repo_full_name: str, state: str = "open", labels: Optional[str] = None, sort: str = "created", direction: str = "desc", since: Optional[str] = None) -> str:
    """List issues in a repository."""
    url = f"https://api.github.com/repos/{repo_full_name}/issues"
    params = {"state": state, "sort": sort, "direction": direction}
    if labels: params["labels"] = labels
    if since: params["since"] = since
    
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.get(url, params=params)
            response.raise_for_status()
            issues = response.json()
            if not issues: return "No issues found."
            
            output = []
            for issue in issues:
                output.append(f"#{issue['number']} {issue['title']} ({issue['state']})")
            return "\n".join(output)
        except httpx.HTTPError as e:
            return f"Error listing issues: {str(e)}"

async def update_issue(repo_full_name: str, issue_number: int, title: Optional[str] = None, body: Optional[str] = None, state: Optional[str] = None, labels: Optional[List[str]] = None, assignees: Optional[List[str]] = None, milestone: Optional[int] = None) -> str:
    """Update an issue."""
    url = f"https://api.github.com/repos/{repo_full_name}/issues/{issue_number}"
    data = {}
    if title: data["title"] = title
    if body: data["body"] = body
    if state: data["state"] = state
    if labels: data["labels"] = labels
    if assignees: data["assignees"] = assignees
    if milestone: data["milestone"] = milestone
    
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.patch(url, json=data)
            response.raise_for_status()
            issue = response.json()
            return f"Issue updated: {issue['html_url']}"
        except httpx.HTTPError as e:
            return f"Error updating issue: {str(e)}"

async def add_issue_comment(repo_full_name: str, issue_number: int, body: str) -> str:
    """Add a comment to an issue."""
    url = f"https://api.github.com/repos/{repo_full_name}/issues/{issue_number}/comments"
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.post(url, json={"body": body})
            response.raise_for_status()
            comment = response.json()
            return f"Comment added: {comment['html_url']}"
        except httpx.HTTPError as e:
            return f"Error adding comment: {str(e)}"

async def search_issues(query: str, sort: str = "created", order: str = "desc") -> str:
    """Search for issues."""
    url = "https://api.github.com/search/issues"
    params = {"q": query, "sort": sort, "order": order}
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            return "\n".join([f"#{item['number']} {item['title']} in {item['repository_url'].split('/')[-2]}/{item['repository_url'].split('/')[-1]}" for item in data.get("items", [])])
        except httpx.HTTPError as e:
            return f"Error searching issues: {str(e)}"

async def get_issue(repo_full_name: str, issue_number: int) -> str:
    """Get details of a specific issue."""
    url = f"https://api.github.com/repos/{repo_full_name}/issues/{issue_number}"
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.get(url)
            response.raise_for_status()
            issue = response.json()
            return f"Title: {issue['title']}\nState: {issue['state']}\nBody: {issue['body']}"
        except httpx.HTTPError as e:
            return f"Error getting issue: {str(e)}"
