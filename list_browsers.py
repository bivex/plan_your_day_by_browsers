import os
import sys
import plistlib
import glob
import subprocess
import shutil

def get_mac_browsers():
    known_browsers = {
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
    
    browser_keywords = ["browser", "chrome", "firefox", "opera", "safari", "edge", "arc", "vivaldi", "orion", "chromium", "waterfox", "tor"]
    browsers = []
    
    # 1. Use mdfind for known bundle IDs (fastest and most comprehensive on macOS)
    try:
        query_parts = [f"kMDItemCFBundleIdentifier == '{bid}'" for bid in known_browsers]
        query = " || ".join(query_parts)
        output = subprocess.check_output(["mdfind", query], text=True)
        for path in output.splitlines():
            path = path.strip()
            if path and os.path.exists(path):
                plist_path = os.path.join(path, "Contents", "Info.plist")
                if os.path.exists(plist_path):
                    try:
                        with open(plist_path, 'rb') as f:
                            plist = plistlib.load(f)
                            name = plist.get("CFBundleDisplayName") or plist.get("CFBundleName") or os.path.basename(path).replace(".app", "")
                            bundle_id = plist.get("CFBundleIdentifier", "")
                            browsers.append({
                                "name": name,
                                "path": path,
                                "info": f"Bundle ID: {bundle_id}"
                            })
                    except Exception:
                        pass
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
            if any(b["path"] == app_path for b in browsers):
                continue
                
            plist_path = os.path.join(app_path, "Contents", "Info.plist")
            if not os.path.exists(plist_path):
                continue
                
            try:
                with open(plist_path, 'rb') as f:
                    plist = plistlib.load(f)
            except Exception:
                continue
                
            app_name = plist.get("CFBundleDisplayName") or plist.get("CFBundleName") or os.path.basename(app_path).replace(".app", "")
            bundle_id = plist.get("CFBundleIdentifier", "") or ""
            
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
            
            if is_browser:
                # Apply filter keywords to avoid general apps registering http/https
                name_lower = app_name.lower()
                bid_lower = bundle_id.lower()
                if any(kw in name_lower or kw in bid_lower for kw in browser_keywords) or bundle_id in known_browsers:
                    browsers.append({
                        "name": app_name,
                        "path": app_path,
                        "info": f"Bundle ID: {bundle_id}"
                    })
                    
    # Deduplicate by path
    unique_browsers = {}
    for b in browsers:
        unique_browsers[b["path"]] = b
    return list(unique_browsers.values())

def get_windows_browsers():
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
                        
                    browsers.append({
                        "name": browser_name,
                        "path": exe_path,
                        "info": f"Registry Key: {subkey_name}"
                    })
                except OSError:
                    continue
        finally:
            winreg.CloseKey(key)
            
    # Deduplicate by path
    unique_browsers = {}
    for b in browsers:
        if b["path"] != "Unknown path":
            unique_browsers[b["path"].lower()] = b
        else:
            unique_browsers[b["name"].lower()] = b
            
    return list(unique_browsers.values())

def get_linux_browsers():
    browsers = []
    desktop_dirs = [
        "/usr/share/applications",
        os.path.expanduser("~/.local/share/applications")
    ]
    
    common_binaries = ["google-chrome", "firefox", "brave-browser", "microsoft-edge", "opera", "vivaldi-stable", "chromium-browser", "waterfox", "torbrowser-launcher"]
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
                        browsers.append({
                            "name": name,
                            "path": full_path,
                            "info": f"Desktop File: {os.path.basename(df)}"
                        })
                        
    for binary in common_binaries:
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
            browsers.append({
                "name": name,
                "path": full_path,
                "info": f"Binary: {binary}"
            })
            
    return browsers

def list_installed_browsers():
    platform = sys.platform
    if platform == "darwin":
        return get_mac_browsers()
    elif platform == "win32":
        return get_windows_browsers()
    elif platform.startswith("linux"):
        return get_linux_browsers()
    else:
        return []

if __name__ == "__main__":
    print(f"Detecting installed browsers on {sys.platform.upper()}...")
    browsers = list_installed_browsers()
    if browsers:
        print(f"\nFound {len(browsers)} installed browser(s):")
        for i, browser in enumerate(browsers, 1):
            print(f"{i}. {browser['name']}")
            print(f"   Path: {browser['path']}")
            print(f"   Details: {browser['info']}")
            print()
    else:
        print("\nNo browsers found or unsupported platform.")
