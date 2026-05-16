from flask import Flask, render_template, request
import requests
import smtplib
import schedule
import time
import threading

app = Flask(__name__)

# 🔑 API KEY
API_KEY = "bcb5cc12a4msh9ff16c6a5da1e9dp167feejsnf76fdc2fd94b"

# 📧 EMAIL SETTINGS
EMAIL = "your_email@gmail.com"
APP_PASSWORD = "your_app_password"
TO_EMAIL = "receiver_email@gmail.com"

# 🔎 DEFAULT SEARCH (auto bot)
DEFAULT_KEYWORD = "driver"
DEFAULT_LOCATION = "chennai"

# 🧠 Load seen jobs
def load_seen_jobs():
    try:
        with open("seen_jobs.txt", "r") as f:
            return set(f.read().splitlines())
    except:
        return set()

# 💾 Save seen jobs
def save_seen_jobs(job_ids):
    with open("seen_jobs.txt", "a") as f:
        for job_id in job_ids:
            if job_id:
                f.write(job_id + "\n")

# 🔎 Fetch jobs (JSearch API)
def get_jobs(keyword, location):
    url = "https://jsearch.p.rapidapi.com/search"

    query = keyword
    if location:
        query = keyword + " " + location

    headers = {
        "X-RapidAPI-Key": API_KEY,
        "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
    }

    params = {
        "query": query,
        "page": "1",
        "num_pages": "1"
    }

    response = requests.get(url, headers=headers, params=params)

    data = response.json()

    jobs = []

    for job in data.get("data", []):
        jobs.append({
            "id": job.get("job_id"),
            "title": job.get("job_title") or "No Title",
            "company": job.get("employer_name") or "No Company",
            "location": job.get("job_city") or job.get("job_country") or "Not Available",
            "salary": job.get("job_salary") or "Not Disclosed",
            "link": job.get("job_apply_link") or "#"
        })

    return jobs

# 📧 Send email
def send_email(new_jobs):
    if not new_jobs:
        print("No new jobs ❌")
        return

    body = ""
    for job in new_jobs:
        body += f"{job['title']} - {job['company']}\n{job['location']}\n{job['link']}\n\n"

    message = f"Subject: 🔥 India Job Alert\n\n{body}"

    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(EMAIL, APP_PASSWORD)
    server.sendmail(EMAIL, TO_EMAIL, message)
    server.quit()

    print("Email sent ✅")

# 🤖 Background job
def job_task():
    print("Auto checking jobs...")

    seen = load_seen_jobs()
    jobs = get_jobs(DEFAULT_KEYWORD, DEFAULT_LOCATION)

    new_jobs = []
    new_ids = []

    for job in jobs:
        if job["id"] and job["id"] not in seen:
            new_jobs.append(job)
            new_ids.append(job["id"])

    send_email(new_jobs)
    save_seen_jobs(new_ids)

# ⏰ Scheduler
def run_scheduler():
    schedule.every(1).minutes.do(job_task)  # 👉 test
    while True:
        schedule.run_pending()
        time.sleep(60)

threading.Thread(target=run_scheduler, daemon=True).start()

# 🌐 UI
@app.route("/", methods=["GET", "POST"])
def index():
    jobs = []
    message = ""

    if request.method == "POST":
        keyword = request.form.get("keyword")
        location = request.form.get("location")

        jobs = get_jobs(keyword, location)

        if len(jobs) == 0:
            message = "❌ No jobs found"

    return render_template("index.html", jobs=jobs, message=message)

if __name__ == "__main__":
    app.run(debug=True)