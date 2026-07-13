import unittest
from src.domain.entities import Browser, HistoryItem
from src.domain.ports import BrowserRepository
from src.application.use_cases import ListInstalledBrowsersUseCase, GetBrowsingHistoryUseCase, GetHistoryGroupedByDayUseCase

class MockBrowserRepository(BrowserRepository):
    def __init__(self, installed_browsers, history_items):
        self._installed = installed_browsers
        self._history = history_items

    def list_installed(self):
        return self._installed

    def list_history(self, limit: int = 100):
        return self._history[:limit]

class TestUseCases(unittest.TestCase):
    def setUp(self):
        self.browsers = [
            Browser(name="Chrome", path="/path/chrome", details="v1"),
            Browser(name="Safari", path="/path/safari", details="v2")
        ]
        self.history = [
            HistoryItem(url="https://google.com/search?q=test", title="Google", visit_time="2026-07-13 10:00:00", browser_name="Chrome"),
            HistoryItem(url="https://youtube.com", title="YouTube", visit_time="2026-07-13 10:05:00", browser_name="Chrome"),
            HistoryItem(url="https://news.ycombinator.com", title="Hacker News", visit_time="2026-07-12 18:00:00", browser_name="Safari")
        ]
        self.repo = MockBrowserRepository(self.browsers, self.history)

    def test_list_installed_browsers_use_case(self):
        use_case = ListInstalledBrowsersUseCase(self.repo)
        result = use_case.execute()
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0].name, "Chrome")
        self.assertEqual(result[1].name, "Safari")

    def test_get_browsing_history_use_case(self):
        use_case = GetBrowsingHistoryUseCase(self.repo)
        result = use_case.execute(limit=2)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0].title, "Google")
        self.assertEqual(result[1].title, "YouTube")

    def test_get_history_grouped_by_day_use_case(self):
        use_case = GetHistoryGroupedByDayUseCase(self.repo)
        result = use_case.execute()
        
        keys = list(result.keys())
        self.assertEqual(len(keys), 2)
        
        # July 13, 2026 is Monday (Понеділок)
        self.assertIn("2026-07-13", keys[0])
        self.assertIn("Понеділок", keys[0])
        self.assertEqual(len(result[keys[0]]), 2)
        
        # July 12, 2026 is Sunday (Неділя)
        self.assertIn("2026-07-12", keys[1])
        self.assertIn("Неділя", keys[1])
        self.assertEqual(len(result[keys[1]]), 1)

if __name__ == "__main__":
    unittest.main()
