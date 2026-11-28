import base64
import json
import math
import os
import urllib.request
from datetime import datetime, timezone

USERNAME = os.environ.get("GITHUB_ACTOR", "Dhy4n-117")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
DISPLAY_NAME = "Dhyan"
ROLE_TITLE = "AI & ML Engineer"

# Pin specific repos to feature in the 2x2 grid (falls back to your top repos if not found)
FEATURED_REPOS = [
    "Sentiment-Analysis",
    "Vanguard",
    "CodeGraph",
    "Deep-Hedging-with-Distributional-RL",
]


def graphql_query(query: str, variables: dict) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "Profile-SVG-Generator",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_avatar_base64(url: str) -> str:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Profile-SVG-Generator"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            b64 = base64.b64encode(resp.read()).decode("ascii")
            return f"data:image/png;base64,{b64}"
    except Exception:
        return ""


def esc(text: str) -> str:
    return (
        (text or "")
        .replace("&", "&")
        .replace("<", "<")
        .replace(">", ">")
        .replace('"', """)
    )


def get_github_data() -> dict:
    query = """
    query($login: String!) {
      user(login: $login) {
        avatarUrl(size: 160)
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                contributionCount
                date
                weekday
              }
            }
          }
        }
        repositories(first: 50, ownerAffiliations: OWNER, isFork: false, orderBy: {field: UPDATED_AT, direction: DESC}) {
          nodes {
            name
            description
            stargazerCount
            updatedAt
            primaryLanguage {
              name
              color
            }
            languages(first: 5, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node {
                  name
                  color
                }
              }
            }
            repositoryTopics(first: 3) {
              nodes {
                topic {
                  name
                }
              }
            }
          }
        }
      }
    }
    """
    res = graphql_query(query, {"login": USERNAME})
    return res["data"]["user"]


def build_header_svg(avatar_b64: str, total_stars: int, top_langs: list[str]) -> str:
    pills_svg = ""
    px = 148
    for lang in top_langs[:4]:
        w = max(68, len(lang) * 9 + 26)
        pills_svg += f"""
        <rect x="{px}" y="102" width="{w}" height="24" rx="12" fill="#131c2e" stroke="#26354d" stroke-width="1"/>
        <text x="{px + w / 2}" y="118" fill="#cbd5e1" font-family="system-ui, -apple-system, sans-serif" font-size="11" font-weight="600" text-anchor="middle">{esc(lang)}</text>
        """
        px += w + 10

    avatar_el = (
        f'<image href="{avatar_b64}" x="36" y="32" width="88" height="88" clip-path="url(#avatarClip)"/>'
        if avatar_b64
        else '<circle cx="80" cy="76" r="44" fill="#1e293b"/>'
    )

    return f"""<svg width="860" height="156" viewBox="0 0 860 156" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="cardBg" x1="0" y1="0" x2="860" y2="156" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0b111e"/>
      <stop offset="55%" stop-color="#0f172a"/>
      <stop offset="100%" stop-color="#09151e"/>
    </linearGradient>
    <radialGradient id="glow" cx="85%" cy="20%" r="60%">
      <stop offset="0%" stop-color="#10b981" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#0f172a" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="avatarClip">
      <circle cx="80" cy="76" r="44"/>
    </clipPath>
  </defs>

  <rect x="1" y="1" width="858" height="154" rx="18" fill="url(#cardBg)" stroke="#1e293b" stroke-width="1.5"/>
  <rect x="1" y="1" width="858" height="154" rx="18" fill="url(#glow)"/>

  <circle cx="80" cy="76" r="46" stroke="#38bdf8" stroke-opacity="0.45" stroke-width="1.5"/>
  {avatar_el}

  <text x="148" y="42" fill="#64748b" font-family="ui-monospace, SFMono-Regular, monospace" font-size="12">@{esc(USERNAME.lower())}</text>
  <text x="148" y="74" fill="#f8fafc" font-family="system-ui, -apple-system, sans-serif" font-size="30" font-weight="800" letter-spacing="-0.5">{esc(DISPLAY_NAME)}</text>
  <text x="148" y="92" fill="#94a3b8" font-family="system-ui, -apple-system, sans-serif" font-size="12" font-weight="500">{esc(ROLE_TITLE)}</text>

  {pills_svg}

  <text x="745" y="72" fill="#38bdf8" font-family="system-ui, -apple-system, sans-serif" font-size="28" font-weight="800" text-anchor="middle">{total_stars}</text>
  <text x="745" y="90" fill="#64748b" font-family="ui-monospace, SFMono-Regular, monospace" font-size="10" letter-spacing="1.5" text-anchor="middle">TOTAL STARS</text>
