import os
import glob
import sqlite3
import tempfile
import shutil
from typing import List
from src.domain.entities import Browser, HistoryItem
from src.domain.ports import BrowserRepository

class WindowsBrowserRepository(BrowserRepository):
    def list_installed(self) -> List[Browser]:
        try:
            import winreg
        except ImportError:
            return []
            
        browsers = []
        registry_paths = [
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Clients\StartMenuInternet"),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Clients\StartMenuInternet")
        ]
        
        for hive, path in registry_paths:
            try:
                key = winreg.OpenKey(hive, path)
            except OSError:
                continue
                
            try:
                num_subkeys = winreg.QueryInfoKey(key)[0]
                for i in range(num_subkeys):
                    try:
                        subkey_name = winreg.EnumKey(key, i)
                        subkey = winreg.OpenKey(key, f"{subkey_name}")
                        
                        try:
                            browser_name = winreg.QueryValue(subkey, None)
                        except OSError:
                            browser_name = subkey_name
                            
                        try:
                            cmd_key = winreg.OpenKey(subkey, r"shell\open\command")
                            exe_path = winreg.QueryValue(cmd_key, None)
                            if exe_path.startswith('"') and exe_path.endswith('"'):
                                exe_path = exe_path[1:-1]
                            elif exe_path.startswith('"'):
                                parts = exe_path.split('"')
                                exe_path = parts[1]
                            else:
                                exe_path = exe_path.split()[0]
                        except OSError:
                            exe_path = "Unknown path"
                            
                        browsers.append(Browser(
                            name=browser_name,
                            path=exe_path,
                            details=f"Registry Key: {subkey_name}"
                        ))
                    except OSError:
                        continue
            finally:
                winreg.CloseKey(key)
                
        # Deduplicate by path
        unique_browsers = {}
        for b in browsers:
            if b.path != "Unknown path":
                unique_browsers[b.path.lower()] = b
            else:
                unique_browsers[b.name.lower()] = b
                
        return list(unique_browsers.values())

    def list_history(self, limit: int = 100) -> List[HistoryItem]:
        history_items = []
        
        # Mapping of common browser names/keys to potential Windows sqlite db paths (supports expansion and globs)
        history_paths_map = {
            "Google Chrome": [
                os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\User Data\Default\History")
            ],
            "Google Chrome Canary": [
                os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome Canary\User Data\Default\History")
            ],
            "Microsoft Edge": [
                os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Edge\User Data\Default\History")
            ],
            "Brave Browser": [
                os.path.expandvars(r"%LOCALAPPDATA%\BraveSoftware\Brave-Browser\User Data\Default\History")
            ],
            "Firefox": glob.glob(os.path.expandvars(r"%APPDATA%\Mozilla\Firefox\Profiles\*\places.sqlite")),
            "Opera": [
                os.path.expandvars(r"%APPDATA%\Opera Software\Opera Stable\History")
            ],
            "Vivaldi": [
                os.path.expandvars(r"%LOCALAPPDATA%\Vivaldi\User Data\Default\History")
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
        temp_db_path = os.path.join(temp_dir, f"temp_win_history_{os.path.basename(db_path)}")
        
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

