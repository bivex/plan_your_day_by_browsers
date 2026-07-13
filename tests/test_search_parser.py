import unittest
from src.domain.services import SearchQueryExtractor

class TestSearchQueryExtractor(unittest.TestCase):
    def test_google_search_extraction(self):
        url = "https://www.google.com/search?q=AI+Smart+Glasses+XG88Pro&oq=AI+Smart+Glasses+XG88Pro"
        query = SearchQueryExtractor.extract(url)
        self.assertEqual(query, "AI Smart Glasses XG88Pro")

    def test_youtube_search_extraction(self):
        url = "https://www.youtube.com/results?search_query=Where+Do+I+Get+Money%3F"
        query = SearchQueryExtractor.extract(url)
        self.assertEqual(query, "Where Do I Get Money?")

    def test_bing_search_extraction(self):
        url = "https://www.bing.com/search?q=Python+Hexagonal+Architecture"
        query = SearchQueryExtractor.extract(url)
        self.assertEqual(query, "Python Hexagonal Architecture")

    def test_yahoo_search_extraction(self):
        url = "https://search.yahoo.com/search?p=Domain+Driven+Design"
        query = SearchQueryExtractor.extract(url)
        self.assertEqual(query, "Domain Driven Design")

    def test_non_search_url(self):
        url = "https://github.com/trending"
        query = SearchQueryExtractor.extract(url)
        self.assertIsNone(query)

    def test_malformed_url(self):
        url = "not_a_valid_url"
        query = SearchQueryExtractor.extract(url)
        self.assertIsNone(query)

if __name__ == "__main__":
    unittest.main()
