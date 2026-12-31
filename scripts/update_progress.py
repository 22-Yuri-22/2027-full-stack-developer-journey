#!/usr/bin/env python3
"""Update progress.svg based on completed daily logs."""
from datetime import date, timedelta
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "daily-logs"
CARD = ROOT / "progress.svg"
START = date(2027, 1, 1)
END = date(2027, 12, 31)
TOTAL = (END - START).days + 1

def is_completed(path: Path) -> bool:
    try:
        content = path.read_text(encoding="utf-8")
    except OSError:
        return False
    front_matter = re.match(r"\A---\s*\n(.*?)\n---", content, re.S)
    if not front_matter:
        return False
    return bool(re.search(r"(?mi)^status:\s*completed\s*$", front_matter.group(1)))

completed_dates = set()
if LOG_DIR.exists():
    for path in LOG_DIR.glob("2027-??-??.md"):
        try:
            logged_date = date.fromisoformat(path.stem)
        except ValueError:
            continue
        if START <= logged_date <= END and is_completed(path):
            completed_dates.add(logged_date)

count = len(completed_dates)
percent = count / TOTAL * 100
last = max(completed_dates).strftime("%b %d") if completed_dates else "None yet"

longest = run = 0
for i in range(TOTAL):
    run = run + 1 if START + timedelta(i) in completed_dates else 0
    longest = max(longest, run)

def text(x, y, value, size=13, color="#94a3b8", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" {extra}>{value}</text>'

svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="820" height="340" viewBox="0 0 820 340" font-family="Segoe UI, Arial, sans-serif">',
    '<defs><linearGradient id="g"><stop offset="0" stop-color="#22d3ee"/><stop offset="1" stop-color="#a78bfa"/></linearGradient></defs>',
    '<rect width="820" height="340" rx="20" fill="#0f172a"/>',
    text(32, 42, "2027 PROGRESS", 15, "#e2e8f0", 'font-weight="700" letter-spacing="3"'),
    '<circle cx="100" cy="124" r="56" fill="none" stroke="#1e293b" stroke-width="13"/>',
]
if count:
    svg.append(f'<circle cx="100" cy="124" r="56" fill="none" stroke="url(#g)" stroke-width="13" stroke-linecap="round" pathLength="100" stroke-dasharray="{percent:.2f} 100" transform="rotate(-90 100 124)"/>')
svg.append(text(100, 132, f"{percent:.1f}%", 24, "#f8fafc", 'text-anchor="middle" font-weight="800"'))

tiles = [("Days logged", count), ("Days remaining", TOTAL - count), ("Longest streak", longest), ("Last entry", last)]
for i, (label, value) in enumerate(tiles):
    x = 196 + i * 150
    svg.append(f'<rect x="{x}" y="84" width="138" height="80" rx="12" fill="#1e293b"/>')
    svg.append(text(x + 14, 122, value, 24, "#f8fafc", 'font-weight="700"'))
    svg.append(text(x + 14, 147, label))

# one square per day, one column per week
offset = START.weekday()
for i in range(TOTAL):
    day = START + timedelta(i)
    week, row = divmod(i + offset, 7)
    x, y = 33 + week * 14.2, 213 + row * 14.2
    fill = "url(#g)" if day in completed_dates else "#1e293b"
    if day.day == 1:
        svg.append(text(f"{x:.1f}", 204, day.strftime("%b"), 11))
    svg.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="11" height="11" rx="3" fill="{fill}"/>')

svg.append("</svg>")
CARD.write_text("\n".join(svg), encoding="utf-8")
print(f"Updated progress: {count}/{TOTAL} ({percent:.1f}%).")
