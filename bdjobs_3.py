import random
import time
import cloudscraper
import pandas as pd

# -----------------------------
# USER AGENTS
# -----------------------------
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) Gecko/20100101 Firefox/133.0",
]


# -----------------------------
# HEADERS
# -----------------------------
def get_headers():
    return {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "en-US,en;q=0.5",
        "Referer": "https://bdjobs.com/",
        "Origin": "https://bdjobs.com",
        "Connection": "keep-alive",
    }


# -----------------------------
# INITIALIZE SCRAPER
# -----------------------------
scraper = cloudscraper.create_scraper(
    browser={"browser": "firefox", "platform": "windows", "desktop": True}
)

URL = "https://api.bdjobs.com/Jobs/api/JobSearch/GetJobSearch"

base_params = {
    "location": "",
    "keyword": "",
    "pg": 1,
    "rpp": 50,  # Max results per page
    "isPro": "0",
    "ToggleJobs": "true",
    "isFresher": "false",
}

all_jobs = []
page = 1

# -----------------------------
# PAGINATION LOOP
# -----------------------------
while True:
    print(f"Fetching page {page}...")

    params = base_params.copy()
    params["pg"] = page

    try:
        response = scraper.get(
            URL,
            headers=get_headers(),
            params=params,
            timeout=20
        )

        if response.status_code != 200:
            print(f"Stopping execution. Server returned status code: {response.status_code}")
            break

        data = response.json()
        jobs = data.get("data", [])

        # The API sometimes returns None instead of an empty list when out of pages
        if not jobs:
            print("No more jobs found. Ending search pipeline.")
            break

        for job in jobs:
            if not isinstance(job, dict):
                continue

            all_jobs.append({
                "Job Title": job.get("jobTitle", "N/A"),
                "Company": job.get("companyName", "N/A"),
                "Location": job.get("jobLocation", "N/A"),
                "Vacancy": job.get("vacancy", "N/A"),
                "Experience": job.get("experience", "N/A"),
                "Salary": job.get("salary", "N/A"),
                "Deadline": job.get("deadline", "N/A"),
                "Job Nature": job.get("jobNature", "N/A"),
                "Job Level": job.get("jobLevel", "N/A"),
                "Apply URL": job.get("applyUrl", ""),
                "Job ID": job.get("jobId", "N/A"),
            })

        print(f"Successfully added {len(jobs)} jobs from page {page}.")
        page += 1
        time.sleep(1.5)  # Slightly increased delay to respect Cloudflare limits

    except Exception as e:
        print(f"An error occurred on page {page}: {e}")
        # Stop looping on network/parse errors to preserve whatever data was collected so far
        break

# -----------------------------
# SAVE EXCEL DATASET
# -----------------------------
if all_jobs:
    df = pd.DataFrame(all_jobs)
    df.to_excel("bdjobs_all_jobs.xlsx", index=False)
    print(f"\nExecution Finished. Saved {len(df)} jobs total to 'bdjobs_all_jobs.xlsx'")
else:
    print("\nPipeline finished with 0 records extracted. File not generated.")