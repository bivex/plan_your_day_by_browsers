import os
import glob
import shutil
import sqlite3
import tempfile
from typing import List
from src.domain.entities import Browser, HistoryItem
from src.domain.ports import BrowserRepository

class LinuxBrowserRepository(BrowserRepository):
    def __init__(self):
        self._common_binaries = ["google-chrome", "firefox", "brave-browser", "microsoft-edge", "opera", "vivaldi-stable", "chromium-browser", "waterfox", "torbrowser-launcher"]

    def list_installed(self) -> List[Browser]:
        browsers = []
        desktop_dirs = [
            "/usr/share/applications",
            os.path.expanduser("~/.local/share/applications")
        ]
        
        seen_paths = set()
        
        for base_dir in desktop_dirs:
            if not os.path.exists(base_dir):
                continue
                
            desktop_files = glob.glob(os.path.join(base_dir, "*.desktop"))
            for df in desktop_files:
                try:
                    with open(df, 'r', errors='ignore') as f:
                        content = f.read()
                except Exception:
                    continue
                    
                is_browser = False
                mime_type_line = ""
                for line in content.splitlines():
                    if line.startswith("MimeType="):
                        mime_type_line = line
                        break
                
                if "x-scheme-handler/http" in mime_type_line or "x-scheme-handler/https" in mime_type_line:
                    is_browser = True
                    
                filename = os.path.basename(df).lower()
                if any(b in filename for b in ["chrome", "firefox", "brave", "edge", "opera", "vivaldi", "chromium", "torbrowser"]):
                    is_browser = True
                    
                if is_browser:
                    name = ""
                    exec_cmd = ""
                    for line in content.splitlines():
                        if line.startswith("Name=") and not name:
                            name = line.split("=", 1)[1].strip()
                        elif line.startswith("Exec=") and not exec_cmd:
                            exec_cmd = line.split("=", 1)[1].strip()
                            exec_cmd = exec_cmd.split()[0]
                            exec_cmd = exec_cmd.replace('"', '').replace("'", "")
                            
                    if name and exec_cmd:
                        full_path = shutil.which(exec_cmd) or exec_cmd
                        if full_path not in seen_paths:
                            seen_paths.add(full_path)
                            browsers.append(Browser(
                                name=name,
                                path=full_path,
                                details=f"Desktop File: {os.path.basename(df)}"
                            ))
                            
        for binary in self._common_binaries:
            full_path = shutil.which(binary)
            if full_path and full_path not in seen_paths:
                name = binary.replace("-", " ").title()
                if "chrome" in binary.lower():
                    name = "Google Chrome" if "google" in binary.lower() else "Chromium"
                elif "firefox" in binary.lower():
                    name = "Firefox"
                elif "brave" in binary.lower():
                    name = "Brave Browser"
                elif "edge" in binary.lower():
                    name = "Microsoft Edge"
                elif "opera" in binary.lower():
                    name = "Opera"
                elif "vivaldi" in binary.lower():
                    name = "Vivaldi"
                    
                seen_paths.add(full_path)
                browsers.append(Browser(
                    name=name,
                    path=full_path,
                    details=f"Binary: {binary}"
                ))
                
        return browsers

    def list_history(self, limit: int = 100) -> List[HistoryItem]:
        history_items = []
        
        # Mapping of common browser names/keys to potential Linux sqlite db paths (supports globs)
        history_paths_map = {
            "Google Chrome": [
                os.path.expanduser("~/.config/google-chrome/Default/History")
            ],
            "Chromium": [
                os.path.expanduser("~/.config/chromium/Default/History")
            ],
            "Brave Browser": [
                os.path.expanduser("~/.config/BraveSoftware/Brave-Browser/Default/History")
            ],
            "Firefox": (
                glob.glob(os.path.expanduser("~/.mozilla/firefox/*/places.sqlite")) +
                glob.glob(os.path.expanduser("~/snap/firefox/common/.mozilla/firefox/*/places.sqlite"))
            ),
            "Opera": [
                os.path.expanduser("~/.config/opera/History")
            ],
            "Vivaldi": [
                os.path.expanduser("~/.config/vivaldi/Default/History")
            ]
        }
        
        for browser_name, paths in history_paths_map.items():
            if not paths:
                continue
            for path in paths:
                if not path or not os.path.exists(path):
                    continue
                    
                items = self._query_history_db(path, browser_name, limit)
                history_items.extend(items)
                
        # Sort descending by visit time
        history_items.sort(key=lambda x: x.visit_time or "", reverse=True)
        return history_items[:limit]

    def _query_history_db(self, db_path: str, browser_name: str, limit: int) -> List[HistoryItem]:
        items = []
        temp_dir = tempfile.gettempdir()
        temp_db_path = os.path.join(temp_dir, f"temp_linux_history_{os.path.basename(db_path)}")
        
        try:
            shutil.copyfile(db_path, temp_db_path)
        except Exception:
            return []
            
        conn = None
        try:
            conn = sqlite3.connect(temp_db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            is_firefox = "places.sqlite" in db_path.lower()
            
            if is_firefox:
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
                # Chromium-based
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

