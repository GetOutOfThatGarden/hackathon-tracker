# Hackathon Tracker

A Streamlit dashboard to track hackathons - deadlines and submissions - with scraping helpers, pandas tables, and local JSON storage.

## Stack

- `app.py` - Streamlit UI (password-gated dashboard, wide layout)
- `requirements.txt` - streamlit, requests, beautifulsoup4, pandas, lxml
- `start.sh` - one-command start (creates a venv, installs deps, runs Streamlit)
- `data/` - local JSON storage

## Run

```bash
./start.sh
```

> The dashboard is password-protected with a demo password hard-coded in `app.py` - change it before deploying anywhere public.

---

Free and open source. If it helped you, a ⭐ helps others find it - or support the work:

[![GitHub Sponsors](https://img.shields.io/badge/Sponsor-GitHub-ea4aaa?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/GetOutOfThatGarden)
