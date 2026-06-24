from mcp_instance import mcp
import os
from tools.job_tools import search_jobs
from database.db_tools import (
    save_job,
    list_jobs,
    delete_job
)
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"

    
@mcp.tool()
def save_job_tool(
    title: str,
    company: str,
    url: str
):
    job_id = save_job(
        title=title,
        company=company,
        url=url
    )

    return {
        "success": True,
        "message": "Job saved",
        "job_id": job_id
    }

@mcp.tool()
def list_jobs_tool():

    jobs = list_jobs()

    return {
        "success": True,
        "count": len(jobs),
        "data": jobs
    }

@mcp.tool()
def delete_job_tool(job_id: int):

    result = delete_job(job_id)

    return {
        "success": result,
        "message": (
            f"Job {job_id} deleted"
            if result
            else f"Job {job_id} not found"
        )
    }

@mcp.tool()
async def search_jobs_tool(
    roles: list[str],
    locations: list[str],
    remote: bool = False,
    limit: int = 5,
    min_lpa: int = 0,
    max_days_old: int = 20,
    resume_text: str = ""
):
    """
    Search jobs and rank them and list the results it fetched acording to user requierements
    """

    result = await search_jobs(
        roles=roles,
        locations=locations,
        remote=remote,
        limit=limit,
        min_lpa=min_lpa,
        max_days_old=max_days_old,
        resume_text=resume_text
    )

    return {
        "success": True,
        "count": result["total_returned"],
        "data": result["jobs"]
    }

if __name__ == "__main__":
    mcp.run(
        transport="streamable-http"
    )