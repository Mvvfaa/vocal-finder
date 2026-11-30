from __future__ import annotations

import time
from html import escape

import streamlit as st

from database.cache import Cache
from database.history import History
from services.query_generator import generate_queries
from services.result_processor import process_results
from services.url_parser import YouTubeURLParser
from services.youtube_search import YouTubeSearchError, YouTubeSearchService
from utils.config import get_config


st.set_page_config(
    page_title="Vocal Finder",
    page_icon="V",
    layout="wide",
    initial_sidebar_state="expanded",
)


def apply_styles() -> None:
    st.markdown(
        """
        <style>
        :root {
            --navy: #f0edff;
            --purple: #a894ff;
            --muted: #a5a9bd;
            --border: #343449;
            color-scheme: dark;
        }
        .stApp, [data-testid="stAppViewContainer"] {
            background: #101018;
            color: #eeedf5;
        }
        [data-testid="stHeader"] { background: #101018; }
        [data-testid="stToolbar"] { background: transparent; }
        [data-testid="stSidebar"] {
            background: #171722;
            border-right: 1px solid var(--border);
        }
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
            color: var(--navy);
        }
        [data-testid="stMarkdownContainer"], [data-testid="stText"] {
            color: #eeedf5;
        }
        [data-testid="stTextInput"] input {
            background: #20202d;
            color: #f4f2ff;
            border: 1px solid #3b3a51;
            border-radius: 12px;
        }
        [data-testid="stTextInput"] input:focus {
            border-color: #8d78ff;
            box-shadow: 0 0 0 1px #8d78ff;
        }
        [data-testid="stFormSubmitButton"] button {
            color: white;
            background: linear-gradient(135deg, #7658f5, #5938cf);
            border: 0;
            border-radius: 12px;
            font-weight: 700;
        }
        [data-testid="stFormSubmitButton"] button:hover {
            color: white;
            border: 0;
            background: #846bfa;
        }
        [data-testid="stAlert"] {
            background: #292436;
            color: #f1eaff;
        }
        [data-testid="stRadio"] label { color: #d7d4e5; }
        .brand {
            display:flex; align-items:center; gap:10px;
            font-size:22px; font-weight:800; color:var(--navy); margin:8px 0 2px;
        }
        .brand-mark {
            width:38px; height:38px; border-radius:11px;
            display:grid; place-items:center; color:white;
            background:linear-gradient(135deg,#7b61ff,#5533d8);
            box-shadow:0 8px 18px rgba(109,74,255,.20);
        }
        .brand-sub { color:var(--muted); font-size:13px; margin-bottom:28px; }
        .hero { text-align:center; padding:38px 0 18px; }
        .hero h1 { color:#f2efff; font-size:38px; margin-bottom:8px; }
        .hero p { color:var(--muted); font-size:17px; }
        .result-card {
            background:#1b1b28; border:1px solid #343449; border-radius:16px;
            padding:18px; margin:12px 0; box-shadow:0 8px 24px rgba(0,0,0,.18);
        }
        .result-layout { display:grid; grid-template-columns:180px 1fr; gap:18px; }
        .thumb { width:180px; height:102px; object-fit:cover; border-radius:10px; }
        .result-title { color:#b6a5ff; font-size:19px; font-weight:700; margin-bottom:5px; }
        .result-meta { color:var(--muted); font-size:13px; margin-bottom:8px; }
        .result-description { color:#c5c3d1; line-height:1.45; }
        .badge {
            display:inline-block; border-radius:999px; padding:5px 9px;
            font-size:12px; font-weight:700; margin-right:7px;
        }
        .badge-vocal { color:#d2c8ff; background:#352b56; }
        .badge-unverified { color:#c0bfcd; background:#30303e; }
        .badge-youtube { color:#ffb4ad; background:#492a30; }
        .open-link {
            display:inline-block; margin-top:11px; color:var(--purple)!important;
            font-weight:700; text-decoration:none;
        }
        .section-head { display:flex; justify-content:space-between; align-items:center; color:#f0edff; }
        @media (max-width:700px) {
            .hero h1 { font-size:28px; }
            .result-layout { grid-template-columns:1fr; }
            .thumb { width:100%; height:auto; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


apply_styles()

with st.sidebar:
    st.markdown(
        '<div class="brand"><div class="brand-mark">VF</div><div>Vocal Finder</div></div>'
        '<div class="brand-sub">Find vocal-only music on YouTube</div>',
        unsafe_allow_html=True,
    )
    page = st.radio("Navigation", ["Search", "History", "About"], label_visibility="collapsed")


config = get_config()
history = History(config.database_path)
cache = Cache(config.database_path)


if page == "History":
    st.markdown("## Search history")
    rows = history.get_recent()
    if not rows:
        st.info("No searches yet.")
    else:
        for row in rows:
            st.markdown(
                f"**{row['query']}** · {row['result_count']} results · {row['source']} "
                f"<br><small>{row['searched_at']}</small>",
                unsafe_allow_html=True,
            )
elif page == "About":
    st.markdown(
        """
        ## About Vocal Finder
        Vocal Finder helps you discover existing acapella, isolated vocal and vocal stem
        versions of songs on YouTube.

        This prototype does not extract vocals, separate tracks or verify audio. Results
        marked "Likely vocal-only" are classified only from title and description text.

        made by Muhammad Mustafa Nauman · [GitHub](https://github.com/Mvvfaa/vocal-finder)
        """
    )
else:
    st.markdown(
        '<div class="hero"><h1>Find Vocal-Only Versions of Your Favourite Songs</h1>'
        '<p>Search YouTube for acapellas, isolated vocals and vocal stems.</p></div>',
        unsafe_allow_html=True,
    )

    if "last_query" not in st.session_state:
        st.session_state.last_query = ""

    with st.form("search_form"):
        search_query = st.text_input(
            "Search",
            value=st.session_state.last_query,
            placeholder="Dave - Raindance (ft. Tems)",
            label_visibility="collapsed",
        )
        submitted = st.form_submit_button("Search", use_container_width=True)

    if submitted and search_query.strip():
        st.session_state.last_query = search_query.strip()
        started = time.perf_counter()
        cache_key = f"{search_query.strip().lower()}|YouTube"
        results = cache.get(cache_key)
        cache_status = "cached"
        errors: list[str] = []

        if results is None:
            cache_status = "live"
            search_text = search_query.strip()
            youtube_parser = YouTubeURLParser()
            video_id = youtube_parser.extract_video_id(search_text)

            if video_id:
                metadata = {}
                if config.youtube_api_key:
                    try:
                        metadata = YouTubeSearchService(config.youtube_api_key).get_video_metadata(video_id)
                    except YouTubeSearchError as exc:
                        errors.append(f"YouTube: {exc}")
                else:
                    errors.append("YouTube API key is missing. Add YOUTUBE_API_KEY to your .env file.")

                if metadata:
                    search_text = YouTubeURLParser.metadata_to_search_query(metadata)
                else:
                    search_text = ""
                    if not errors:
                        errors.append("The YouTube URL was valid, but metadata could not be retrieved.")

            youtube_results: list[dict] = []
            queries = generate_queries(search_text)

            if config.youtube_api_key:
                try:
                    youtube_results = YouTubeSearchService(config.youtube_api_key).search(
                        queries, max_results=12
                    )
                except YouTubeSearchError as exc:
                    errors.append(f"YouTube: {exc}")
            else:
                errors.append("YouTube API key is missing. Add YOUTUBE_API_KEY to your .env file.")

            results = process_results(youtube_results, search_text)
            if results:
                cache.set(cache_key, results)

        elapsed = time.perf_counter() - started
        history.add(search_query.strip(), len(results), "YouTube")

        for error in errors:
            st.warning(error)

        st.markdown(
            f'<div class="section-head"><div><strong>{len(results)}</strong> results'
            f'<span style="color:#8790a1"> · {elapsed:.2f}s · {cache_status}</span></div></div>',
            unsafe_allow_html=True,
        )

        sort_option = st.selectbox("Sort", ["Relevance", "Title"], label_visibility="collapsed")
        if sort_option == "Title":
            results = sorted(results, key=lambda item: item["title"].lower())

        if not results:
            if not errors:
                st.info("No matching vocal-only results were found. Try a shorter song and artist query.")
        else:
            for result in results:
                thumbnail = result.get("thumbnail")
                title = result["title"]
                description = result.get("description") or "No description provided."
                meta = result.get("channel") or "YouTube"
                published = result.get("published_at")
                if published:
                    meta = f"{meta} · {published[:10]}"

                vocal_status = result["vocal_status"]
                status_class = "badge-vocal" if vocal_status == "Likely vocal-only" else "badge-unverified"

                thumbnail_html = ""
                if thumbnail:
                    thumbnail_html = f'<img class="thumb" src="{escape(thumbnail, quote=True)}" alt="">'

                st.markdown(
                    '<div class="result-card">'
                    '<div class="result-layout">'
                    f'<div>{thumbnail_html}</div>'
                    '<div>'
                    f'<div class="result-title">{escape(title)}</div>'
                    f'<div class="result-meta">{escape(meta)}</div>'
                    '<span class="badge badge-youtube">YouTube</span>'
                    f'<span class="badge {status_class}">{vocal_status} · {result["match_score"]}% match</span>'
                    f'<div class="result-description">{escape(description)}</div>'
                    f'<a class="open-link" href="{escape(result["url"], quote=True)}" target="_blank" rel="noopener noreferrer">Open Link →</a>'
                    '</div></div></div>',
                    unsafe_allow_html=True,
                )
    elif submitted:
        st.warning("Enter a song name, artist, or YouTube URL to search.")
    else:
        st.markdown(
            '<div style="text-align:center;color:#a5a9bd;margin-top:70px;">'
            'Enter a query above to discover vocal-only versions'
            '</div>',
            unsafe_allow_html=True,
        )