</svg>"""


def build_space_shooter_svg(weeks: list[dict]) -> str:
    weeks = weeks[-52:]
    cell_size = 11
    gap = 4
    step = cell_size + gap
    grid_x = 40
    grid_y = 26

    all_counts = [
        d["contributionCount"]
        for w in weeks
        for d in w["contributionDays"]
        if d["contributionCount"] > 0
    ]
    max_c = max(all_counts) if all_counts else 1

    # Identify top 10 highest-commit cells as targets for the spaceship
    scored_cells = []
    for wi, w in enumerate(weeks):
        for day in w["contributionDays"]:
            di = day["weekday"]
            c = day["contributionCount"]
            if c > 0:
                scored_cells.append((c, wi, di))
    scored_cells.sort(reverse=True)
    targets = scored_cells[:10]
    # Sort targets left-to-right so the ship patrols smoothly across the grid
    targets.sort(key=lambda t: t[1])
    if not targets:
        targets = [(1, 10, 3), (1, 25, 2), (1, 40, 4)]

    target_set = {(wi, di) for _, wi, di in targets}

    cells_svg = []
    for wi, w in enumerate(weeks):
        for day in w["contributionDays"]:
            di = day["weekday"]
            c = day["contributionCount"]
            cx = grid_x + wi * step
            cy = grid_y + di * step

            if c == 0:
                fill = "#131c2e"
                opacity = "0.85"
            else:
                ratio = c / max_c
                if ratio < 0.25:
                    fill = "#065f46"
                elif ratio < 0.5:
                    fill = "#059669"
                elif ratio < 0.75:
                    fill = "#10b981"
                else:
                    fill = "#34d399"
                opacity = "1"

            cells_svg.append(
                f'<rect x="{cx}" y="{cy}" width="{cell_size}" height="{cell_size}" rx="2.5" fill="{fill}" fill-opacity="{opacity}"/>'
            )

            if (wi, di) in target_set:
                center_x = cx + cell_size / 2
                center_y = cy + cell_size / 2
                cells_svg.append(
                    f'<circle cx="{center_x}" cy="{center_y}" r="8.5" stroke="#34d399" stroke-opacity="0.55" stroke-width="1.2" fill="none"/>'
                )

    # Build keyframe animation values for ship patrol + laser firing + hit bursts
    dur = len(targets) * 1.4
    ship_x_vals = []
    key_times = []
    laser_anims = []
    burst_anims = []

    for idx, (_, wi, di) in enumerate(targets):
        tx = grid_x + wi * step + cell_size / 2
        ty = grid_y + di * step + cell_size / 2
        t_start = idx / len(targets)
        t_arrive = (idx + 0.45) / len(targets)
        t_fire_end = (idx + 0.85) / len(targets)

        ship_x_vals.extend([f"{tx:.1f}", f"{tx:.1f}"])
        key_times.extend([f"{t_start:.3f}", f"{t_arrive:.3f}"])

        # Laser shot traveling from ship (y=156) up to target cell (ty)
        laser_anims.append(
            f"""
            <rect x="{tx - 1.5:.1f}" y="156" width="3" height="12" rx="1.5" fill="#38bdf8" opacity="0">
              <animate attributeName="y" from="156" to="{ty:.1f}" dur="{dur}s"
                keyTimes="0;{t_arrive:.3f};{t_fire_end:.3f};1"
                values="156;156;{ty:.1f};{ty:.1f}" repeatCount="indefinite"/>
              <animate attributeName="opacity" dur="{dur}s"
                keyTimes="0;{max(0, t_arrive - 0.01):.3f};{t_arrive:.3f};{t_fire_end:.3f};{min(1, t_fire_end + 0.01):.3f};1"
                values="0;0;1;1;0;0" repeatCount="indefinite"/>
            </rect>
            """
        )

        # Target impact flash when laser hits
        burst_anims.append(
            f"""
            <circle cx="{tx:.1f}" cy="{ty:.1f}" r="3" stroke="#38bdf8" stroke-width="2" fill="#e0f2fe" opacity="0">
              <animate attributeName="r" dur="{dur}s"
                keyTimes="0;{t_fire_end:.3f};{min(1, t_fire_end + 0.08):.3f};1"
                values="3;3;14;14" repeatCount="indefinite"/>
              <animate attributeName="opacity" dur="{dur}s"
                keyTimes="0;{max(0, t_fire_end - 0.01):.3f};{t_fire_end:.3f};{min(1, t_fire_end + 0.08):.3f};1"
                values="0;0;0.95;0;0" repeatCount="indefinite"/>
            </circle>
            """
        )

    ship_x_vals.append(ship_x_vals[0])
    key_times.append("1")

    return f"""<svg width="860" height="205" viewBox="0 0 860 205" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="860" y2="205" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0b111e"/>
      <stop offset="100%" stop-color="#09151e"/>
    </linearGradient>
    <linearGradient id="shipGrad" x1="0" y1="-12" x2="0" y2="12" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#7dd3fc"/>
      <stop offset="100%" stop-color="#2563eb"/>
    </linearGradient>
  </defs>

  <rect x="1" y="1" width="858" height="203" rx="18" fill="url(#bg)" stroke="#1e293b" stroke-width="1.5"/>

  {"".join(cells_svg)}
  {"".join(laser_anims)}
  {"".join(burst_anims)}

  <!-- Animated Spaceship -->
  <g transform="translate({ship_x_vals[0]}, 170)">
    <animateTransform attributeName="transform" type="translate" additive="replace"
      dur="{dur}s"
      keyTimes="{';'.join(key_times)}"
      values="{';'.join(f'{x} 170' for x in ship_x_vals)}"
      repeatCount="indefinite"/>
    <!-- Thruster glow -->
    <polygon points="-4,10 4,10 0,18" fill="#38bdf8" opacity="0.85">
      <animate attributeName="opacity" values="0.5;1;0.5" dur="0.35s" repeatCount="indefinite"/>
    </polygon>
    <!-- Ship hull -->
    <polygon points="0,-13 11,10 4,7 0,10 -4,7 -11,10" fill="url(#shipGrad)" stroke="#bae6fd" stroke-width="1"/>
    <circle cx="0" cy="-1" r="2.2" fill="#e0f2fe"/>
  </g>

  <!-- Lives / status dots bottom-right -->
  <g transform="translate(765, 174)">
    <circle cx="0" cy="0" r="2.5" fill="#34d399"/>
    <circle cx="10" cy="0" r="2.5" fill="#34d399"/>
    <circle cx="20" cy="0" r="2.5" fill="#34d399"/>
    <circle cx="30" cy="0" r="2.5" fill="#34d399"/>
    <circle cx="40" cy="0" r="2.5" fill="#1e293b"/>
  </g>
