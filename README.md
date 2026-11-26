# Vocal Finder

Vocal Finder is a Streamlit search prototype for discovering existing acapella,
isolated-vocal, and vocal-stem versions of songs on YouTube.
It does not separate, download, extract, or verify audio.

## Technology

- Python 3.10+
- Streamlit
- YouTube Data API v3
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
```

Obtain a YouTube API key from Google Cloud Console after enabling YouTube Data
API v3. Searches require this key.

The app remains usable without the key, but it will display a configuration
message instead of results.

## Run

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit. Search by song title, artist, song and
artist, or a YouTube URL. The search provider is YouTube.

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
