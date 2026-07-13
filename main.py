import sys
from urllib.parse import urlparse, parse_qs
from src.infrastructure.adapters.factory import get_browser_repository
from src.application.use_cases import ListInstalledBrowsersUseCase, GetBrowsingHistoryUseCase, GetHistoryGroupedByDayUseCase

def extract_search_query(url: str) -> str:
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

def main():
    print(f"Detecting installed browsers on {sys.platform.upper()} (Hexagonal DDD Architecture)...")
    
    # 1. Initialize the adapter (Port Implementation)
    browser_repo = get_browser_repository()
    
    # 2. Execute browser listing Use Case
    list_browsers_use_case = ListInstalledBrowsersUseCase(browser_repo)
    browsers = list_browsers_use_case.execute()
    
    if browsers:
        print(f"\n=== Found {len(browsers)} installed browser(s) ===")
        for i, browser in enumerate(browsers, 1):
            print(f"{i}. {browser.name}")
            print(f"   Path: {browser.path}")
            print(f"   Details: {browser.details}")
        print()
    else:
        print("\nNo browsers found or unsupported platform.")
        return

    # 3. Execute browsing history Use Case (Grouped by Day)
    print("Reading browsing history (grouped by day of the week)...")
    get_grouped_history_use_case = GetHistoryGroupedByDayUseCase(browser_repo)
    grouped_history = get_grouped_history_use_case.execute(limit=150)
    
    if grouped_history:
        print("\n=== Browsing History Grouped by Day ===")
        for day_name, items in grouped_history.items():
            print(f"\n📅 {day_name} — {len(items)} візитів:")
            for i, item in enumerate(items[:8], 1):  # Show top 8 per day
                title = item.title if item.title else "(No Title)"
                time_only = item.visit_time.split()[1] if len(item.visit_time.split()) > 1 else item.visit_time
                print(f"  {i}. [{item.browser_name}] {time_only} | {title}")
                print(f"     URL: {item.url}")
            if len(items) > 8:
                print(f"  ... та ще {len(items) - 8} візитів")
        
        # 4. Extract and show search queries specifically from all history
        # Let's get raw history to extract queries
        get_history_use_case = GetBrowsingHistoryUseCase(browser_repo)
        history = get_history_use_case.execute(limit=200)
        
        search_queries = []
        for item in history:
            query = extract_search_query(item.url)
            if query:
                search_queries.append({
                    "query": query,
                    "browser": item.browser_name,
                    "time": item.visit_time,
                    "url": item.url
                })
                
        if search_queries:
            print(f"\n=== Extracted Search Queries (found {len(search_queries)}) ===")
            for i, sq in enumerate(search_queries[:15], 1):
                print(f"{i}. [{sq['browser']}] {sq['time']}")
                print(f"   Query: \"{sq['query']}\"")
                print(f"   URL: {sq['url']}")
                print()
        else:
            print("\nNo search engine queries found in the recent history.")
    else:
        print("\nCould not retrieve history. (Check if you have permissions or if browsers have history).")

if __name__ == "__main__":
    main()

