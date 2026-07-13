from typing import List
from collections import defaultdict
from datetime import datetime
from src.domain.entities import Browser, HistoryItem
from src.domain.ports import BrowserRepository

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


