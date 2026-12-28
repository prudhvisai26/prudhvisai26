import os
import re
import sys
import json
import html
import itertools
import datetime as dt
import urllib.request
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor


# ============================================================
# PROFILE CONFIGURATION
# ============================================================

GITHUB_USERNAME = "prudhvisai26"
LEETCODE_USERNAME = "prudhvisai26"

ASSETS = Path("assets")
ASSETS.mkdir(parents=True, exist_ok=True)

TODAY = dt.datetime.now(dt.timezone.utc).date()

GITHUB_TOKEN = os.getenv("GH_TOKEN", "")

BACKGROUND = "#0D1525"
CARD = "#151D31"
BORDER = "#29374F"

WHITE = "#F1F5F9"
MUTED = "#94A3B8"

PURPLE = "#A78BFA"
BLUE = "#38BDF8"
GREEN = "#2DD4BF"
YELLOW = "#FBBF24"
RED = "#FB7185"


# ============================================================
# API REQUESTS
# ============================================================

def fetch(url):
    headers = {
        "User-Agent": "Prudhvi-GitHub-Activity"
    }

    if url.startswith("https://api.github.com/"):
        headers["Accept"] = "application/vnd.github+json"

        if GITHUB_TOKEN:
            headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

    request = urllib.request.Request(
        url,
        headers=headers
    )

    with urllib.request.urlopen(request, timeout=15) as response:
        return response.read().decode("utf-8")


def fetch_json(url):
    return json.loads(fetch(url))


# ============================================================
# STREAK CALCULATION
# ============================================================

def calculate_activity(calendar):

    days = []

    for i in reversed(range(365)):
        date = TODAY - dt.timedelta(days=i)
        days.append(calendar.get(str(date), 0))

    active_days = sum(value > 0 for value in days)

    streaks = [
        len(list(group))
        for active, group in itertools.groupby(days, bool)
        if active
    ]

    longest_streak = max(streaks, default=0)

    current_streak = 0

    # Today may still be in progress.
    recent_days = days if days[-1] else days[:-1]

    for value in reversed(recent_days):
        if not value:
            break

        current_streak += 1

    return {
        "date": str(TODAY),
        "days": days,
        "current": current_streak,
        "best": longest_streak,
        "active": active_days,
    }


# ============================================================
# GITHUB STATISTICS
# ============================================================

def get_github():

    api = "https://api.github.com"

    repositories = []

    for page in range(1, 101):

        url = (
            f"{api}/users/{GITHUB_USERNAME}/repos"
            f"?per_page=100&page={page}"
        )

        batch = fetch_json(url)

        if not isinstance(batch, list):
            raise ValueError("Invalid GitHub repository response")

        repositories.extend(batch)

        if len(batch) < 100:
            break

    if not repositories:
        raise ValueError("No public repositories found")

    total_repos = len(repositories)

    total_stars = sum(
        repo["stargazers_count"]
        for repo in repositories
    )

    # Public authored commits
    commit_data = fetch_json(
        f"{api}/search/commits"
        f"?q=author:{GITHUB_USERNAME}&per_page=1"
    )

    # Public authored pull requests
    pr_data = fetch_json(
        f"{api}/search/issues"
        f"?q=author:{GITHUB_USERNAME}+type:pr&per_page=1"
    )

    if commit_data.get("incomplete_results"):
        raise ValueError("Incomplete commit statistics")

    if pr_data.get("incomplete_results"):
        raise ValueError("Incomplete PR statistics")

    total_commits = commit_data["total_count"]
    total_prs = pr_data["total_count"]

    # Primary languages of original repositories
    language_counts = Counter(
        repo["language"]
        for repo in repositories
        if repo.get("language") and not repo["fork"]
    )

    top_languages = language_counts.most_common(4)

    remaining = (
        sum(language_counts.values())
        - sum(value for _, value in top_languages)
    )

    if remaining:
        top_languages.append(("Other", remaining))

    # Public GitHub contribution calendar
    contribution_html = fetch(
        f"https://github.com/users/"
        f"{GITHUB_USERNAME}/contributions"
    )

    matches = re.findall(
        r'data-date="([0-9-]+)"[^>]*?data-level="([0-4])"',
        contribution_html
    )

    contribution_calendar = {
        date: int(level)
        for date, level in matches
    }

    if len(contribution_calendar) < 365:
        raise ValueError("Incomplete contribution calendar")

    if str(TODAY) not in contribution_calendar:
        raise ValueError("Contribution calendar is outdated")

    activity = calculate_activity(contribution_calendar)

    return {
        **activity,
        "username": GITHUB_USERNAME,
        "metrics": {
            "Repositories": total_repos,
            "Commits": total_commits,
            "Stars": total_stars,
            "Pull Requests": total_prs,
        },
        "bars": dict(top_languages),
    }


# ============================================================
# LEETCODE STATISTICS
# ============================================================

