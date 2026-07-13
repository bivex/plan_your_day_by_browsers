from abc import ABC, abstractmethod
from typing import List
from src.domain.entities import Browser

class BrowserRepository(ABC):
    @abstractmethod
    def list_installed(self) -> List[Browser]:
        """Retrieve the list of installed web browsers on the system."""
        pass
