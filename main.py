import sys
from src.infrastructure.adapters.factory import get_browser_repository
from src.application.use_cases import ListInstalledBrowsersUseCase

def main():
    print(f"Detecting installed browsers on {sys.platform.upper()} (Hexagonal DDD Architecture)...")
    
    # 1. Initialize the adapter (Port Implementation)
    browser_repo = get_browser_repository()
    
    # 2. Inject adapter into the application Use Case
    list_browsers_use_case = ListInstalledBrowsersUseCase(browser_repo)
    
    # 3. Execute the Use Case
    browsers = list_browsers_use_case.execute()
    
    if browsers:
        print(f"\nFound {len(browsers)} installed browser(s):")
        for i, browser in enumerate(browsers, 1):
            print(f"{i}. {browser.name}")
            print(f"   Path: {browser.path}")
            print(f"   Details: {browser.details}")
            print()
    else:
        print("\nNo browsers found or unsupported platform.")

if __name__ == "__main__":
    main()
