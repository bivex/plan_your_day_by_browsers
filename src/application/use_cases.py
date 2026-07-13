from typing import List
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

