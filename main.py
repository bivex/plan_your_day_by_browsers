import sys
import argparse
from datetime import datetime, timedelta
from src.infrastructure.adapters.factory import get_browser_repository
from src.application.use_cases import (
    ListInstalledBrowsersUseCase, 
    GetBrowsingHistoryUseCase, 
    GetHistoryGroupedByDayUseCase,
    AnalyzeRecentActivityUseCase
)
from src.domain.services import SearchQueryExtractor, WorkReportGenerator

def print_analysis(summary, day_limit=None, query_limit=None, as_report=False):
    if as_report:
        print("\n" + WorkReportGenerator.generate_markdown(summary))
        return

    from_str = summary.from_time.strftime("%Y-%m-%d %H:%M:%S")
    to_str = summary.to_time.strftime("%Y-%m-%d %H:%M:%S")
    
    print("\n" + "=" * 75)
    print(f"📊 ПОВНИЙ АНАЛІЗ АКТИВНОСТІ (СИСТЕМА MACOS ТА БРАУЗЕРИ)")
    print(f"⏱️  Період: {from_str} — {to_str}")
    print(f"📈 Веб-візитів: {summary.total_visits} | Записів системної активності: {len(summary.system_items)}")
    print("=" * 75)

    # 1. macOS Application Usage & Screen Time
    if summary.app_usage_summary:
        print("\n📱 Використання програм та екранний час macOS (App Screen Time):")
        for idx, (app_name, dur_sec, count) in enumerate(summary.app_usage_summary[:12], 1):
            if dur_sec >= 60:
                time_str = f"{dur_sec / 60:.1f} хв"
            else:
                time_str = f"{int(dur_sec)} сек"
            print(f"  {idx:>2}. {app_name:<35} — {time_str:>9} ({count} сесій/фокусів)")

    # 2. macOS Shell Commands
    if summary.shell_commands_summary:
        print("\n💻 Команди Terminal / Shell macOS:")
        for idx, (cat, count) in enumerate(summary.shell_commands_summary[:10], 1):
            print(f"  {idx:>2}. {cat:<35} — {count} команд")

    # 3. Web Categories
    if summary.categories and summary.total_visits > 0:
        print("\n🏷️  Категорії веб-активності:")
        total = summary.total_visits
        for cat, count in summary.categories.items():
            pct = (count / total) * 100
            bar_len = int(pct / 5)
            bar = "█" * bar_len
            print(f"  {cat:<30} : {count:>4} ({pct:>5.1f}%) [{bar:<20}]")

    # 4. Top Web Domains
    if summary.top_domains:
        print("\n🌐 Топ-15 відвіданих веб-сайтів:")
        for idx, (domain, count) in enumerate(summary.top_domains, 1):
            print(f"  {idx:>2}. {domain:<35} — {count} візитів")

    # 5. Search Queries
    if summary.search_queries:
        total_q = len(summary.search_queries)
        display_q = summary.search_queries if query_limit is None else summary.search_queries[:query_limit]
        print(f"\n🔍 Пошукові запити браузерів (показано {len(display_q)} з {total_q}):")
        for idx, sq in enumerate(display_q, 1):
            print(f"  {idx:>2}. \"{sq['query']}\" [{sq['browser']}] — {sq['time']}")
        if query_limit is not None and total_q > query_limit:
            print(f"     ... та ще {total_q - query_limit} запитів (використовуйте -a/--all для повного списку)")

    # 6. Grouped Timeline
    print("\n📅 Хронологічний розбір веб-активності (від тепер до вчора):")
    for day_label, items in summary.grouped_by_day.items():
        print(f"\n📌 {day_label} — {len(items)} візитів:")
        display_items = items if day_limit is None else items[:day_limit]
        for idx, item in enumerate(display_items, 1):
            title = item.title if item.title else "(Без назви)"
            time_part = item.visit_time.split()[1] if len(item.visit_time.split()) > 1 else item.visit_time
            print(f"  {idx:>2}. {time_part} | {title} [{item.browser_name}]")
            print(f"      URL: {item.url}")
        if day_limit is not None and len(items) > day_limit:
            print(f"  ... та ще {len(items) - day_limit} візитів (використовуйте -a/--all для повного списку)")

def main():
    parser = argparse.ArgumentParser(description="Browser & macOS System History Analyzer")
    parser.add_argument("-a", "--all", action="store_true", help="Show all history items without truncation")
    parser.add_argument("-l", "--limit", type=int, default=150, help="Total history items to query from databases (default: 150)")
    parser.add_argument("-d", "--day-limit", type=int, default=8, help="Limit of items to display per day (default: 8)")
    parser.add_argument("-q", "--query-limit", type=int, default=15, help="Limit of search queries to display (default: 15)")
    parser.add_argument("-y", "--yesterday", action="store_true", help="Analyze what you were doing from the start of yesterday until now")
    parser.add_argument("-r", "--report", action="store_true", help="Generate a structured Markdown Work Summary Report for standups")
    parser.add_argument("--analyze", action="store_true", help="Run activity categorization and recent analysis")
    
    args = parser.parse_args()
    
    if args.all:
        db_limit = 50000
        day_limit = None
        query_limit = None
    else:
        db_limit = args.limit
        day_limit = args.day_limit
        query_limit = args.query_limit

    print(f"Detecting installed browsers on {sys.platform.upper()} (Hexagonal DDD Architecture)...")
    
    browser_repo = get_browser_repository()
    
    system_repo = None
    if sys.platform == "darwin":
        try:
            from src.infrastructure.adapters.mac_system_repository import MacSystemRepository
            system_repo = MacSystemRepository()
        except Exception:
            pass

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

    # If --report, --yesterday or --analyze flag is set, run analysis use case
    if args.report or args.yesterday or args.analyze:
        analyze_use_case = AnalyzeRecentActivityUseCase(browser_repo, system_repo=system_repo)
        now = datetime.now()
        yesterday_start = (now - timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        summary = analyze_use_case.execute(from_time=yesterday_start, to_time=now, limit=db_limit if not args.yesterday else 50000)
        print_analysis(summary, day_limit=day_limit, query_limit=query_limit, as_report=args.report)
        return

    # Default run: Grouped History + Search Queries
    print("Reading browsing history (grouped by day of the week)...")
    get_grouped_history_use_case = GetHistoryGroupedByDayUseCase(browser_repo)
    grouped_history = get_grouped_history_use_case.execute(limit=db_limit)
    
    if grouped_history:
        print("\n=== Browsing History Grouped by Day ===")
        for day_name, items in grouped_history.items():
            print(f"\n📅 {day_name} — {len(items)} візитів:")
            display_items = items if day_limit is None else items[:day_limit]
            
            for i, item in enumerate(display_items, 1):
                title = item.title if item.title else "(No Title)"
                time_only = item.visit_time.split()[1] if len(item.visit_time.split()) > 1 else item.visit_time
                print(f"  {i}. {time_only} | {title} [Браузер: {item.browser_name}]")
                print(f"     URL: {item.url}")
                
            if day_limit is not None and len(items) > day_limit:
                print(f"  ... та ще {len(items) - day_limit} візитів (використовуйте -a/--all для повного списку)")
        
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


