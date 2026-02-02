# GitHub MCP Server - Usage Guide

This server provides 5 tools to interact with GitHub repositories. Below is a list of capabilities and example questions you can ask your agent to trigger these tools.

## 1. List Repositories

**Tool:**

list_repositories **Function:** Lists all GitHub repositories accessible with your token. **Args:** None

**Example Questions:**

* "What repositories do I have access to?"
* "List all my GitHub repos."
* "Show me my projects."

---

## 2. List Directory Contents

**Tool:**

list_directory_contents **Function:** Shows files and folders inside a specific directory. useful for exploring step-by-step. **Args:**

* `repo_full_name`: (e.g., "owner/repo")
* `path`: (Optional, default is root)

**Example Questions:**

* "What files are in the root of `facebook/react`?"
* "Show me the contents of the `src` folder in `my-username/my-project`."
* "List the files in `components/ui` directory."

---

## 3. Get Repository Tree

**Tool:**

get_repository_tree **Function:** Retrieves the *entire* file structure of the repository recursively. Good for getting a "map" of the whole project. **Args:**

* `repo_full_name`: (e.g., "owner/repo")
* `branch`: (Optional, default "main")

**Example Questions:**

* "Show me the full file structure of `openai/gym`."
* "Give me a tree view of the entire repository."
* "Map out all files in this repo."

---

## 4. Read Repository File

**Tool:**

read_repository_file **Function:** Reads the actual text content of a specific file. **Args:**

* `repo_full_name`: (e.g., "owner/repo")
* `file_path`: Path to the file (e.g., "src/main.py")

**Example Questions:**

* "Read `README.md` from `microsoft/vscode`."
* "What is the code inside

  server.py?"
* "Display the contents of `package.json`."

---

## 5. Search Code

**Tool:**

search_code **Function:** detailed code search across repositories directly via GitHub API. **Args:**

* `query`: Search term (e.g., "filename:server.py" or "def my_func")

**Example Questions:**

* "Find all files with `FastMCP` in my repos."
* "Search for `def calculate_total` in the codebase."
* "Where is the `LoginComponent` defined?"