</svg>"""


def build_projects_svg(repos: list[dict]) -> str:
    cards_svg = []
    card_w = 392
    card_h = 132

    for idx, repo in enumerate(repos[:4]):
        col = idx % 2
        row = idx // 2
        x = 28 + col * (card_w + 20)
        y = 54 + row * (card_h + 16)

        name = repo["name"]
        if len(name) > 26:
            name = name[:25] + "..."
        desc = repo.get("description") or "Built and maintained on GitHub."
        if len(desc) > 84:
            desc = desc[:81] + "..."

        # Primary language share percentage for radial ring
        lang_edges = repo.get("languages", {}).get("edges", [])
        total_bytes = sum(e["size"] for e in lang_edges) or 1
        top_lang = repo.get("primaryLanguage") or {"name": "Code", "color": "#38bdf8"}
        top_bytes = lang_edges[0]["size"] if lang_edges else total_bytes
        pct = min(100, max(12, round((top_bytes / total_bytes) * 100)))
        ring_color = top_lang.get("color") or "#38bdf8"

        radius = 18
        circumference = 2 * math.pi * radius
        dash_offset = circumference * (1 - pct / 100)

        topics = [t["topic"]["name"] for t in repo.get("repositoryTopics", {}).get("nodes", [])]
        if not topics:
            topics = [top_lang["name"].lower()]

        topic_pills = ""
        tx = x + 18
        for t in topics[:2]:
            tw = max(48, len(t) * 6.5 + 16)
            topic_pills += f"""
            <rect x="{tx}" y="{y + 78}" width="{tw:.0f}" height="18" rx="9" fill="#0f2942" stroke="#1d4ed8" stroke-opacity="0.5" stroke-width="1"/>
            <text x="{tx + tw / 2:.1f}" y="{y + 90}" fill="#60a5fa" font-family="ui-monospace, SFMono-Regular, monospace" font-size="9.5" text-anchor="middle">{esc(t)}</text>
            """
            tx += tw + 6

        stars = repo.get("stargazerCount", 0)
        sub_name = esc(repo["name"][:28])
        lang_name = esc(top_lang["name"])

        cards_svg.append(f"""
        <g>
          <rect x="{x}" y="{y}" width="{card_w}" height="{card_h}" rx="14" fill="#0d1525" stroke="#1e293b" stroke-width="1.2"/>
          <text x="{x + 18}" y="{y + 22}" fill="#64748b" font-family="ui-monospace, SFMono-Regular, monospace" font-size="9.5">• {sub_name}</text>
          <text x="{x + 18}" y="{y + 44}" fill="#f1f5f9" font-family="system-ui, -apple-system, sans-serif" font-size="14" font-weight="700">{esc(name)}</text>
          <text x="{x + 18}" y="{y + 63}" fill="#94a3b8" font-family="system-ui, -apple-system, sans-serif" font-size="11">{esc(desc[:46])}</text>
          <text x="{x + 18}" y="{y + 74}" fill="#94a3b8" font-family="system-ui, -apple-system, sans-serif" font-size="11">{esc(desc[46:])}</text>
          {topic_pills}
          <text x="{x + 18}" y="{y + 116}" fill="#64748b" font-family="ui-monospace, SFMono-Regular, monospace" font-size="9.5">★ {stars} • {lang_name}</text>

          <!-- Radial percentage ring -->
          <circle cx="{x + card_w - 38}" cy="{y + 66}" r="{radius}" stroke="#1e293b" stroke-width="4" fill="none"/>
          <circle cx="{x + card_w - 38}" cy="{y + 66}" r="{radius}" stroke="{ring_color}" stroke-width="4" fill="none"
            stroke-dasharray="{circumference:.1f}" stroke-dashoffset="{dash_offset:.1f}"
            stroke-linecap="round" transform="rotate(-90 {x + card_w - 38} {y + 66})"/>
          <text x="{x + card_w - 38}" y="{y + 70}" fill="#e2e8f0" font-family="ui-monospace, SFMono-Regular, monospace" font-size="9.5" font-weight="700" text-anchor="middle">{pct}%</text>
        </g>
        """)

    return f"""<svg width="860" height="360" viewBox="0 0 860 360" fill="none" xmlns="http://www.w3.org/2000/svg">
  <rect x="1" y="1" width="858" height="358" rx="18" fill="#0b111e" stroke="#1e293b" stroke-width="1.5"/>
  <text x="30" y="32" fill="#94a3b8" font-family="ui-monospace, SFMono-Regular, monospace" font-size="11" letter-spacing="1.5">PROJECTS LIST</text>
  <text x="830" y="32" fill="#64748b" font-family="ui-monospace, SFMono-Regular, monospace" font-size="11" text-anchor="end">{min(4, len(repos))} projects</text>
  {"".join(cards_svg)}
