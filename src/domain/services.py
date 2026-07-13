from urllib.parse import urlparse, parse_qs

class SearchQueryExtractor:
    @staticmethod
    def extract(url: str) -> str:
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            query_params = parse_qs(parsed.query)
            
            # Check standard search engines
            if any(engine in domain for engine in ["google.", "bing.com", "duckduckgo.com", "yahoo.com", "yandex.", "ecosia.org"]):
                if 'q' in query_params:
                    return query_params['q'][0]
                elif 'p' in query_params:
                    return query_params['p'][0]
                    
            # Check YouTube
            if "youtube.com" in domain:
                if "search_query" in query_params:
                    return query_params["search_query"][0]
        except Exception:
            pass
        return None
