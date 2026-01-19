import re
import datetime

def normalize_title(title: str) -> str:
    title = title.lower()
    title = re.sub(r'[^a-z0-9]+', ' ', title)
    title = re.sub(r'\s+', ' ', title)
    return title.strip()

def chunk_text(text: str, chunk_size: int = 4096) -> list[str]:
    return [text[i:i + chunk_size] for i in range(0, len(text), chunk_size)]

def humanize_timedelta(td: datetime.timedelta) -> str:
    if td.total_seconds() <= 0:
        return "Expired"
    
    days = td.days
    hours, remainder = divmod(td.seconds, 3600)
    minutes, _ = divmod(remainder, 60)

    parts = []
    if days > 0:
        parts.append(f"{days} day{'s' if days != 1 else ''}")
    if hours > 0:
        parts.append(f"{hours} hour{'s' if hours != 1 else ''}")
    if not parts and minutes > 0:
        parts.append(f"{minutes} minute{'s' if minutes != 1 else ''}")

    if not parts:
        return "less than a minute"
        
    return ", ".join(parts)
