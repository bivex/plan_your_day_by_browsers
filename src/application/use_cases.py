from typing import List
from collections import defaultdict
from datetime import datetime, timedelta
from src.domain.entities import Browser, HistoryItem, ActivitySummary
from src.domain.ports import BrowserRepository
from src.domain.services import SearchQueryExtractor, ActivityCategorizer

class ListInstalledBrowsersUseCase:
    def __init__(self, browser_repo: BrowserRepository):
        self._browser_repo = browser_repo

    def execute(self) -> List[Browser]:
        return self._browser_repo.list_installed()

class GetBrowsingHistoryUseCase:
    def __init__(self, browser_repo: BrowserRepository):
        self._browser_repo = browser_repo

    def execute(self, limit: int = 100) -> List[HistoryItem]:
        return self._browser_repo.list_history(limit)

class GetHistoryGroupedByDayUseCase:
    def __init__(self, browser_repo: BrowserRepository):
        self._browser_repo = browser_repo
        self._weekdays_ua = {
            "Monday": "Понеділок",
            "Tuesday": "Вівторок",
            "Wednesday": "Середа",
            "Thursday": "Четвер",
            "Friday": "П’ятниця",
            "Saturday": "Субота",
            "Sunday": "Неділя"
        }

    def execute(self, limit: int = 100) -> dict:
        history = self._browser_repo.list_history(limit)
        grouped = defaultdict(list)
        
        for item in history:
            if not item.visit_time:
                continue
            try:
                date_part = item.visit_time.split()[0]
                dt = datetime.strptime(date_part, "%Y-%m-%d")
                english_weekday = dt.strftime("%A")
                ua_weekday = self._weekdays_ua.get(english_weekday, english_weekday)
                
                group_key = f"{date_part} ({ua_weekday})"
                grouped[group_key].append(item)
            except Exception:
                grouped["Інше / Невідома дата"].append(item)
                
        sorted_keys = sorted(grouped.keys(), reverse=True)
        return {key: grouped[key] for key in sorted_keys}

class AnalyzeRecentActivityUseCase:
    def __init__(self, browser_repo: BrowserRepository):
        self._browser_repo = browser_repo
        self._weekdays_ua = {
            "Monday": "Понеділок",
            "Tuesday": "Вівторок",
            "Wednesday": "Середа",
            "Thursday": "Четвер",
            "Friday": "П’ятниця",
            "Saturday": "Субота",
            "Sunday": "Неділя"
        }

    def execute(self, from_time: datetime = None, to_time: datetime = None, limit: int = 10000) -> ActivitySummary:
        now = datetime.now()
        if to_time is None:
            to_time = now
        if from_time is None:
            # Default: Start of yesterday (00:00:00) to now
            yesterday = now - timedelta(days=1)
            from_time = yesterday.replace(hour=0, minute=0, second=0, microsecond=0)

        history = self._browser_repo.list_history(limit=limit)
        
        filtered_items = []
        for item in history:
            if not item.visit_time:
                continue
            try:
                date_str = item.visit_time.strip()
                if len(date_str) == 10:
                    dt = datetime.strptime(date_str, "%Y-%m-%d")
                elif len(date_str) == 16:
                    dt = datetime.strptime(date_str, "%Y-%m-%d %H:%M")
                else:
                    dt = datetime.strptime(date_str[:19], "%Y-%m-%d %H:%M:%S")
                
                if from_time <= dt <= to_time:
                    filtered_items.append((dt, item))
            except Exception:
                continue
                
        filtered_items.sort(key=lambda x: x[0], reverse=True)
        items_only = [item for dt, item in filtered_items]
        
        categories = defaultdict(int)
        domain_counts = defaultdict(int)
        search_queries = []
        grouped_by_day = defaultdict(list)
        
        for dt, item in filtered_items:
            category = ActivityCategorizer.categorize(item.url)
            categories[category] += 1
            
            domain = ActivityCategorizer.extract_domain(item.url)
            if domain:
                domain_counts[domain] += 1
                
            query = SearchQueryExtractor.extract(item.url)
            if query:
                search_queries.append({
                    "query": query,
                    "browser": item.browser_name,
                    "time": item.visit_time,
                    "url": item.url
                })
                
            day_key = dt.strftime("%Y-%m-%d")
            english_weekday = dt.strftime("%A")
            ua_weekday = self._weekdays_ua.get(english_weekday, english_weekday)
            full_day_key = f"{day_key} ({ua_weekday})"
            grouped_by_day[full_day_key].append(item)
            
        top_domains = sorted(domain_counts.items(), key=lambda x: x[1], reverse=True)[:15]
        sorted_categories = dict(sorted(categories.items(), key=lambda x: x[1], reverse=True))
        
        return ActivitySummary(
            from_time=from_time,
            to_time=to_time,
            total_visits=len(items_only),
            categories=sorted_categories,
            top_domains=top_domains,
            grouped_by_day=dict(grouped_by_day),
            search_queries=search_queries,
            items=items_only
        )




