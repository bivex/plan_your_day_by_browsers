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

