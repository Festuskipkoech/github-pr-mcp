from contextlib import asynccontextmanager
from typing import AsyncIterator

import httpx
from fastmcp import FastMCP
 
from config import GITHUB_BASE_URL, GITHUB_HEADERS, REQUEST_TIMEOUT
from tools.prs import list_open_prs, get_pr_diff
from tools.reviews import get_pr_comments, post_review_comment, approve_pr, request_changes

@asynccontextmanager
async def lifespan(mcp: FastMCP) -> AsyncIterator[dict]:
    async with httpx.AsyncClient(
        base_url=GITHUB_BASE_URL,
        headers=GITHUB_HEADERS,
        timeout=REQUEST_TIMEOUT,
    ) as client:
        yield {"github_client": client}

mcp = FastMCP(
    "GitHub PR Review Server",
    instructions=(
        "Provides tools to list, review, comment on, approve, and request changes "
        "on GitHub pull requests. Always call list_open_prs first to discover "
        "available PRs before calling any other tool."
    ),
    lifespan=lifespan,
)

mcp.tool(list_open_prs)
mcp.tool(get_pr_diff)
mcp.tool(get_pr_comments)
mcp.tool(post_review_comment)
mcp.tool(approve_pr)
mcp.tool(request_changes)


if __name__ == "__main__":
    mcp.run()