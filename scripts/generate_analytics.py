"""Generate real GitHub analytics SVGs for ithlima/ithlima using Python stdlib."""

from __future__ import annotations

import html
import json
import os
import re
import urllib.error
import urllib.request
from datetime import datetime, timezone

USERNAME = "ithlima"
USER_AGENT = "ithlima-profile-analytics/1.0"

FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Inter', Roboto, Helvetica, Arial, sans-serif"
FONT_MONO = "'Cascadia Code', 'JetBrains Mono', 'Fira Code', Consolas, monospace"

LEVEL_COLORS = {
    0: "#191126",
    1: "#32105C",
    2: "#6D28D9",
    3: "#8B35E8",
    4: "#C69AFF",
}

LANG_PALETTE = [
    "#8B35E8",
    "#A855F7",
    "#C69AFF",
    "#7C3AED",
    "#9333EA",
    "#581C87",
]


def fetch_text(url: str, headers: dict[str, str] | None = None, timeout: int = 15) -> str:
    """Fetch a URL and return decoded UTF-8 text."""
    req_headers = {"User-Agent": USER_AGENT}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def fetch_json(url: str, token: str | None = None) -> object:
    """Fetch JSON from GitHub REST API with optional bearer token."""
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return json.loads(fetch_text(url, headers=headers))


def fetch_contributions(username: str) -> tuple[int, list[tuple[str, int]]]:
    """Fetch yearly contribution count and chronologically sorted daily levels."""
    body = fetch_text(f"https://github.com/users/{username}/contributions")
    count_match = re.search(
        r"([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year", body, re.IGNORECASE
    )
    total_contributions = (
        int(count_match.group(1).replace(",", "")) if count_match else 0
    )

    cell_pattern = re.compile(
        r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d+)"'
        r'|data-level="(\d+)"[^>]*data-date="(\d{4}-\d{2}-\d{2})"'
    )
    cells_map: dict[str, int] = {}
    for m in cell_pattern.finditer(body):
        if m.group(1) and m.group(2):
            date_str, level = m.group(1), int(m.group(2))
        else:
            date_str, level = m.group(4), int(m.group(3))
        cells_map[date_str] = max(0, min(4, level))

    # Critical: sort chronologically because GitHub renders table rows by weekday
    sorted_cells = sorted(cells_map.items(), key=lambda item: item[0])
    return total_contributions, sorted_cells


def fetch_repo_and_language_stats(
    username: str,
) -> tuple[int, list[tuple[str, float]], str]:
    """Return (public_repo_count, top_languages_with_pct, source_subtitle)."""
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")

    try:
        rate = fetch_json("https://api.github.com/rate_limit", token=token)
        remaining = int(rate["rate"]["remaining"])  # type: ignore[index]
    except Exception:
        remaining = 0

    if remaining >= 18:
        try:
            user_data = fetch_json(
                f"https://api.github.com/users/{username}", token=token
            )
            public_repos = int(user_data["public_repos"])  # type: ignore[index]
            repos = fetch_json(
                f"https://api.github.com/users/{username}/repos?per_page=100",
                token=token,
            )
            lang_bytes: dict[str, int] = {}
            for repo in repos:  # type: ignore[attr-defined]
                if repo.get("fork"):
                    continue
                repo_name = repo.get("name")
                if not repo_name:
                    continue
                try:
                    langs = fetch_json(
                        f"https://api.github.com/repos/{username}/{repo_name}/languages",
                        token=token,
                    )
                    if isinstance(langs, dict):
                        for lang_name, byte_count in langs.items():
                            lang_bytes[lang_name] = lang_bytes.get(lang_name, 0) + int(
                                byte_count
                            )
                except Exception:
                    continue

            total_bytes = sum(lang_bytes.values())
            if total_bytes > 0:
                sorted_langs = sorted(
                    lang_bytes.items(), key=lambda kv: kv[1], reverse=True
                )
                top = [
                    (name, (val / total_bytes) * 100.0) for name, val in sorted_langs[:6]
                ]
                return public_repos, top, "Por volume de código · GitHub API"
        except Exception:
            pass

    # Fallback: parse public repositories tab HTML honestly
    repos_html = fetch_text(f"https://github.com/{username}?tab=repositories")
    repo_count_match = re.search(
        r'data-tab-item="repositories"[\s\S]*?<span[^>]*class="[^"]*Counter[^"]*"[^>]*>(\d+)</span>',
        repos_html,
    )
    list_section = repos_html.split('id="user-repositories-list"')[-1]
    repo_entries = re.findall(r'itemprop="name codeRepository"', list_section)
    public_repos = (
        int(repo_count_match.group(1))
        if repo_count_match
        else max(len(repo_entries), 1)
    )

    primary_langs = re.findall(
        r'itemprop="programmingLanguage">([^<]+)</span>', list_section
    )
    counts: dict[str, int] = {}
    for lang in primary_langs:
        clean = html.unescape(lang.strip())
        if clean:
            counts[clean] = counts.get(clean, 0) + 1

    total_coded_repos = sum(counts.values())
    sorted_counts = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)
    top = [
        (name, (count / total_coded_repos) * 100.0)
        for name, count in sorted_counts[:6]
    ] if total_coded_repos > 0 else []
    subtitle = f"Por linguagem principal · {total_coded_repos} repositórios"
    return public_repos, top, subtitle


