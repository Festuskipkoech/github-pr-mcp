import httpx
from fastmcp import Context
from config import GITHUB_OWNER, GITHUB_REPO

async def get_pr_comments(pr_number: int, ctx: Context) -> list[dict]:
    """Get all review comments on a specific pull request.

    Args:
        pr_number: The pull request number to retrieve comments for.
    """
    client: httpx.AsyncClient = ctx.request_context.lifespan_context["github_client"]

    await ctx.info(f"Fetching comments for PR #{pr_number}")

    response = await client.get(
        f"/repos/{GITHUB_OWNER}/{GITHUB_REPO}/pulls/{pr_number}/comments",
    )
    response.raise_for_status()

    comments = response.json()

    return [
        {
            "id": c["id"],
            "author": c["user"]["login"],
            "body": c["body"],
            "path": c.get("path"),
            "created_at": c["created_at"],
        }
        for c in comments
    ]

async def post_review_comment(
    pr_number: int,
    body: str,
    path: str,
    line: int,
    ctx: Context,
) -> dict:
    """Post an inline comment on a specific file and line via a review submission.

    Args:
        pr_number: The pull request number to comment on.
        body: The text content of the comment.
        path: The relative file path to comment on.
        line: The line number in the file to attach the comment to.
    """
    client: httpx.AsyncClient = ctx.request_context.lifespan_context["github_client"]

    await ctx.info(f"Posting inline review comment on PR #{pr_number}")

    response = await client.post(
        f"/repos/{GITHUB_OWNER}/{GITHUB_REPO}/pulls/{pr_number}/reviews",
        json={
            "event": "COMMENT",
            "body": "",
            "comments": [
                {
                    "path": path,
                    "line": line,
                    "body": body,
                }
            ],
        },
    )

    if not response.is_success:
        error_detail = response.json()
        raise ValueError(f"GitHub API error {response.status_code}: {error_detail}")

    result = response.json()
    return {
        "review_id": result["id"],
        "url": result["html_url"],
        "state": result["state"],
        "comments_submitted": len(result.get("body", "")),
    }

async def approve_pr(pr_number: int, message: str, ctx: Context) -> dict:
    """Approve a pull request, optionally with a review message.

    Args:
        pr_number: The pull request number to approve.
        message: An optional message to include with the approval.
    """
    client: httpx.AsyncClient = ctx.request_context.lifespan_context["github_client"]

    await ctx.info(f"Approving PR #{pr_number}")

    response = await client.post(
        f"/repos/{GITHUB_OWNER}/{GITHUB_REPO}/pulls/{pr_number}/reviews",
        json={"event": "APPROVE", "body": message},
    )

    if not response.is_success:
        error_detail = response.json()
        raise ValueError(f"GitHub API error {response.status_code}: {error_detail}")

    return {"status": "approved", "pr_number": pr_number}

async def request_changes(pr_number: int, message: str, ctx: Context) -> dict:
    """Request changes on a pull request with a review message.

    Args:
        pr_number: The pull request number to request changes on.
        message: The review message explaining what changes are needed.
    """
    client: httpx.AsyncClient = ctx.request_context.lifespan_context["github_client"]

    await ctx.info(f"Requesting changes on PR #{pr_number}")

    response = await client.post(
        f"/repos/{GITHUB_OWNER}/{GITHUB_REPO}/pulls/{pr_number}/reviews",
        json={"event": "REQUEST_CHANGES", "body": message},
    )

    if not response.is_success:
        error_detail = response.json()
        raise ValueError(f"GitHub API error {response.status_code}: {error_detail}")

    return {"status": "changes_requested", "pr_number": pr_number}