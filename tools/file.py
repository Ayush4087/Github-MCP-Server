import httpx
import base64
from typing import List, Dict, Optional
from .common import HEADERS

async def get_file_contents(repo_full_name: str, file_path: str) -> str:
    """Read the content of a file from a specific repository."""
    url = f"https://api.github.com/repos/{repo_full_name}/contents/{file_path}"
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.get(url)
            response.raise_for_status()
            content_data = response.json()
            
            if "download_url" in content_data and content_data["download_url"]:
                download_response = await client.get(content_data["download_url"])
                download_response.raise_for_status()
                return download_response.text
            elif "content" in content_data:
                return base64.b64decode(content_data["content"]).decode('utf-8')
            else:
                return "Could not retrieve file content."
        except httpx.HTTPError as e:
            return f"Error reading file: {str(e)}"

async def list_directory_contents(repo_full_name: str, path: str = "") -> str:
    """List contents of a directory in a repository."""
    url_path = f"/{path}" if path else ""
    url = f"https://api.github.com/repos/{repo_full_name}/contents{url_path}"
    
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            response = await client.get(url)
            response.raise_for_status()
            items = response.json()
            
            if not isinstance(items, list):
                return f"Path '{path}' points to a file, not a directory."
                
            output = []
            for item in items:
                type_suffix = "/" if item["type"] == "dir" else ""
                output.append(f"{item['name']}{type_suffix}")
            return "\n".join(output)
        except httpx.HTTPError as e:
            return f"Error listing directory: {str(e)}"

async def get_repository_tree(repo_full_name: str, branch: str = "main") -> str:
    """Get the full recursive file tree of a repository."""
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            branch_url = f"https://api.github.com/repos/{repo_full_name}/branches/{branch}"
            branch_resp = await client.get(branch_url)
            branch_resp.raise_for_status()
            tree_sha = branch_resp.json()["commit"]["commit"]["tree"]["sha"]
            
            tree_url = f"https://api.github.com/repos/{repo_full_name}/git/trees/{tree_sha}"
            tree_resp = await client.get(tree_url, params={"recursive": "1"})
            tree_resp.raise_for_status()
            tree_data = tree_resp.json()
            
            paths = []
            for item in tree_data.get("tree", []):
                type_prefix = "[DIR] " if item["type"] == "tree" else "[FILE] "
                paths.append(f"{type_prefix}{item['path']}")
            return "\n".join(paths)
        except httpx.HTTPError as e:
            return f"Error fetching tree: {str(e)}"

async def create_or_update_file(repo_full_name: str, file_path: str, content: str, message: str, branch: str = "main", sha: Optional[str] = None) -> str:
    """Create or update a single file."""
    url = f"https://api.github.com/repos/{repo_full_name}/contents/{file_path}"
    
    data = {
        "message": message,
        "content": base64.b64encode(content.encode('utf-8')).decode('utf-8'),
        "branch": branch
    }
    if sha:
        data["sha"] = sha
        
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            # If no sha provided, check if file exists to get sha (upsert)
            if not sha:
                try:
                    get_resp = await client.get(url, params={"ref": branch})
                    if get_resp.status_code == 200:
                        data["sha"] = get_resp.json()["sha"]
                except:
                    pass # File likely doesn't exist

            response = await client.put(url, json=data)
            response.raise_for_status()
            return f"File created/updated: {response.json()['content']['html_url']}"
        except httpx.HTTPError as e:
            return f"Error creating/updating file: {str(e)}"

async def push_files(repo_full_name: str, branch: str, files: Dict[str, str], message: str) -> str:
    """
    Push multiple files in a single commit.
    files: Dict where key is file path and value is content.
    """
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            # 1. Get latest commit SHA
            ref_url = f"https://api.github.com/repos/{repo_full_name}/git/refs/heads/{branch}"
            ref_resp = await client.get(ref_url)
            ref_resp.raise_for_status()
            latest_commit_sha = ref_resp.json()["object"]["sha"]
            
            # 2. Get tree SHA of latest commit
            commit_url = f"https://api.github.com/repos/{repo_full_name}/git/commits/{latest_commit_sha}"
            commit_resp = await client.get(commit_url)
            commit_resp.raise_for_status()
            base_tree_sha = commit_resp.json()["tree"]["sha"]
            
            # 3. Create tree
            tree_items = []
            for path, content in files.items():
                tree_items.append({
                    "path": path,
                    "mode": "100644",
                    "type": "blob",
                    "content": content
                })
            
            tree_url = f"https://api.github.com/repos/{repo_full_name}/git/trees"
            tree_payload = {
                "base_tree": base_tree_sha,
                "tree": tree_items
            }
            tree_resp = await client.post(tree_url, json=tree_payload)
            tree_resp.raise_for_status()
            new_tree_sha = tree_resp.json()["sha"]
            
            # 4. Create commit
            create_commit_url = f"https://api.github.com/repos/{repo_full_name}/git/commits"
            commit_payload = {
                "message": message,
                "tree": new_tree_sha,
                "parents": [latest_commit_sha]
            }
            create_commit_resp = await client.post(create_commit_url, json=commit_payload)
            create_commit_resp.raise_for_status()
            new_commit_sha = create_commit_resp.json()["sha"]
            
            # 5. Update reference
            update_ref_resp = await client.patch(ref_url, json={"sha": new_commit_sha})
            update_ref_resp.raise_for_status()
            
            return f"Successfully pushed {len(files)} files to {branch}."
            
        except httpx.HTTPError as e:
            return f"Error pushing files: {str(e)}"