def build_heatmap_columns(
    sorted_cells: list[tuple[str, int]], weeks: int = 26
) -> list[list[tuple[str, int]]]:
    """Group chronologically sorted cells into Sunday-to-Saturday week columns."""
    if not sorted_cells:
        return []

    parsed: list[tuple[datetime, str, int]] = []
    for date_str, level in sorted_cells:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        parsed.append((dt, date_str, level))

    # Align start to Sunday (weekday(): Mon=0..Sun=6 -> Sun=0..Sat=6 via (weekday+1)%7)
    columns: list[list[tuple[str, int]]] = []
    current_col: list[tuple[str, int]] = []

    first_dow = (parsed[0][0].weekday() + 1) % 7
    for _ in range(first_dow):
        current_col.append(("", 0))

    for dt, date_str, level in parsed:
        dow = (dt.weekday() + 1) % 7
        if dow == 0 and current_col:
            while len(current_col) < 7:
                current_col.append(("", 0))
            columns.append(current_col)
            current_col = []
        current_col.append((date_str, level))

    if current_col:
        while len(current_col) < 7:
            current_col.append(("", 0))
        columns.append(current_col)

    return columns[-weeks:]


def render_activity_svg(
    total_contributions: int,
    public_repos: int,
    active_langs_count: int,
    columns: list[list[tuple[str, int]]],
) -> str:
    """Render assets/analytics-activity.svg (440x225)."""
    cells_svg: list[str] = []
    start_x = 38
    start_y = 112
    step = 14
    size = 11

    for col_idx, col in enumerate(columns):
        x = start_x + col_idx * step
        for row_idx, (date_str, level) in enumerate(col):
            if not date_str:
                continue
            y = start_y + row_idx * step
            fill = LEVEL_COLORS.get(level, LEVEL_COLORS[0])
            stroke_attr = ' stroke="#A855F7" stroke-opacity="0.45" stroke-width="0.6"' if level >= 3 else ""
            cells_svg.append(
                f'    <rect x="{x}" y="{y}" width="{size}" height="{size}" rx="2.5" fill="{fill}"{stroke_attr}>'
                f"<title>{html.escape(date_str)} · nível {level}</title></rect>"
            )

    legend_rects: list[str] = []
    for idx in range(5):
        lx = 330 + idx * 14
        legend_rects.append(
            f'  <rect x="{lx}" y="209" width="9" height="9" rx="2" fill="{LEVEL_COLORS[idx]}"/>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="225" viewBox="0 0 440 225" role="img" aria-label="Atividade no GitHub de @{html.escape(USERNAME)}">
  <defs>
    <linearGradient id="actBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#140D20"/>
      <stop offset="100%" stop-color="#100B18"/>
    </linearGradient>
    <linearGradient id="actTopLine" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#32105C" stop-opacity="0.2"/>
      <stop offset="50%" stop-color="#8B35E8" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="#32105C" stop-opacity="0.2"/>
    </linearGradient>
  </defs>

  <rect x="0.75" y="0.75" width="438.5" height="223.5" rx="16" fill="url(#actBg)" stroke="#32105C" stroke-width="1.5"/>
  <line x1="24" y1="1.2" x2="416" y2="1.2" stroke="url(#actTopLine)" stroke-width="1.5"/>

  <!-- Header -->
  <g transform="translate(22, 18)">
    <path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z" fill="#A855F7"/>
  </g>
  <text x="46" y="30" fill="#F3E8FF" font-family="{FONT_SANS}" font-size="14" font-weight="700">Atividade no GitHub</text>
  <text x="416" y="30" text-anchor="end" fill="#C69AFF" font-family="{FONT_MONO}" font-size="11.5">@{html.escape(USERNAME)}</text>

  <!-- KPI Cards -->
  <rect x="22" y="46" width="126" height="48" rx="10" fill="#171024" stroke="#32105C" stroke-width="1"/>
  <text x="34" y="69" fill="#F3E8FF" font-family="{FONT_SANS}" font-size="18" font-weight="700">{total_contributions}</text>
  <text x="34" y="84" fill="#C69AFF" font-family="{FONT_SANS}" font-size="10.5">Contribuições (12m)</text>

  <rect x="157" y="46" width="126" height="48" rx="10" fill="#171024" stroke="#32105C" stroke-width="1"/>
  <text x="169" y="69" fill="#F3E8FF" font-family="{FONT_SANS}" font-size="18" font-weight="700">{public_repos}</text>
  <text x="169" y="84" fill="#C69AFF" font-family="{FONT_SANS}" font-size="10.5">Repositórios públicos</text>

  <rect x="292" y="46" width="126" height="48" rx="10" fill="#171024" stroke="#32105C" stroke-width="1"/>
  <text x="304" y="69" fill="#A855F7" font-family="{FONT_SANS}" font-size="18" font-weight="700">{active_langs_count}</text>
  <text x="304" y="84" fill="#C69AFF" font-family="{FONT_SANS}" font-size="10.5">Linguagens ativas</text>

  <!-- Heatmap container -->
  <text x="22" y="132" fill="#C69AFF" fill-opacity="0.7" font-family="{FONT_MONO}" font-size="8.5">Seg</text>
  <text x="22" y="160" fill="#C69AFF" fill-opacity="0.7" font-family="{FONT_MONO}" font-size="8.5">Qua</text>
  <text x="22" y="188" fill="#C69AFF" fill-opacity="0.7" font-family="{FONT_MONO}" font-size="8.5">Sex</text>

  <g>
{chr(10).join(cells_svg)}
  </g>

  <!-- Footer legend -->
  <text x="22" y="216" fill="#C69AFF" fill-opacity="0.75" font-family="{FONT_SANS}" font-size="9.5">Últimas 26 semanas · calendário real</text>
  <text x="323" y="216" text-anchor="end" fill="#C69AFF" fill-opacity="0.75" font-family="{FONT_SANS}" font-size="9.5">Menos</text>
{chr(10).join(legend_rects)}
  <text x="403" y="216" fill="#C69AFF" fill-opacity="0.75" font-family="{FONT_SANS}" font-size="9.5">Mais</text>
</svg>
'''


def render_languages_svg(
    languages: list[tuple[str, float]], subtitle: str
) -> str:
    """Render assets/analytics-languages.svg (440x225)."""
    top_langs = languages[:6]
    total_pct = sum(pct for _, pct in top_langs) or 100.0

    # Stacked multi-segment bar
    bar_x = 22.0
    bar_y = 54
    bar_w = 396.0
    bar_h = 10
    segments: list[str] = []
    cur_x = bar_x
    for idx, (name, pct) in enumerate(top_langs):
        seg_w = (pct / total_pct) * bar_w
        if idx == len(top_langs) - 1:
            seg_w = max(0.0, (bar_x + bar_w) - cur_x)
        color = LANG_PALETTE[idx % len(LANG_PALETTE)]
        segments.append(
            f'    <rect x="{cur_x:.2f}" y="{bar_y}" width="{seg_w:.2f}" height="{bar_h}" fill="{color}">'
            f"<title>{html.escape(name)}: {pct:.1f}%</title></rect>"
        )
        cur_x += seg_w

    rows: list[str] = []
    row_start_y = 84
    row_step = 22
    track_x = 152
    track_w = 212
    for idx, (name, pct) in enumerate(top_langs):
        y = row_start_y + idx * row_step
        color = LANG_PALETTE[idx % len(LANG_PALETTE)]
        fill_w = max(4.0, (pct / 100.0) * track_w)
        rows.append(
            f'  <circle cx="27" cy="{y}" r="4.5" fill="{color}"/>\n'
            f'  <text x="40" y="{y + 3.5}" fill="#F3E8FF" font-family="{FONT_SANS}" font-size="12" font-weight="600">{html.escape(name)}</text>\n'
            f'  <rect x="{track_x}" y="{y - 4}" width="{track_w}" height="8" rx="4" fill="#191126"/>\n'
            f'  <rect x="{track_x}" y="{y - 4}" width="{fill_w:.2f}" height="8" rx="4" fill="{color}"/>\n'
            f'  <text x="418" y="{y + 3.5}" text-anchor="end" fill="#C69AFF" font-family="{FONT_MONO}" font-size="11">{pct:.1f}%</text>'
        )

    now_label = datetime.now(timezone.utc).strftime("%d/%m/%Y")

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="225" viewBox="0 0 440 225" role="img" aria-label="Linguagens nos repositórios públicos de @{html.escape(USERNAME)}">
  <defs>
    <linearGradient id="langBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#140D20"/>
      <stop offset="100%" stop-color="#100B18"/>
    </linearGradient>
    <linearGradient id="langTopLine" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#32105C" stop-opacity="0.2"/>
      <stop offset="50%" stop-color="#A855F7" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="#32105C" stop-opacity="0.2"/>
    </linearGradient>
    <clipPath id="langBarClip">
      <rect x="22" y="{bar_y}" width="{int(bar_w)}" height="{bar_h}" rx="5"/>
    </clipPath>
  </defs>

  <rect x="0.75" y="0.75" width="438.5" height="223.5" rx="16" fill="url(#langBg)" stroke="#32105C" stroke-width="1.5"/>
  <line x1="24" y1="1.2" x2="416" y2="1.2" stroke="url(#langTopLine)" stroke-width="1.5"/>

  <!-- Header -->
  <g transform="translate(22, 18)">
    <path d="M5.2 3.4L1.4 7.2a1.1 1.1 0 000 1.6l3.8 3.8 1.2-1.2L3.2 8l3.2-3.4-1.2-1.2zm5.6 0L9.6 4.6 12.8 8l-3.2 3.4 1.2 1.2 3.8-3.8a1.1 1.1 0 000-1.6l-3.8-3.8z" fill="#A855F7"/>
  </g>
  <text x="46" y="30" fill="#F3E8FF" font-family="{FONT_SANS}" font-size="14" font-weight="700">Top Linguagens</text>
  <text x="418" y="30" text-anchor="end" fill="#C69AFF" font-family="{FONT_SANS}" font-size="10.5">{html.escape(subtitle)}</text>

  <!-- Stacked progress bar -->
  <rect x="22" y="{bar_y}" width="{int(bar_w)}" height="{bar_h}" rx="5" fill="#191126"/>
  <g clip-path="url(#langBarClip)">
{chr(10).join(segments)}
  </g>

  <!-- Breakdown list -->
{chr(10).join(rows)}

  <!-- Footer -->
  <text x="22" y="215" fill="#C69AFF" fill-opacity="0.75" font-family="{FONT_SANS}" font-size="9.5">Repositórios públicos próprios (sem forks)</text>
  <text x="418" y="215" text-anchor="end" fill="#C69AFF" fill-opacity="0.75" font-family="{FONT_MONO}" font-size="9.5">Atualizado em {now_label}</text>
</svg>
'''


def main() -> None:
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    assets_dir = os.path.join(repo_root, "assets")
    os.makedirs(assets_dir, exist_ok=True)

    total_contributions, sorted_cells = fetch_contributions(USERNAME)
    public_repos, top_langs, subtitle = fetch_repo_and_language_stats(USERNAME)
    columns = build_heatmap_columns(sorted_cells, weeks=26)

    activity_svg = render_activity_svg(
        total_contributions=total_contributions,
        public_repos=public_repos,
        active_langs_count=len(top_langs),
        columns=columns,
    )
    languages_svg = render_languages_svg(languages=top_langs, subtitle=subtitle)

    with open(os.path.join(assets_dir, "analytics-activity.svg"), "w", encoding="utf-8") as f:
        f.write(activity_svg)
    with open(os.path.join(assets_dir, "analytics-languages.svg"), "w", encoding="utf-8") as f:
        f.write(languages_svg)

    print(
        f"Generated analytics SVGs: contributions={total_contributions}, "
        f"public_repos={public_repos}, langs={len(top_langs)} ({subtitle})"
    )


if __name__ == "__main__":
    main()
