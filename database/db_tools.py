
from database.db import SessionLocal
from database.models import Savedjob
from database.models import ParentChunk


from typing import Dict, Any

def save_job(title: str, company: str, url: str) -> Dict[str, Any]:
    """
    Save a job into Supabase and return job details.
    """

    db = SessionLocal()

    job = Savedjob(
        title=title,
        company=company,
        url=url
    )

    db.add(job)
    db.commit()
    db.refresh(job)

    db.close()

    return {
        "success": True,
        "data": {
            "job_id": job.id,
            "title": job.title,
            "company": job.company,
            "url": job.url
        },
        "message": "Job saved successfully"
    }


def list_jobs() -> Dict[str, Any]:
    """
    Fetch all saved jobs from Supabase.
    """

    db = SessionLocal()

    jobs = db.query(Savedjob).all()

    db.close()

    # convert ORM objects → clean JSON
    result = []

    for job in jobs:
        result.append({
            "job_id": job.id,
            "title": job.title,
            "company": job.company,
            "url": job.url
        })

    return {
        "success": True,
        "count": len(result),
        "data": result
    }



def delete_job(job_id: int) -> Dict[str, Any]:
    """
    Delete a saved job by its ID.
    """

    db = SessionLocal()

    # find job first
    job = db.query(Savedjob).filter(Savedjob.id == job_id).first()

    if not job:
        db.close()
        return {
            "success": False,
            "message": f"Job with id {job_id} not found"
        }

    db.delete(job)
    db.commit()
    db.close()

    return {
        "success": True,
        "message": f"Job {job_id} deleted successfully"
    }
    
def save_parent_chunks(
    parents: list
):

    db = SessionLocal()

    try:

        rows = []

        for parent in parents:

            rows.append(
                ParentChunk(
                    parent_id=parent.parent_id,
                    doc_id=parent.doc_id,
                    source=parent.source,
                    text=parent.text
                )
            )

        db.add_all(rows)

        db.commit()

    finally:

        db.close()

def get_parent_chunk(
    parent_id: str
):

    db = SessionLocal()

    try:

        return (
            db.query(ParentChunk)
            .filter(
                ParentChunk.parent_id == parent_id
            )
            .first()
        )

    finally:

        db.close()

def get_parent_chunks(
    parent_ids: list[str]
):

    db = SessionLocal()

    try:

        return (
            db.query(ParentChunk)
            .filter(
                ParentChunk.parent_id.in_(
                    parent_ids
                )
            )
            .all()
        )

    finally:

        db.close()