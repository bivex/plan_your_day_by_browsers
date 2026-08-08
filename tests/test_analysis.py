import unittest
from datetime import datetime, timedelta
from src.domain.entities import Browser, HistoryItem
from src.domain.ports import BrowserRepository
from src.domain.services import ActivityCategorizer, SearchQueryExtractor
from src.application.use_cases import AnalyzeRecentActivityUseCase

class MockBrowserRepository(BrowserRepository):
    def __init__(self, history_items):
        self._history = history_items

    def list_installed(self):
        return [Browser(name="Safari", path="/path", details="details")]

    def list_history(self, limit: int = 100):
        return self._history[:limit]

class TestActivityCategorizer(unittest.TestCase):
    def test_domain_extraction(self):
        self.assertEqual(ActivityCategorizer.extract_domain("https://www.github.com/bivex/test"), "github.com")
        self.assertEqual(ActivityCategorizer.extract_domain("http://chatgpt.com/c/123"), "chatgpt.com")

    def test_categorization(self):
        self.assertEqual(ActivityCategorizer.categorize("https://chatgpt.com"), "🤖 AI & Code Assistants")
        self.assertEqual(ActivityCategorizer.categorize("https://github.com/bivex"), "💻 Dev & Technical Docs")
        self.assertEqual(ActivityCategorizer.categorize("https://www.google.com/search?q=test"), "🔍 Search Engines")
        self.assertEqual(ActivityCategorizer.categorize("https://youtube.com/watch?v=123"), "📺 Media & Streaming")
        self.assertEqual(ActivityCategorizer.categorize("https://t.me/telegram"), "💬 Social & Messaging")
        self.assertEqual(ActivityCategorizer.categorize("https://en.wikipedia.org/wiki/Python"), "📰 News & Articles")

class TestAnalyzeRecentActivityUseCase(unittest.TestCase):
    def setUp(self):
        now = datetime.now()
        yesterday = now - timedelta(days=1)
        three_days_ago = now - timedelta(days=3)

        self.history = [
            HistoryItem(
                url="https://github.com/bivex/yday-wtf",
                title="GitHub Repo",
                visit_time=now.strftime("%Y-%m-%d %H:%M:%S"),
                browser_name="Safari"
            ),
            HistoryItem(
                url="https://chatgpt.com",
                title="ChatGPT",
                visit_time=yesterday.strftime("%Y-%m-%d 14:30:00"),
                browser_name="Safari"
            ),
            HistoryItem(
                url="https://google.com/search?q=python+sqlite",
                title="Google Search",
                visit_time=yesterday.strftime("%Y-%m-%d 10:15:00"),
                browser_name="Safari"
            ),
            HistoryItem(
                url="https://oldnews.com",
                title="Old Item",
                visit_time=three_days_ago.strftime("%Y-%m-%d 12:00:00"),
                browser_name="Safari"
            )
        ]
        self.repo = MockBrowserRepository(self.history)
        self.use_case = AnalyzeRecentActivityUseCase(self.repo)

    def test_analyze_recent_activity_time_filtering(self):
        summary = self.use_case.execute()
        self.assertEqual(summary.total_visits, 3)
        self.assertIn("💻 Dev & Technical Docs", summary.categories)
        self.assertIn("🤖 AI & Code Assistants", summary.categories)
        self.assertIn("🔍 Search Engines", summary.categories)
        self.assertEqual(len(summary.search_queries), 1)
        self.assertEqual(summary.search_queries[0]["query"], "python sqlite")

if __name__ == "__main__":
    unittest.main()
