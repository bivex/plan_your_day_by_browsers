import os
import plistlib
import glob
import subprocess
from typing import List
from src.domain.entities import Browser
from src.domain.ports import BrowserRepository

class MacBrowserRepository(BrowserRepository):
    def __init__(self):
        self._known_browsers = {
            "com.apple.Safari": "Safari",
            "com.apple.SafariTechnologyPreview": "Safari Technology Preview",
            "com.google.Chrome": "Google Chrome",
            "com.google.Chrome.canary": "Google Chrome Canary",
            "org.mozilla.firefox": "Firefox",
            "org.mozilla.firefoxdeveloperedition": "Firefox Developer Edition",
            "org.mozilla.nightly": "Firefox Nightly",
            "com.brave.Browser": "Brave Browser",
            "company.thebrowser.Browser": "Arc",
            "com.microsoft.edgemac": "Microsoft Edge",
            "com.microsoft.edgemac.Beta": "Microsoft Edge Beta",
            "com.microsoft.edgemac.Dev": "Microsoft Edge Dev",
            "com.microsoft.edgemac.Canary": "Microsoft Edge Canary",
            "com.operasoftware.Opera": "Opera",
            "com.vivaldi.Vivaldi": "Vivaldi",
            "com.kagi.orion": "Orion",
            "org.torproject.torbrowser": "Tor Browser",
            "org.chromium.Chromium": "Chromium",
            "net.waterfox.waterfox": "Waterfox"
        }
        self._browser_keywords = ["browser", "chrome", "firefox", "opera", "safari", "edge", "arc", "vivaldi", "orion", "chromium", "waterfox", "tor"]

    def list_installed(self) -> List[Browser]:
        browsers = []
        
        # 1. Use mdfind for known bundle IDs (fastest and most comprehensive on macOS)
        try:
            query_parts = [f"kMDItemCFBundleIdentifier == '{bid}'" for bid in self._known_browsers]
            query = " || ".join(query_parts)
            output = subprocess.check_output(["mdfind", query], text=True)
            for path in output.splitlines():
                path = path.strip()
                if path and os.path.exists(path):
                    browser = self._parse_app_bundle(path)
                    if browser:
                        browsers.append(browser)
        except Exception:
            pass

        # 2. Fallback / Scan directories for other potential browsers
        search_dirs = [
            "/Applications",
            "/System/Applications",
            os.path.expanduser("~/Applications")
        ]
        
        for base_dir in search_dirs:
            if not os.path.exists(base_dir):
                continue
            app_paths = glob.glob(os.path.join(base_dir, "*.app"))
            for app_path in app_paths:
                # Avoid duplicate paths
                if any(b.path == app_path for b in browsers):
                    continue
                
                browser = self._parse_app_bundle(app_path)
                if browser:
                    name_lower = browser.name.lower()
                    details_lower = browser.details.lower()
                    # Apply keyword heuristics to filter out general helper apps
                    if (any(kw in name_lower or kw in details_lower for kw in self._browser_keywords) 
                            or any(bid in browser.details for bid in self._known_browsers)):
                        browsers.append(browser)
                        
        # Deduplicate by path
        unique_browsers = {}
        for b in browsers:
            unique_browsers[b.path] = b
        return list(unique_browsers.values())

    def _parse_app_bundle(self, app_path: str) -> Browser:
        plist_path = os.path.join(app_path, "Contents", "Info.plist")
        if not os.path.exists(plist_path):
            return None
            
        try:
            with open(plist_path, 'rb') as f:
                plist = plistlib.load(f)
        except Exception:
            return None
            
        app_name = plist.get("CFBundleDisplayName") or plist.get("CFBundleName") or os.path.basename(app_path).replace(".app", "")
        bundle_id = plist.get("CFBundleIdentifier", "")
        
        # Check schemes
        url_types = plist.get("CFBundleURLTypes", [])
        is_browser = False
        
        if isinstance(url_types, list):
            for url_type in url_types:
                schemes = url_type.get("CFBundleURLSchemes", [])
                if isinstance(schemes, list):
                    schemes_lower = [s.lower() for s in schemes if isinstance(s, str)]
                    if "http" in schemes_lower or "https" in schemes_lower:
                        is_browser = True
                        break
                        
        if is_browser or bundle_id in self._known_browsers:
            return Browser(
                name=app_name,
                path=app_path,
                details=f"Bundle ID: {bundle_id}"
            )
        return None