</svg>"""


def main():
    os.makedirs("assets", exist_ok=True)
    user = get_github_data()

    avatar_b64 = fetch_avatar_base64(user["avatarUrl"])
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    all_repos = user["repositories"]["nodes"]

    total_stars = sum(r["stargazerCount"] for r in all_repos)

    lang_totals: dict[str, int] = {}
    for r in all_repos:
        for edge in r.get("languages", {}).get("edges", []):
            lname = edge["node"]["name"]
            lang_totals[lname] = lang_totals.get(lname, 0) + edge["size"]
    top_langs = [k for k, _ in sorted(lang_totals.items(), key=lambda item: item[1], reverse=True)]

    repo_map = {r["name"].lower(): r for r in all_repos}
    selected_repos = []
    for fname in FEATURED_REPOS:
        if fname.lower() in repo_map:
            selected_repos.append(repo_map[fname.lower()])
    for r in all_repos:
        if len(selected_repos) >= 4:
            break
        if r not in selected_repos:
            selected_repos.append(r)

    with open("assets/header.svg", "w", encoding="utf-8") as f:
        f.write(build_header_svg(avatar_b64, total_stars, top_langs))

    with open("assets/space-shooter.svg", "w", encoding="utf-8") as f:
        f.write(build_space_shooter_svg(weeks))

    with open("assets/projects.svg", "w", encoding="utf-8") as f:
        f.write(build_projects_svg(selected_repos))

    print(f"Generated SVGs at {datetime.now(timezone.utc).isoformat()}")


if __name__ == "__main__":
    main()
