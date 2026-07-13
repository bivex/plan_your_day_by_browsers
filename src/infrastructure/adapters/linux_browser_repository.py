import os
import glob
import shutil
from typing import List
from src.domain.entities import Browser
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
