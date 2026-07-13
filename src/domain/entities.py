from dataclasses import dataclass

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

