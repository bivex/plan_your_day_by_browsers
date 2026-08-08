from urllib.parse import urlparse, parse_qs

class SearchQueryExtractor:
    @staticmethod
    def extract(url: str) -> str:
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            query_params = parse_qs(parsed.query)
            
            # Check standard search engines
            if any(engine in domain for engine in ["google.", "bing.com", "duckduckgo.com", "yahoo.com", "yandex.", "ecosia.org"]):
                if 'q' in query_params:
                    return query_params['q'][0]
                elif 'p' in query_params:
                    return query_params['p'][0]
                    
            # Check YouTube
            if "youtube.com" in domain:
                if "search_query" in query_params:
                    return query_params["search_query"][0]
        except Exception:
            pass
        return None


class ActivityCategorizer:
    @staticmethod
    def extract_domain(url: str) -> str:
        try:
            netloc = urlparse(url).netloc.lower()
            if netloc.startswith("www."):
                netloc = netloc[4:]
            return netloc
        except Exception:
            return ""

    @staticmethod
    def categorize(url: str) -> str:
        domain = ActivityCategorizer.extract_domain(url)
        url_lower = url.lower()
        
        # 🤖 AI & LLM Assistants
        ai_patterns = [
            "chatgpt.com", "openai.com", "claude.ai", "anthropic.com",
            "perplexity.ai", "deepseek.com", "huggingface.co", "copilot.microsoft.com",
            "gemini.google.com", "poe.com", "v0.dev", "replit.com", "bolt.new",
            "cursor.sh", "cursor.com"
        ]
        if any(p in domain for p in ai_patterns):
            return "🤖 AI & Code Assistants"
            
        # 💻 Development & Tech
        dev_patterns = [
            "github.com", "gitlab.com", "bitbucket.org", "stackoverflow.com",
            "stackexchange.com", "pypi.org", "npmjs.com", "crates.io", "pkg.go.dev",
            "python.org", "developer.mozilla.org", "developer.apple.com", "w3schools.com",
            "geeksforgeeks.org", "habr.com", "dev.to", "localhost", "127.0.0.1",
            "codepen.io", "codesandbox.io", "gitbook.io", "gitbook.com", "readthedocs.io"
        ]
        if any(p in domain for p in dev_patterns) or "docs." in domain or "api." in domain:
            return "💻 Dev & Technical Docs"
            
        # 🔍 Search Engines
        search_patterns = [
            "google.", "bing.com", "duckduckgo.com", "yahoo.com", "yandex.",
            "ecosia.org", "baidu.com", "kagi.com", "search.brave.com"
        ]
        if any(p in domain for p in search_patterns):
            return "🔍 Search Engines"
            
        # 📺 Media & Streaming
        media_patterns = [
            "youtube.com", "youtu.be", "vimeo.com", "netflix.com", "spotify.com",
            "soundcloud.com", "twitch.tv", "megogo.net", "deezer.com"
        ]
        if any(p in domain for p in media_patterns):
            return "📺 Media & Streaming"
            
        # 💬 Social & Messaging
        social_patterns = [
            "t.me", "telegram.org", "whatsapp.com", "discord.com", "slack.com",
            "reddit.com", "twitter.com", "x.com", "linkedin.com", "facebook.com",
            "instagram.com", "tiktok.com", "mail.google.com", "outlook.office.com",
            "proton.me"
        ]
        if any(p in domain for p in social_patterns):
            return "💬 Social & Messaging"
            
        # 📰 News & Reading
        news_patterns = [
            "wikipedia.org", "arxiv.org", "scholar.google.com", "medium.com",
            "substack.com", "bbc.com", "cnn.com", "pravda.com.ua", "ukr.net", "nytimes.com"
        ]
        if any(p in domain for p in news_patterns):
            return "📰 News & Articles"
            
        # 🛒 Shopping & Services
        shop_patterns = [
            "amazon.com", "ebay.com", "aliexpress.com", "rozetka.com.ua", "prom.ua", "privat24.ua"
        ]
        if any(p in domain for p in shop_patterns):
            return "🛒 Shopping & Services"
            
        return "🌐 Other Web Activity"


