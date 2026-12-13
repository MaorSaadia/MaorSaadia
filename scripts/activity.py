"""Render 26 full weeks from the GraphQL response in .github/workflows/activity.yml."""
import json
import sys
from datetime import date, timedelta
from pathlib import Path

LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "activity"


def calendar(data):
    if data.get("errors"):
        raise ValueError("GitHub could not return a complete calendar")
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = {
        date.fromisoformat(day["date"]): LEVELS.index(day["contributionLevel"])
        for week in weeks for day in week["contributionDays"]
    }
    # Exclude the week in progress. GitHub starts each week on Sunday.
    last = max(days)
    end = last - timedelta(days=(last.weekday() + 1) % 7 + 1)
    start = end - timedelta(days=181)
    # Missing data must fail the refresh, never count as zero.
    levels = [days[start + timedelta(days=i)] for i in range(182)]
    return start, end, levels


def render(start, end, levels, dark):
    if dark:
        surface, border, ink, muted = "#161B22", "#30363D", "#F0F6FC", "#AAB6C4"
        colors = ["#2B333F", "#147B64", "#1FAE80", "#34D399", "#A2FFDF"]
    else:
        surface, border, ink, muted = "#F8FAFC", "#D3DCE6", "#10182B", "#46556A"
        colors = ["#DFE6EE", "#9DE8CF", "#34C999", "#0D9168", "#045D4C"]
    active = sum(level > 0 for level in levels)
    period = f"{start:%d %b %Y} – {end:%d %b %Y}"
    dots = "\n".join(
        f'    <rect x="{386 + (i // 7) * 30}" y="{23 + (i % 7) * 30}" width="23" height="23" rx="6" fill="{colors[level]}"/>'
        for i, level in enumerate(levels)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="250" viewBox="0 0 1200 250" role="img" aria-labelledby="title">
  <title id="title">{active} days with GitHub contributions, {period}</title>
  <rect x="1" y="1" width="1198" height="248" rx="24" fill="{surface}" stroke="{border}" stroke-width="2"/>
  <style>
    .compact {{display:none}}
    @media (max-width:580px) {{
      .full {{display:none}}
      .compact {{display:inline}}
    }}
  </style>
  <g font-family="Arial, Helvetica, sans-serif">
    <g class="full">\n    <text x="42" y="111" font-size="86" font-weight="700" letter-spacing="-4" fill="{ink}">{active}</text>
      <text x="44" y="152" font-size="28" font-weight="600" fill="{ink}">Active days</text>
      <text x="44" y="197" font-size="23" fill="{muted}">{period}</text>
    </g>
    <g class="compact" text-anchor="middle">
      <text x="190" y="100" font-size="100" font-weight="700" fill="{ink}">{active}</text>
      <text x="190" y="154" font-size="46" font-weight="600" fill="{ink}">Active days</text>
      <text x="190" y="210" font-size="36" fill="{muted}">{start:%b ’%y} – {end:%b ’%y}</text>
    </g>
  </g>
  <g>
{dots}
  </g>
</svg>
"""


if __name__ == "__main__":
    values = calendar(json.load(sys.stdin))
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for theme in ("light", "dark"):
        (OUTPUT / f"{theme}.svg").write_text(
            render(*values, dark=theme == "dark"), encoding="utf-8", newline="\n"
        )
