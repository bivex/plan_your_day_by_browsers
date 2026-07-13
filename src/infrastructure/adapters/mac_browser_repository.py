import os
import plistlib
import glob
import subprocess
import sqlite3
import tempfile
import shutil
from typing import List
from src.domain.entities import Browser, HistoryItem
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

    def list_history(self, limit: int = 100) -> List[HistoryItem]:
        history_items = []
        
        # Mapping of bundle ID to list of database file paths (globs supported)
        history_paths_map = {
            "com.apple.Safari": [
                os.path.expanduser("~/Library/Safari/History.db")
            ],
            "com.apple.SafariTechnologyPreview": [
                os.path.expanduser("~/Library/Containers/com.apple.SafariTechnologyPreview/Data/Library/Safari/History.db")
            ],
            "com.google.Chrome": [
                os.path.expanduser("~/Library/Application Support/Google/Chrome/Default/History")
            ],
            "com.google.Chrome.canary": [
                os.path.expanduser("~/Library/Application Support/Google/Chrome Canary/Default/History")
            ],
            "org.mozilla.firefox": glob.glob(os.path.expanduser("~/Library/Application Support/Firefox/Profiles/*/places.sqlite")),
            "com.brave.Browser": [
                os.path.expanduser("~/Library/Application Support/BraveSoftware/Brave-Browser/Default/History")
            ],
            "org.chromium.Chromium": [
                os.path.expanduser("~/Library/Application Support/Chromium/Default/History")
            ],
            "company.thebrowser.Browser": [
                os.path.expanduser("~/Library/Application Support/Arc/User Data/Default/History")
            ],
            "com.microsoft.edgemac": [
                os.path.expanduser("~/Library/Application Support/Microsoft Edge/Default/History")
            ],
            "com.operasoftware.Opera": [
                os.path.expanduser("~/Library/Application Support/com.operasoftware.Opera/History")
            ],
            "com.vivaldi.Vivaldi": [
                os.path.expanduser("~/Library/Application Support/Vivaldi/Default/History")
            ],
            "com.kagi.orion": [
                os.path.expanduser("~/Library/Application Support/Orion/Defaults/History.db")
            ]
        }
        
        for bundle_id, paths in history_paths_map.items():
            browser_name = self._known_browsers.get(bundle_id, bundle_id)
            if not paths:
                continue
            for path in paths:
                if not path or not os.path.exists(path):
                    continue
                    
                items = self._query_history_db(path, bundle_id, browser_name, limit)
                history_items.extend(items)
                
        # Sort all items descending by visit time
        history_items.sort(key=lambda x: x.visit_time or "", reverse=True)
        return history_items[:limit]

    def _query_history_db(self, db_path: str, bundle_id: str, browser_name: str, limit: int) -> List[HistoryItem]:
        items = []
        
        # Create a temp file to copy the database (prevents locking issues if browser is open)
        temp_dir = tempfile.gettempdir()
        temp_db_path = os.path.join(temp_dir, f"temp_browser_history_{os.path.basename(db_path)}")
        
        try:
            shutil.copyfile(db_path, temp_db_path)
        except Exception:
            return []
            
        conn = None
        try:
            conn = sqlite3.connect(temp_db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            if bundle_id in ["com.apple.Safari", "com.apple.SafariTechnologyPreview", "com.kagi.orion"]:
                query = """
                SELECT url, title, datetime(visit_time + 978307200, 'unixepoch', 'localtime') AS visit_time_formatted
                FROM history_visits
                INNER JOIN history_items ON history_items.id = history_visits.history_item
                WHERE visit_time IS NOT NULL AND url != ''
                ORDER BY visit_time DESC
                LIMIT ?
                """
                cursor.execute(query, (limit,))
                for row in cursor.fetchall():
                    title = row["title"] or ""
                    items.append(HistoryItem(
                        url=row["url"],
                        title=title,
                        visit_time=row["visit_time_formatted"] or "",
                        browser_name=browser_name
                    ))
                    
            elif bundle_id == "org.mozilla.firefox":
                query = """
                SELECT url, title, datetime(last_visit_date/1000000, 'unixepoch', 'localtime') AS visit_time_formatted
                FROM moz_places
                WHERE last_visit_date IS NOT NULL AND url != ''
                ORDER BY last_visit_date DESC
                LIMIT ?
                """
                cursor.execute(query, (limit,))
                for row in cursor.fetchall():
                    title = row["title"] or ""
                    items.append(HistoryItem(
                        url=row["url"],
                        title=title,
                        visit_time=row["visit_time_formatted"] or "",
                        browser_name=browser_name
                    ))
                    
            else:
                query = """
                SELECT url, title, datetime((last_visit_time/1000000)-11644473600, 'unixepoch', 'localtime') AS visit_time_formatted
                FROM urls
                WHERE last_visit_time IS NOT NULL AND url != ''
                ORDER BY last_visit_time DESC
                LIMIT ?
                """
                cursor.execute(query, (limit,))
                for row in cursor.fetchall():
                    title = row["title"] or ""
                    items.append(HistoryItem(
                        url=row["url"],
                        title=title,
                        visit_time=row["visit_time_formatted"] or "",
                        browser_name=browser_name
                    ))
        except Exception:
            pass
        finally:
            if conn:
                conn.close()
            try:
                if os.path.exists(temp_db_path):
                    os.remove(temp_db_path)
            except Exception:
                pass
                
        return items

