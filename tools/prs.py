import httpx
from fastmcp import Context
from config import GITHUB_OWNER, GITHUB_REPO, MAX_FILES, MAX_DIFF_CHARS



async def list_open_prs (ctx: Context) -> list[dict]:
    """List all open pull requests in the configured repository."""
    client: httpx.AsyncClient = ctx.request_context.lifespan_context["github_client"]

    await ctx.info("Fetching open Pull requests from Github")

    response = await client.get(
        f"/repos/{GITHUB_OWNER}/{GITHUB_REPO}/pulls",
        params = {"state": "open", "per_page": 20},
    )
    response.raise_for_status()
    prs = response.json()

    await ctx.info(f"Found {len(prs)} open pull requests")

    return [
        {
            "number": pr["number"],
            "title": pr["title"],
            "author": pr["user"]["login"],
            "created_at": pr["created_at"],
            "url": pr["html_url"],
            "draft": pr["draft"],
            "changed_files": pr.get("changed_files", "unknown"),
        }
        for pr in prs
    ]

async def get_pr_diff(pr_number: int, ctx: Context) -> dict:
    """Get the file changes and diff for a specific pull request.
 
    Args:
        pr_number: The pull request number to retrieve the diff for.
    """
    client: httpx.AsyncClient = ctx.request_context.lifespan_context["github_client"]
    await ctx.info(f"Fetching diff for PR #{pr_number}")

    # Step 1: Initial call starts progress at 0%
    await ctx.report_progress(progress=0, total=100)

    response = await client.get(
        f"/repos/{GITHUB_OWNER}/{GITHUB_REPO}/pulls/{pr_number}/files",
    )
    response.raise_for_status()
    
    # Cap the files array to your maximum threshold
    files = response.json()[:MAX_FILES]
    total_files = len(files)

    # Step 2: Set progress to 20% once network data is fetched
    # If no files exist, jump straight to 100% to avoid division errors
    if total_files == 0:
        await ctx.report_progress(progress=100, total=100)
        return {"pr_number": pr_number, "total_files": 0, "files": []}
    
    await ctx.report_progress(progress=20, total=100)

    result = []
    for index, f in enumerate(files):
        patch = f.get("patch", "")
        result.append({
            "filename": f["filename"],
            "status": f["status"],
            "additions": f["additions"],
            "deletions": f["deletions"],
            "patch": patch[:MAX_DIFF_CHARS] if patch else "no diff available",
        })
        
        # Step 3: Scale the remaining 80% of progress across file iteration
        # Math: 20% baseline + (percentage of files done * 80% remaining budget)
        current_file_num = index + 1
        loop_progress = 20 + int((current_file_num / total_files) * 80)
        
        await ctx.report_progress(progress=loop_progress, total=100)

    return {
        "pr_number": pr_number,
        "total_files": len(files),
        "files":result,
    }

