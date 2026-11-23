# Vocal Finder

Vocal Finder is a Streamlit search prototype for discovering existing acapella,
isolated-vocal, and vocal-stem versions of songs on YouTube and across the web.
It does not separate, download, extract, or verify audio.

## Technology

- Python 3.10+
- Streamlit
- YouTube Data API v3
- Brave Search API
- SQLite
- RapidFuzz
- python-dotenv

## Setup

1. Create and activate a virtual environment.

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

2. Copy `.env.example` to `.env`, then add credentials:

```env
YOUTUBE_API_KEY=your_youtube_api_key
BRAVE_API_KEY=your_brave_api_key
```

You can obtain:
- A YouTube API key from Google Cloud Console by enabling YouTube Data API v3.
- A Brave API key from the Brave Search API dashboard.

Both keys are optional when only testing the interface, but searches require the
key for each selected provider.

## Run

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit. Search by song title, artist, song and
artist, or a YouTube URL. Use All, YouTube, or Web to choose providers.

## Project structure

- `app.py` - Streamlit interface
- `services/` - provider integrations, query generation, URL parsing, ranking
- `database/` - SQLite history and result cache
- `utils/` - configuration and text helpers

## SQLite data

The app stores data in `vocal_finder.db`:
- Search history
- Cached normalized results for 24 hours

## Limitations

- Vocal-only status is keyword-based; it is not verified audio analysis.
- API availability and quota affect results.
- Search quality depends on provider metadata and API query limits.
- This prototype does not extract or play audio itself.
