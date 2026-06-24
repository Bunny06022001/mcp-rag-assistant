import re
from datetime import datetime, timedelta, timezone
import httpx
import asyncio
from typing import Optional,List,Dict,Any
from config.settings import RAPID_APIKEY
from mcp_instance import mcp
from config.settings import EMBEDDING_MODEL
from sklearn.metrics.pairwise import cosine_similarity
USD_TO_INR = 83          
LPA_DIVISOR = 100_000

EMAIL_REGEX = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")

def extract_email(text: str) -> Optional[str]:
    """Pull the first email address out of a job description, if any."""
    if not text:
        return None
    match = EMAIL_REGEX.search(text)
    return match.group(0) if match else None

def match_score(resume_text:str,job_text:str) -> float:
    """sentence embedings used to get matching score  """
    
    if not resume_text or not job_text:
        return 0.0
    try:
        resume_embeddings = EMBEDDING_MODEL.encode(resume_text)
        job_embeddings = EMBEDDING_MODEL.encode(job_text)
        similarity = cosine_similarity([resume_embeddings],[job_embeddings])
        return float(similarity[0][0])
    except Exception as e:
        print(f"[Embedding Error] {e}")
        return 0.00
def normalize_jsearch(job: Dict) -> Dict:

    description = job.get("job_description", "")
    min_salary = job.get("job_min_salary")
    max_salary = job.get("job_max_salary")

    salary_lpa = None

    if min_salary:
        salary_lpa = round(min_salary / LPA_DIVISOR, 2)

    return {
        "job_id": job.get("job_id"),

        "title": job.get("job_title"),

        "company": job.get("employer_name"),

        "location": job.get("job_location"),

        "remote": job.get("job_is_remote", False),

        "description": description,

        "apply_url": job.get("job_apply_link"),

        "posted_at": job.get("job_posted_at_datetime_utc"),

        "salary_lpa": salary_lpa,

        "contact_email": extract_email(description)
    }





async def search_jobs(
    roles: List[str],
locations: List[str],
remote: bool,
limit: int,
min_lpa: int,
max_days_old: int,
resume_text: str=""
) -> Dict[str, Any]:
    
    """
    Fetch raw jobs from JSearch using multiple roles and locations.
    Returns ranked +  filtered results.
    """
    
    if not RAPID_APIKEY:
        return {
            "total_fetched": 0,
            "total_returned": 0,
            "data": []
        }
    url = "https://jsearch.p.rapidapi.com/search"
    headers = {
        "X-RapidAPI-Key":  RAPID_APIKEY,
        "X-RapidAPI-Host": "jsearch.p.rapidapi.com",
    }
    
    all_jobs:List[Dict] = []
    async with httpx.AsyncClient(timeout=30) as client:
        
        for role in roles:
            for location in locations:
                params = {
                    "query": f"{role} in {location}",
                    "page": 1,
                    "num_pages": 1,
                    "remote_jobs_only": remote
                }
                try:
                    response = await client.get(
                        url=url,
                        params=params,
                        headers=headers
                    )
                    response.raise_for_status()
                    data = response.json().get('data',[])
                    all_jobs.extend(data)
                except Exception as e:
                    print(f"[JSearch error] role={role}, location={location} -> {e}")
                    continue
    normalized_jobs = [
    normalize_jsearch(job)
    for job in all_jobs
]
    
    filtered_jobs = filter_jobs(
    jobs=normalized_jobs,
    min_lpa=min_lpa,
    max_days_old=max_days_old
)
    ranked_jobs = rank_jobs(
    jobs=filtered_jobs,
    resume_text=resume_text,
    now=datetime.now(timezone.utc)
)
    final_jobs = ranked_jobs[:limit]
    print(final_jobs)
    
    return {
    "total_fetched": len(all_jobs),
    "total_returned": len(final_jobs),
    "jobs": final_jobs
}
    

from datetime import datetime


def rank_jobs(
    jobs: List[Dict],
    resume_text: str,
    now: datetime
) -> List[Dict]:

    scored_jobs = []

    for job in jobs:

        # -----------------------------
        # 1. Skills Match Score
        # -----------------------------
        skills_score = match_score(
            resume_text,
            f"{job.get('title', '')} {job.get('description', '')}"
        )

        # -----------------------------
        # 2. Salary Score
        # -----------------------------
        salary_score = 0.0

        salary = job.get("salary_lpa")

        if salary is not None:

            if salary >= 20:
                salary_score = 1.0

            elif salary >= 12:
                salary_score = 0.8

            elif salary >= 8:
                salary_score = 0.6

            elif salary >= 5:
                salary_score = 0.4

            else:
                salary_score = 0.2

        # -----------------------------
        # 3. Recency Score
        # -----------------------------
        recency_score = 0.0

        posted_at = job.get("posted_at")

        if posted_at:

            try:

                posted_date = datetime.fromisoformat(
                    posted_at.replace("Z", "+00:00")
                )

                age_days = (now - posted_date).days

                if age_days <= 3:
                    recency_score = 1.0

                elif age_days <= 7:
                    recency_score = 0.8

                elif age_days <= 15:
                    recency_score = 0.6

                elif age_days <= 30:
                    recency_score = 0.4

                else:
                    recency_score = 0.2

            except Exception:
                recency_score = 0.0

        # -----------------------------
        # 4. Final Weighted Score
        # -----------------------------
        final_score = (
            0.6 * skills_score +
            0.2 * salary_score +
            0.2 * recency_score
        )

        # -----------------------------
        # 5. Add Score To Job
        # -----------------------------
        job["score"] = round(final_score, 3)

        job["score_breakdown"] = {
            "skills": round(skills_score, 3),
            "salary": round(salary_score, 3),
            "recency": round(recency_score, 3)
        }

        scored_jobs.append(job)

    # -----------------------------
    # 6. Highest Score First
    # -----------------------------
    scored_jobs.sort(
        key=lambda job: job["score"],
        reverse=True
    )

    return scored_jobs

    
def filter_jobs(
    jobs: List[Dict],
    min_lpa: int,
    max_days_old: int
) -> List[Dict]:

    filtered_jobs = []

    for job in jobs:

        # -------------------------
        # Salary Filter
        # -------------------------

        salary = job.get("salary_lpa")

        if salary is not None:

            if salary < min_lpa:
                continue

        # -------------------------
        # Posted Date Filter
        # -------------------------

        posted_at = job.get("posted_at")

        if not posted_at:
            continue

        try:

            posted_date = datetime.fromisoformat(
                posted_at.replace("Z", "+00:00")
            )

            age_days = (
                datetime.now(timezone.utc)
                - posted_date
            ).days

            if age_days > max_days_old:
                continue

        except Exception:
            continue

        filtered_jobs.append(job)

    return filtered_jobs



if __name__ == "__main__":
    asyncio.run(search_jobs(
        roles=["python developer","ai/ml engineer"],
        locations=["hyderabad","chennai"],
        remote=False,
        limit=3,
        min_lpa=5,
        max_days_old=20,
        resume_text=""
    ))
    








