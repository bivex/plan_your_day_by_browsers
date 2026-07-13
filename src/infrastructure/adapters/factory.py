import sys
from src.domain.ports import BrowserRepository
from src.infrastructure.adapters.mac_browser_repository import MacBrowserRepository
from src.infrastructure.adapters.windows_browser_repository import WindowsBrowserRepository
from src.infrastructure.adapters.linux_browser_repository import LinuxBrowserRepository

def get_browser_repository() -> BrowserRepository:
    platform = sys.platform
    if platform == "darwin":
        return MacBrowserRepository()
    elif platform == "win32":
        return WindowsBrowserRepository()
    elif platform.startswith("linux"):
        return LinuxBrowserRepository()
    else:
        # Fallback repository for unsupported platforms
        class UnsupportedPlatformRepository(BrowserRepository):
            def list_installed(self):
                return []
        return UnsupportedPlatformRepository()
