import sys
import argparse
from src.infrastructure.adapters.factory import get_browser_repository
from src.application.use_cases import ListInstalledBrowsersUseCase, GetBrowsingHistoryUseCase, GetHistoryGroupedByDayUseCase
from src.domain.services import SearchQueryExtractor

def main():
    parser = argparse.ArgumentParser(description="Browser Tracker & History Analyzer")
    parser.add_argument("-a", "--all", action="store_true", help="Show all history items and search queries without truncation")
    parser.add_argument("-l", "--limit", type=int, default=150, help="Total history items to query from databases (default: 150)")
    parser.add_argument("-d", "--day-limit", type=int, default=8, help="Limit of items to display per day (default: 8)")
    parser.add_argument("-q", "--query-limit", type=int, default=15, help="Limit of search queries to display (default: 15)")
    
    args = parser.parse_args()
    
    # Configure limits based on --all flag
    if args.all:
        db_limit = 50000  # Large enough to fetch everything
        day_limit = None   # No limit per day
        query_limit = None # No limit for queries
    else:
        db_limit = args.limit
        day_limit = args.day_limit
        query_limit = args.query_limit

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
    grouped_history = get_grouped_history_use_case.execute(limit=db_limit)
    
    if grouped_history:
        print("\n=== Browsing History Grouped by Day ===")
        for day_name, items in grouped_history.items():
            print(f"\n📅 {day_name} — {len(items)} візитів:")
            
            # Decide display list slice
            display_items = items if day_limit is None else items[:day_limit]
            
            for i, item in enumerate(display_items, 1):
                title = item.title if item.title else "(No Title)"
                time_only = item.visit_time.split()[1] if len(item.visit_time.split()) > 1 else item.visit_time
                print(f"  {i}. {time_only} | {title} [Браузер: {item.browser_name}]")
                print(f"     URL: {item.url}")
                
            if day_limit is not None and len(items) > day_limit:
                print(f"  ... та ще {len(items) - day_limit} візитів (використовуйте -a/--all для повного списку)")
        
        # 4. Extract and show search queries specifically from all history
        get_history_use_case = GetBrowsingHistoryUseCase(browser_repo)
        history = get_history_use_case.execute(limit=db_limit)
        
        search_queries = []
        for item in history:
            query = SearchQueryExtractor.extract(item.url)
            if query:
                search_queries.append({
                    "query": query,
                    "browser": item.browser_name,
                    "time": item.visit_time,
                    "url": item.url
                })
                
        if search_queries:
            total_queries = len(search_queries)
            display_queries = search_queries if query_limit is None else search_queries[:query_limit]
            
            print(f"\n=== Extracted Search Queries (showing {len(display_queries)} из {total_queries}) ===")
            for i, sq in enumerate(display_queries, 1):
                print(f"{i}. \"{sq['query']}\" [Браузер: {sq['browser']}] — {sq['time']}")
                print(f"   URL: {sq['url']}")
                print()
                
            if query_limit is not None and total_queries > query_limit:
                print(f"... та ще {total_queries - query_limit} запитів приховано (використовуйте -a/--all для повного списку)")
        else:
            print("\nNo search engine queries found in the recent history.")
    else:
        print("\nCould not retrieve history. (Check if you have permissions or if browsers have history).")

if __name__ == "__main__":
    main()
