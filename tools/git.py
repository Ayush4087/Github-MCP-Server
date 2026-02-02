import httpx
from .common import HEADERS

async def list_commits(repo_full_name: str, branch: str = "main", limit: int = 100) -> str:
    """List commits for a repository."""
    commits = []
    page = 1
    per_page = 100

    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            while len(commits) < limit:
                response = await client.get(
                    f"https://api.github.com/repos/{repo_full_name}/commits",
                    params={
                        "sha": branch,
                        "per_page": per_page,
                        "page": page,
                    },
                )
                response.raise_for_status()

                data = response.json()
                if not data:
                    break

                commits.extend(data)
                page += 1

            formatted = []
            for c in commits[:limit]:
                sha = c["sha"][:7]
                msg = c["commit"]["message"].split("\n")[0]
                author = c["commit"]["author"]["name"]
                date = c["commit"]["author"]["date"]
                formatted.append(f"{sha} | {author} | {date} | {msg}")

            return "\n".join(formatted)

        except httpx.HTTPError as e:
            return f"Error listing commits: {str(e)}"

async def create_branch(repo_full_name: str, branch_name: str, from_branch: str = "main") -> str:
    """Create a new branch from an existing branch."""
    async with httpx.AsyncClient(headers=HEADERS) as client:
        try:
            # 1. Get SHA of from_branch
            ref_url = f"https://api.github.com/repos/{repo_full_name}/git/refs/heads/{from_branch}"
            ref_resp = await client.get(ref_url)
            ref_resp.raise_for_status()
            sha = ref_resp.json()["object"]["sha"]
            
            # 2. Create new ref
            create_url = f"https://api.github.com/repos/{repo_full_name}/git/refs"
            create_resp = await client.post(create_url, json={
                "ref": f"refs/heads/{branch_name}",
                "sha": sha
            })
            create_resp.raise_for_status()
            return f"Branch '{branch_name}' created from '{from_branch}'"
        except httpx.HTTPError as e:
            return f"Error creating branch: {str(e)}"
