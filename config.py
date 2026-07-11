import os
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN: str = os.environ["GITHUB_TOKEN"]
GITHUB_OWNER: str = os.environ["GITHUB_OWNER"]
GITHUB_REPO: str = os.environ["GITHUB_REPO"]

GITHUB_BASE_URL: str = "https://api.github.com"
GITHUB_HEADERS: dict = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2026-03-10",
}

REQUEST_TIMEOUT: float = 15.0
MAX_DIFF_CHARS: int = 3000
MAX_FILES: int = 10