def get_leetcode():

    url = (
        "https://leetcode-api-faisalshohag.vercel.app/"
        f"{LEETCODE_USERNAME}"
    )

    data = fetch_json(url)

    difficulty = {
        "Easy": int(data["easySolved"]),
        "Medium": int(data["mediumSolved"]),
        "Hard": int(data["hardSolved"]),
    }

    total_solved = int(data["totalSolved"])

    if sum(difficulty.values()) != total_solved:
        raise ValueError("Invalid LeetCode difficulty counts")

    raw_calendar = data.get("submissionCalendar", {})

    if isinstance(raw_calendar, str):
        raw_calendar = json.loads(raw_calendar)

    if not raw_calendar:
        raise ValueError("LeetCode calendar unavailable")

    submission_calendar = {}

    for timestamp, count in raw_calendar.items():

        date = dt.datetime.fromtimestamp(
            int(timestamp),
            dt.timezone.utc
        ).date()

        submission_calendar[str(date)] = int(count)

    activity = calculate_activity(submission_calendar)

    ranking = data.get("ranking")

    metrics = {
        "Solved": total_solved,
        "Active Days": activity["active"],
    }

    if ranking:
        metrics["Global Rank"] = f"#{int(ranking):,}"

    return {
        **activity,
        "username": LEETCODE_USERNAME,
        "metrics": metrics,
        "bars": difficulty,
    }


# ============================================================
# SVG DASHBOARD GENERATOR
# ============================================================

