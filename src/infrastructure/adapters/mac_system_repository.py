import os
import glob
import sqlite3
import tempfile
import shutil
from datetime import datetime, timedelta
from typing import List
from src.domain.entities import SystemActivityItem
from src.domain.ports import SystemRepository
from src.domain.services import SystemActivityCategorizer

class MacSystemRepository(SystemRepository):
    def __init__(self):
        self._knowledge_db_path = os.path.expanduser("~/Library/Application Support/Knowledge/knowledgeC.db")
        self._zsh_history_path = os.path.expanduser("~/.zsh_history")
        self._bash_history_path = os.path.expanduser("~/.bash_history")

    def get_app_usage(self, from_time: datetime, to_time: datetime) -> List[SystemActivityItem]:
        items = []
        if not os.path.exists(self._knowledge_db_path):
            return items

        temp_dir = tempfile.gettempdir()
        temp_db_path = os.path.join(temp_dir, f"temp_mac_knowledge_{os.path.basename(self._knowledge_db_path)}")

        try:
            shutil.copyfile(self._knowledge_db_path, temp_db_path)
        except Exception:
            return items

        conn = None
        try:
            # macOS CoreDuet epoch start is Jan 1, 2001 (Apple timestamp offset = 978307200)
            from_epoch = (from_time - datetime(2001, 1, 1)).total_seconds()
            to_epoch = (to_time - datetime(2001, 1, 1)).total_seconds()

            conn = sqlite3.connect(temp_db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            query = """
            SELECT ZVALUESTRING AS bundle_id,
                   ZSTARTDATE,
                   ZENDDATE,
                   datetime(ZSTARTDATE + 978307200, 'unixepoch', 'localtime') AS start_time_str
            FROM ZOBJECT
            WHERE ZSTREAMNAME = '/app/usage'
              AND ZSTARTDATE >= ? AND ZSTARTDATE <= ?
              AND ZVALUESTRING IS NOT NULL AND ZVALUESTRING != ''
            ORDER BY ZSTARTDATE DESC
            """
            cursor.execute(query, (from_epoch, to_epoch))
            for row in cursor.fetchall():
                bundle_id = row["bundle_id"]
                st_epoch = row["ZSTARTDATE"]
                et_epoch = row["ZENDDATE"]
                start_time_str = row["start_time_str"] or ""
                
                duration = max(0.0, et_epoch - st_epoch) if et_epoch else 0.0
                app_name = SystemActivityCategorizer.map_bundle_id(bundle_id)

                items.append(SystemActivityItem(
                    source="KnowledgeDB",
                    activity_type="app_usage",
                    name=app_name,
                    raw_identifier=bundle_id,
                    timestamp=start_time_str,
                    duration_seconds=duration,
                    details=f"Bundle: {bundle_id}"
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

    def get_shell_history(self, from_time: datetime, to_time: datetime) -> List[SystemActivityItem]:
        items = []

        # 1. Read Zsh history
        if os.path.exists(self._zsh_history_path):
            try:
                with open(self._zsh_history_path, 'r', encoding='utf-8', errors='ignore') as f:
                    for line in f:
                        line = line.strip()
                        if line.startswith(':'):
                            try:
                                parts = line.split(';', 1)
                                header = parts[0]
                                cmd = parts[1] if len(parts) > 1 else ''
                                ts_str = header.split(':')[1].strip()
                                ts = float(ts_str)
                                dt = datetime.fromtimestamp(ts)
                                if from_time <= dt <= to_time:
                                    cmd_cat = SystemActivityCategorizer.categorize_command(cmd)
                                    items.append(SystemActivityItem(
                                        source="ZshHistory",
                                        activity_type="shell_command",
                                        name=cmd,
                                        raw_identifier=cmd,
                                        timestamp=dt.strftime("%Y-%m-%d %H:%M:%S"),
                                        duration_seconds=0.0,
                                        details=cmd_cat
                                    ))
                            except Exception:
                                pass
            except Exception:
                pass

        # Sort descending by timestamp
        items.sort(key=lambda x: x.timestamp, reverse=True)
        return items

    def list_system_history(self, from_time: datetime, to_time: datetime) -> List[SystemActivityItem]:
        app_items = self.get_app_usage(from_time, to_time)
        shell_items = self.get_shell_history(from_time, to_time)
        all_items = app_items + shell_items
        all_items.sort(key=lambda x: x.timestamp, reverse=True)
        return all_items
