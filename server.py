from mcp.server.fastmcp import FastMCP
from tools.repository import list_repositories, search_repositories, create_repository, fork_repository
from tools.file import get_file_contents, list_directory_contents, get_repository_tree, create_or_update_file, push_files
from tools.issue import create_issue, list_issues, update_issue, add_issue_comment, search_issues, get_issue
from tools.pull_request import (
    create_pull_request, list_pull_requests, get_pull_request, update_pull_request_branch,
    create_pull_request_review, merge_pull_request, get_pull_request_files,
    get_pull_request_status, get_pull_request_comments, get_pull_request_reviews
)
from tools.git import list_commits, create_branch
from tools.search import search_code, search_users

# Initialize FastMCP server
mcp = FastMCP("github-mcp-server", host="127.0.0.1", port=3333)

# Repository Tools
mcp.tool()(list_repositories)
mcp.tool()(search_repositories)
mcp.tool()(create_repository)
mcp.tool()(fork_repository)

# File Tools
mcp.tool()(get_file_contents)
mcp.tool()(list_directory_contents)
mcp.tool()(get_repository_tree)
mcp.tool()(create_or_update_file)
mcp.tool()(push_files)

# Issue Tools
mcp.tool()(create_issue)
mcp.tool()(list_issues)
mcp.tool()(update_issue)
mcp.tool()(add_issue_comment)
mcp.tool()(search_issues)
mcp.tool()(get_issue)

# Pull Request Tools
mcp.tool()(create_pull_request)
mcp.tool()(list_pull_requests)
mcp.tool()(get_pull_request)
mcp.tool()(update_pull_request_branch)
mcp.tool()(create_pull_request_review)
mcp.tool()(merge_pull_request)
mcp.tool()(get_pull_request_files)
mcp.tool()(get_pull_request_status)
mcp.tool()(get_pull_request_comments)
mcp.tool()(get_pull_request_reviews)

# Git Tools
mcp.tool()(list_commits)
mcp.tool()(create_branch)

# Search Tools
mcp.tool()(search_code)
mcp.tool()(search_users)

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
