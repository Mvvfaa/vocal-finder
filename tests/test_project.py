import unittest

from database.cache import Cache
from database.history import History
from services.query_generator import generate_queries
from services.result_processor import normalize_url, process_results
from services.url_parser import YouTubeURLParser


class VocalFinderTests(unittest.TestCase):
    def test_url_parser_supports_youtube_forms(self):
        parser = YouTubeURLParser()
        self.assertEqual(
            parser.extract_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ"),
            "dQw4w9WgXcQ",
        )
        self.assertEqual(
            parser.extract_video_id("https://youtu.be/dQw4w9WgXcQ"),
            "dQw4w9WgXcQ",
        )

    def test_query_generator_limits_variations(self):
        queries = generate_queries("Dave - Raindance (ft. Tems)")
        self.assertEqual(len(queries), 4)
        self.assertIn("acapella", queries[0])

    def test_duplicate_processing(self):
        results = [
            {
                "title": "Dave - Raindance Acapella",
                "description": "Official isolated vocals",
                "url": "https://youtu.be/dQw4w9WgXcQ",
                "source": "YouTube",
                "thumbnail": None,
                "channel": "Dave",
                "published_at": None,
            },
            {
                "title": "Dave - Raindance Acapella",
                "description": "Official isolated vocals",
                "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "source": "YouTube",
                "thumbnail": None,
                "channel": "Dave",
                "published_at": None,
            },
        ]
        processed = process_results(results, "Dave - Raindance")
        self.assertEqual(len(processed), 1)
        self.assertEqual(processed[0]["vocal_status"], "Likely vocal-only")

    def test_url_normalization(self):
        self.assertEqual(
            normalize_url("https://youtu.be/dQw4w9WgXcQ"),
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        )

    def test_history_and_cache_round_trip(self):
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as file:
            database_path = file.name

        history = History(database_path)
        history.add("Dave Raindance", 3, "All")
        rows = history.get_recent()
        self.assertEqual(rows[0]["query"], "Dave Raindance")

        cache = Cache(database_path)
        data = [{"title": "Test", "match_score": 80}]
        cache.set("test-key", data)
        self.assertEqual(cache.get("test-key"), data)


if __name__ == "__main__":
    unittest.main()