class SystemActivityCategorizer:
    _bundle_map = {
        "com.googlecode.iterm2": "iTerm2 Terminal",
        "com.apple.Terminal": "Apple Terminal",
        "com.microsoft.VSCode": "VS Code",
        "com.github.GitHubClient": "GitHub Desktop",
        "com.apple.dt.Xcode": "Xcode",
        "com.apple.Safari": "Safari",
        "com.google.Chrome": "Google Chrome",
        "org.mozilla.firefox": "Firefox",
        "com.brave.Browser": "Brave Browser",
        "company.thebrowser.Browser": "Arc Browser",
        "com.tinyspeck.slackmacgap": "Slack",
        "com.hnc.Discord": "Discord",
        "com.tdesktop.Telegram": "Telegram",
        "ru.keepcoder.Telegram": "Telegram",
        "com.viber.osx": "Viber",
        "com.apple.finder": "Finder",
        "com.apple.Preview": "Preview (PDF/Images)",
        "com.apple.TextEdit": "TextEdit",
        "com.apple.Notes": "Apple Notes",
        "com.apple.Music": "Apple Music",
        "com.spotify.client": "Spotify",
        "com.apple.iCal": "Calendar",
        "com.apple.mail": "Apple Mail",
        "com.apple.systempreferences": "System Settings",
        "com.apple.SystemSettings": "System Settings",
        "com.pdfeditor.pdfeditormac": "PDF Editor"
    }

    @staticmethod
    def map_bundle_id(bundle_id: str) -> str:
        if bundle_id in SystemActivityCategorizer._bundle_map:
            return SystemActivityCategorizer._bundle_map[bundle_id]
        
        # Fallback formatting: e.g. "com.apple.calculator" -> "Calculator"
        parts = bundle_id.split(".")
        if len(parts) > 1:
            name = parts[-1]
            return name.replace("-", " ").replace("_", " ").title()
        return bundle_id

    @staticmethod
    def categorize_command(cmd: str) -> str:
        cmd_trim = cmd.strip()
        if not cmd_trim:
            return "Empty"
            
        first_word = cmd_trim.split()[0].lower()
        
        if first_word in ["git", "gh"]:
            return "🔧 Git & Version Control"
        elif first_word in ["python", "python3", "pip", "pytest", "poetry", "venv"]:
            return "🐍 Python Development"
        elif first_word in ["node", "npm", "yarn", "pnpm", "npx", "bun"]:
            return "⚡ Node.js / JavaScript"
        elif first_word in ["docker", "docker-compose", "kubectl", "helm"]:
            return "🐳 Containers & DevOps"
        elif first_word in ["cd", "ls", "pwd", "mkdir", "rm", "cp", "mv", "touch", "open", "cat"]:
            return "📁 File & Navigation"
        elif first_word in ["agy", "claude", "gpt", "ollama"]:
            return "🤖 AI & Agent CLI"
        elif first_word in ["brew", "sudo", "ps", "top", "kill", "curl", "wget", "chmod"]:
            return "⚙️ System & Package Management"
        else:
            return f"💻 CLI ({first_word})"


class WorkReportGenerator:
    @staticmethod
    def generate_markdown(summary) -> str:
        from_str = summary.from_time.strftime("%Y-%m-%d %H:%M:%S")
        to_str = summary.to_time.strftime("%Y-%m-%d %H:%M:%S")

        md = []
        md.append("# 📋 Звіт про роботу та контекст активності / Work Activity Report")
        md.append(f"**Період:** `{from_str} — {to_str}`\n")

        md.append("## 📊 Загальні метрики активності:")
        md.append(f"- 🌐 **Всього веб-візитів:** {summary.total_visits}")
        if summary.system_items:
            md.append(f"- 🖥️ **Записів системної активності:** {len(summary.system_items)}")
        md.append("")

        if summary.app_usage_summary:
            md.append("## 📱 Екранний час та використання програм (Screen Time):")
            md.append("| Програма | Активний час | Сесій | Опис активності |")
            md.append("|---|---|---|---|")
            for app, dur, count in summary.app_usage_summary[:10]:
                time_str = f"{dur / 60:.1f} хв" if dur >= 60 else f"{int(dur)} сек"
                desc = "Розробка / Термінал" if "Terminal" in app or "iTerm" in app or "Code" in app or "Xcode" in app else \
                       "Браузер / Дослідження" if "Safari" in app or "Chrome" in app or "Firefox" in app or "Arc" in app else \
                       "Комунікація" if "Telegram" in app or "Viber" in app or "Slack" in app or "Discord" in app else \
                       "Робота з файлами / Документами"
                md.append(f"| **{app}** | {time_str} | {count} | {desc} |")
            md.append("")

        if summary.top_domains:
            md.append("## 🌐 Ключові веб-ресурси (Top Work Destinations):")
            for idx, (domain, count) in enumerate(summary.top_domains[:10], 1):
                md.append(f"{idx}. `{domain}` — **{count}** візитів")
            md.append("")

        if summary.search_queries:
            md.append("## 🔍 Основні напрямки пошуку (Search Queries):")
            unique_queries = []
            seen = set()
            for sq in summary.search_queries:
                q = sq["query"].strip()
                if q and q not in seen:
                    seen.add(q)
                    unique_queries.append(f"- \"{q}\"")
                if len(unique_queries) >= 12:
                    break
            md.extend(unique_queries)
            md.append("")

        md.append("## 📌 Готовий підсумок для Daily Standup / Робочого звіту:")
        md.append("> **Основний фокус активності:**")
        
        # Build highlights
        top_apps = [app for app, _, _ in summary.app_usage_summary[:3]] if summary.app_usage_summary else []
        top_sites = [domain for domain, _ in summary.top_domains[:4]] if summary.top_domains else []

        if top_apps:
            md.append(f"> - **Основні інструменти:** {', '.join(top_apps)}")
        if top_sites:
            md.append(f"> - **Ключові веб-ресурси:** {', '.join(top_sites)}")
        md.append("> - **Завдання:** Розробка проектів, тестування, технічний пошук інформації та комунікації.")

        return "\n".join(md)



