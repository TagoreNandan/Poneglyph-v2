import os

# Characters kept per source. 5 sources x 2,500 chars keeps one report prompt
# comfortably inside Groq's free-tier tokens-per-minute limit.
MAX_SOURCE_CHARS = int(os.getenv("MAX_SOURCE_CHARS", "2500"))


def summarize_source(source):
    content = (
        source.get("raw_content")
        or source.get("content")
        or ""
    )
    
    # Return directly truncated content to save Gemini calls/tokens
    truncated = content.strip()
    if len(truncated) > MAX_SOURCE_CHARS:
        truncated = truncated[:MAX_SOURCE_CHARS] + "..."
        
    return {
        "title": source["title"],
        "url": source["url"],
        "content": truncated
    }