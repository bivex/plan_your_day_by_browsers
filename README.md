# Browser Tracker & History Analyzer

A cross-platform Python utility designed to locate installed web browsers and extract their browsing and search history. 

Built with **Domain-Driven Design (DDD)** and **Hexagonal Architecture (Ports & Adapters)**, this codebase enforces a strict separation between the core application use cases and the platform-specific operating system adapters.

---

## Features

- **Cross-Platform Support**: Works on macOS, Windows, and Linux.
- **Auto-Discovery**:
  - **macOS**: Uses fast Spotlight metadata query (`mdfind`) and scan directories as fallback.
  - **Windows**: Queries registry (`StartMenuInternet`).
  - **Linux**: Scans `.desktop` configurations and system paths.
- **Lock-Free History Querying**: Safely copies SQLite databases to a temporary directory before parsing, ensuring queries succeed even if the browser is currently running.
- **Search Query Extraction**: Automatically parses URLs from popular search engines (Google, YouTube, Bing, Yahoo, DuckDuckGo, Yandex, Ecosia) to present search terms separately.
- **Zero External Dependencies**: Implemented strictly with the Python standard library.

---

## Project Structure (DDD & Hexagonal Architecture)

The codebase is organized as follows:

```text
├── main.py                     # Entry point (boots app, injects adapter, runs use cases)
├── .gitignore                  # Python & OS ignores
├── README.md                   # Project documentation
└── src/
    ├── __init__.py
    ├── application/            # Application Layer (Use Cases)
    │   ├── __init__.py
    │   └── use_cases.py        # Use cases (List Browsers, Get History)
    │
    ├── domain/                 # Domain Layer (Core Entities & Ports)
    │   ├── __init__.py
    │   ├── entities.py         # Business entities (Browser, HistoryItem)
    │   └── ports.py            # Interface definitions (BrowserRepository Port)
    │
    └── infrastructure/         # Infrastructure Layer (Adapters)
        ├── __init__.py
        └── adapters/
            ├── __init__.py
            ├── factory.py      # Factory to return active OS adapter
            ├── linux_browser_repository.py    # Linux OS implementation
            ├── mac_browser_repository.py      # macOS OS implementation
            └── windows_browser_repository.py  # Windows OS implementation
```

---

## Quick Start

Simply run the main script to list your installed browsers and their recent search/browsing history:

```bash
python3 main.py
```

### Supported Browsers
- **macOS**: Safari, Google Chrome, Firefox, Brave Browser, Arc, Microsoft Edge, Opera, Vivaldi, Orion, Chromium.
- **Windows**: Google Chrome, Microsoft Edge, Brave Browser, Firefox, Opera, Vivaldi.
- **Linux**: Google Chrome, Chromium, Brave Browser, Firefox, Opera, Vivaldi.

---

## Permissions & TCC (macOS)

On macOS, accessing user files inside `~/Library/Safari/` or `~/Library/Application Support/` requires the terminal/IDE executing the script to have **Full Disk Access**:

1. Open **System Settings** > **Privacy & Security** > **Full Disk Access**.
2. Enable Full Disk Access for your terminal app (e.g., Terminal, iTerm2) or IDE (e.g., VS Code).
3. If permissions are missing, the script will output information about installed browsers but may fail to read history databases.
