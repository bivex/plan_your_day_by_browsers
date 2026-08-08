from abc import ABC, abstractmethod
from typing import List
from datetime import datetime
from src.domain.entities import Browser, HistoryItem, SystemActivityItem

class BrowserRepository(ABC):
    @abstractmethod
    def list_installed(self) -> List[Browser]:
        """Retrieve the list of installed web browsers on the system."""
        pass

    @abstractmethod
    def list_history(self, limit: int = 100) -> List[HistoryItem]:
        """Retrieve aggregated browsing history from installed web browsers."""
        pass

class SystemRepository(ABC):
    @abstractmethod
    def get_app_usage(self, from_time: datetime, to_time: datetime) -> List[SystemActivityItem]:
        """Retrieve macOS application usage events and focus time within range."""
        pass

    @abstractmethod
    def get_shell_history(self, from_time: datetime, to_time: datetime) -> List[SystemActivityItem]:
        """Retrieve command history executed in terminal/shell within range."""
        pass