def generate_svg(platform, data):

    is_github = platform == "github"

    title = "GitHub" if is_github else "LeetCode"

    accent = PURPLE if is_github else YELLOW

    if is_github:
        bar_colors = [
            "#A78BFA",
            "#38BDF8",
            "#2DD4BF",
            "#FBBF24",
            "#94A3B8",
        ]

        heat_colors = [
            "#202940",
            "#342C60",
            "#514397",
            "#8064DB",
            "#C4B5FD",
        ]

    else:
        bar_colors = [
            "#2DD4BF",
            "#FBBF24",
            "#FB7185",
        ]

        heat_colors = [
            "#202940",
            "#10423F",
            "#14766C",
            "#20B8A6",
            "#5EEAD4",
        ]

    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" '
        'width="1000" height="465" '
        'viewBox="0 0 1000 465" role="img">',

        f'<title>{title} activity for '
        f'{html.escape(data["username"])}</title>',

        """
        <defs>
          <linearGradient id="background"
                          x1="0" y1="0"
                          x2="1" y2="1">
            <stop offset="0%" stop-color="#111B30"/>
            <stop offset="100%" stop-color="#0D1322"/>
          </linearGradient>

          <style>
            text {
              font-family: Arial, Helvetica, sans-serif;
            }

            .mono {
              font-family: "Courier New", monospace;
            }
          </style>
        </defs>
        """,

        '<rect x="1" y="1" width="998" height="463" '
        'rx="22" fill="url(#background)" '
        'stroke="#29374F" stroke-width="2"/>',

        f'<rect x="1" y="35" width="5" height="395" '
        f'rx="3" fill="{accent}"/>'
    ]

    def text(
        x, y, value,
        size=16,
        color=WHITE,
        weight=400,
        anchor="start",
        mono=False
    ):

        css = 'class="mono"' if mono else ""

        safe_value = html.escape(str(value))

        svg.append(
            f'<text x="{x}" y="{y}" '
            f'font-size="{size}" '
            f'font-weight="{weight}" '
            f'fill="{color}" '
            f'text-anchor="{anchor}" '
            f'{css}>{safe_value}</text>'
        )

    def rect(x, y, width, height, color, radius=6):

        svg.append(
            f'<rect x="{x}" y="{y}" '
            f'width="{width}" height="{height}" '
            f'rx="{radius}" fill="{color}"/>'
        )

    def circle(x, y, radius, color):

        svg.append(
            f'<circle cx="{x}" cy="{y}" '
            f'r="{radius}" fill="{color}"/>'
        )

    # --------------------------------------------------------
    # HEADER
    # --------------------------------------------------------

    rect(30, 24, 44, 44, CARD, 12)

    if is_github:

        svg.append(
            f'<path d="M44 38V54Q44 59 49 59H57'
            f'M44 48H55Q61 48 61 42V38" '
            f'fill="none" stroke="{accent}" '
            f'stroke-width="2.5"/>'
        )

        circle(44, 37, 4, accent)
        circle(61, 37, 4, accent)
        circle(58, 59, 4, accent)

    else:

        svg.append(
            f'<path d="M57 34L44 47L57 60'
            f'M50 47H65" '
            f'fill="none" stroke="{accent}" '
            f'stroke-width="3.5" '
            f'stroke-linecap="round" '
            f'stroke-linejoin="round"/>'
        )

    text(
        89, 47,
        title,
        27,
        WHITE,
        700
    )

    text(
        90, 67,
        f'@{data["username"]}',
        14,
        MUTED,
        mono=True
    )

    rect(750, 31, 220, 32, CARD, 16)

    text(
        860, 52,
        f'Updated {data["date"]}',
        14,
        MUTED,
        anchor="middle",
        mono=True
    )

    # --------------------------------------------------------
    # STATISTICS CARDS
    # --------------------------------------------------------

    metrics = dict(data["metrics"])

    metrics["Current Streak"] = f'{data["current"]}d'
    metrics["Best · 365d"] = f'{data["best"]}d'

    gap = 10
    total_width = 940
    count = len(metrics)

    card_width = (
        total_width - (count - 1) * gap
    ) / count

    for index, (name, value) in enumerate(metrics.items()):

        x = 30 + index * (card_width + gap)

        rect(
            round(x, 2),
            88,
            round(card_width, 2),
            85,
            CARD,
            12
        )

        text(
            x + card_width / 2,
            115,
            name,
            14,
            MUTED,
            500,
            "middle"
        )

        display = (
            f"{value:,}"
            if isinstance(value, int)
            else value
        )

        number_color = (
            accent
            if "Streak" in name or "Best" in name
            else WHITE
        )

        text(
            x + card_width / 2,
            151,
            display,
            25,
            number_color,
            700,
            "middle"
        )

    # --------------------------------------------------------
    # DISTRIBUTION BAR
    # --------------------------------------------------------

    section_title = (
        "REPOSITORIES BY PRIMARY LANGUAGE"
        if is_github
        else "PROBLEMS SOLVED BY DIFFICULTY"
    )

    text(
        30, 205,
        section_title,
        14,
        MUTED,
        600,
        mono=True
    )

    bars = data["bars"]

    total = max(1, sum(bars.values()))

    rect(30, 220, 940, 13, "#202940", 6)

    position = 30

    for index, (name, value) in enumerate(bars.items()):

        width = 940 * value / total

        if width > 0:

            rect(
                round(position, 2),
                220,
                round(width, 2),
                13,
                bar_colors[index],
                3
            )

        position += width

    legend_width = 940 / max(len(bars), 1)

    for index, (name, value) in enumerate(bars.items()):

        x = 35 + index * legend_width

        circle(
            x,
            258,
            5,
            bar_colors[index]
        )

        label = f"{name}  {value}"

        text(
            x + 13,
            264,
            label,
            15,
            "#CBD5E1",
            500
        )

    # --------------------------------------------------------
    # CONTRIBUTION HEATMAP
    # --------------------------------------------------------

    calendar_title = (
        "CONTRIBUTION ACTIVITY"
        if is_github
        else "SUBMISSION ACTIVITY"
    )

    text(
        30,
        300,
        calendar_title,
        14,
        MUTED,
        600,
        mono=True
    )

    text(
        970,
        300,
        "Last 52 weeks",
        14,
        MUTED,
        anchor="end"
    )

    days = data["days"][-364:]

    for index, level in enumerate(days):

        column = index // 7
        row = index % 7

        x = 30 + column * 18.1
        y = 315 + row * 15

        if is_github:
            intensity = min(4, int(level))

        elif level == 0:
            intensity = 0

        elif level <= 2:
            intensity = 1

        elif level <= 5:
            intensity = 2

        elif level <= 10:
            intensity = 3

        else:
            intensity = 4

        rect(
            round(x, 2),
            y,
            15,
            12,
            heat_colors[intensity],
            2
        )

    # --------------------------------------------------------
    # FOOTER
    # --------------------------------------------------------

    text(
        30,
        445,
        f'{data["active"]} active days in the last 365 days',
        14,
        MUTED
    )

    text(
        750,
        445,
        "Less",
        13,
        MUTED
    )

    for index, color in enumerate(heat_colors):

        rect(
            790 + index * 25,
            433,
            17,
            13,
            color,
            3
        )

    text(
        970,
        445,
        "More",
        13,
        MUTED,
        anchor="end"
    )

    svg.append("</svg>")

    return "\n".join(svg)


# ============================================================
# SAFE FILE UPDATES
# ============================================================

def atomic_write(path, contents):

    temporary = path.with_suffix(path.suffix + ".tmp")

    temporary.write_text(
        contents,
        encoding="utf-8"
    )

    temporary.replace(path)


def update_dashboard(platform):

    try:

        if platform == "github":
            data = get_github()

        else:
            data = get_leetcode()

        svg = generate_svg(platform, data)

        # Validate SVG before replacing the previous dashboard.
        import xml.etree.ElementTree as ET
        ET.fromstring(svg)

        atomic_write(
            ASSETS / f"{platform}.svg",
            svg
        )

        atomic_write(
            ASSETS / f"{platform}.json",
            json.dumps(data, indent=2)
        )

        print(f"Successfully updated {platform}")
        print(data["metrics"])

        return True

    except Exception as error:

        print(
            f"::warning::{platform} update failed: {error}"
        )

        print("Keeping the previous dashboard if available.")

        return False


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    with ThreadPoolExecutor(max_workers=2) as executor:

        results = list(
            executor.map(
                update_dashboard,
                ["github", "leetcode"]
            )
        )

    if not any(results):
        sys.exit(1)

    print("Activity dashboard refresh completed.")
