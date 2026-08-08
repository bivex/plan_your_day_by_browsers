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


