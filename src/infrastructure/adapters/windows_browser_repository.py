import os
from typing import List
from src.domain.entities import Browser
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
