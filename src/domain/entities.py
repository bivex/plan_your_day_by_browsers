from dataclasses import dataclass
from typing import List, Dict, Tuple
from datetime import datetime

@dataclass(frozen=True)
class Browser:
    name: str
    path: str
    details: str

@dataclass(frozen=True)
class HistoryItem:
    url: str
    title: str
    visit_time: str
    browser_name: str

@dataclass
class ActivitySummary:
    from_time: datetime
    to_time: datetime
    total_visits: int
    categories: Dict[str, int]
    top_domains: List[Tuple[str, int]]
    grouped_by_day: Dict[str, List[HistoryItem]]
    search_queries: List[dict]
    items: List[HistoryItem]


