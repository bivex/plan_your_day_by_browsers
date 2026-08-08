from dataclasses import dataclass, field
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

@dataclass(frozen=True)
class SystemActivityItem:
    source: str          # "KnowledgeDB", "ZshHistory", "BashHistory"
    activity_type: str   # "app_usage", "shell_command"
    name: str            # App Name or Command string
    raw_identifier: str  # Bundle ID or full command string
    timestamp: str       # "YYYY-MM-DD HH:MM:SS"
    duration_seconds: float = 0.0
    details: str = ""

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
    app_usage_summary: List[Tuple[str, float, int]] = field(default_factory=list) # (app_name, total_duration_sec, launch_count)
    shell_commands_summary: List[Tuple[str, int]] = field(default_factory=list)  # (command_category/name, count)
    system_items: List[SystemActivityItem] = field(default_factory=list)



