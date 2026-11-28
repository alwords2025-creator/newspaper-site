# WEB-001 v2.0 - Multilingual Automatic Newspaper Website

## Features
- English, Hindi (हिन्दी) and Marathi (मराठी) language options.
- India, Top, Business and Technology sections.
- Publisher RSS images are extracted and shown with each story when available.
- Search, refresh, responsive mobile layout and dark-mode support.
- Indian Newspapers page with English/Hindi/Marathi links.
- Add your own newspaper link from the Newspapers page; custom links are saved in the browser.
- GitHub Actions updates news data every 30 minutes.

## Files
- `index.html` — multilingual news homepage.
- `newspapers.html` — Indian newspaper directory and link-add form.
- `feeds.json` — RSS sources and language mapping.
- `update_news.py` — fetches headlines, summaries, language and publisher images.
- `.github/workflows/update.yml` — scheduled updater.

## Run locally
```
python update_news.py
python -m http.server 8000
```
Open `http://localhost:8000`.

## Public-source note
News stories and images are supplied by publishers' RSS feeds where available. Keep attribution and original-story links. Check each publisher's RSS and image-use terms before commercial/public launch.
