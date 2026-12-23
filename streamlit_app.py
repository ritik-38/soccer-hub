import json
from urllib.parse import quote_plus
import streamlit as st
import streamlit.components.v1 as components
import requests
from datetime import datetime
from zoneinfo import ZoneInfo

st.set_page_config(page_title="World Soccer Hub", page_icon="⚽", layout="wide")

# --- CUSTOM STYLING ---
st.markdown("""<style>
.stApp { background: linear-gradient(180deg, #0b132b 0%, #111d3a 100%); color: #f0f4f8; }
.hero-banner { background: linear-gradient(90deg, #00b09b 0%, #0f3443 100%); padding: 18px 24px; border-radius: 14px; margin-bottom: 18px; border: 1px solid rgba(255,255,255,0.15); display: flex; align-items: center; gap: 18px; }
.hero-logo { width: 64px; height: 64px; object-fit: contain; background: rgba(255,255,255,0.92); border-radius: 12px; padding: 6px; }
.hero-banner h1 { margin: 0; color: #ffffff; font-size: 2rem; }
.hero-banner p { margin: 4px 0 0 0; color: #d9f9f4; font-size: 0.95rem; }
.standings-wrap { background: #1a1d24; border: 1px solid rgba(255,255,255,0.10); border-radius: 12px; overflow-x: auto; margin-bottom: 16px; }
.standings-table { width: 100%; border-collapse: collapse; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; color: #e8eaed; font-size: 0.92rem; }
.standings-table th { text-align: center; color: #9aa0a6; font-weight: 600; padding: 12px 10px; border-bottom: 1px solid rgba(255,255,255,0.12); font-size: 0.82rem; }
.standings-table th.col-club, .standings-table td.col-club { text-align: left; min-width: 220px; }
.standings-table td { text-align: center; padding: 10px 10px; border-bottom: 1px solid rgba(255,255,255,0.06); vertical-align: middle; }
.standings-table tr:hover td { background: rgba(255,255,255,0.05); }
.club-cell { display: flex; align-items: center; gap: 12px; }
.pos-num { width: 22px; text-align: center; color: #bdc1c6; font-weight: 600; }
.team-crest { width: 24px; height: 24px; object-fit: contain; }
.pts-cell { font-weight: 800; color: #ffffff; }
.form-wrap { display: inline-flex; align-items: center; gap: 5px; }
.form-dot { width: 20px; height: 20px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 800; color: #ffffff; }
.form-w { background: #1e8e3e; }
.form-d { background: #5f6368; }
.form-l { background: #d93025; }
.match-card { background: rgba(255, 255, 255, 0.06); border: 1px solid rgba(255, 255, 255, 0.12); border-radius: 12px; padding: 14px 18px; margin-bottom: 10px; }
.score-pill { background: #1c2541; border: 1px solid #00d2ff; color: #ffffff; padding: 6px 14px; border-radius: 10px; font-size: 1.5rem; font-weight: 800; text-align: center; }
.status-badge { display: inline-block; background: #00b09b; color: #0b132b; font-weight: 700; padding: 2px 10px; border-radius: 999px; font-size: 0.78rem; margin-top: 6px; }
.datetime-line { text-align: center; color: #a5f3fc; font-size: 0.85rem; margin-bottom: 8px; font-weight: 600; }
.stat-box { background: rgba(0, 176, 155, 0.12); border-left: 3px solid #00d2ff; padding: 8px 12px; border-radius: 6px; margin: 4px 0; }
.rating-high { background: #00b09b; color: #0b132b; font-weight: 800; padding: 2px 8px; border-radius: 6px; font-size: 0.85rem; }
.rating-mid { background: #f59e0b; color: #0b132b; font-weight: 800; padding: 2px 8px; border-radius: 6px; font-size: 0.85rem; }
.rating-low { background: #ef4444; color: #ffffff; font-weight: 800; padding: 2px 8px; border-radius: 6px; font-size: 0.85rem; }
</style>""", unsafe_allow_html=True)

# --- LEAGUES GROUPED BY COUNTRY / REGION ---
LEAGUES_BY_COUNTRY = {
    "England": {
        "Premier League": "eng.1",
        "EFL Championship": "eng.2",
        "EFL League One": "eng.3",
        "EFL League Two": "eng.4",
        "FA Cup": "eng.fa",
        "EFL Cup / Carabao Cup": "eng.league_cup",
        "FA Community Shield": "eng.charity",
    },
    "Spain": {
        "LaLiga": "esp.1",
        "LaLiga 2": "esp.2",
        "Copa del Rey": "esp.copa_del_rey",
        "Supercopa de España": "esp.super_cup",
    },
    "Italy": {
        "Serie A": "ita.1",
        "Serie B": "ita.2",
        "Coppa Italia": "ita.coppa_italia",
        "Supercoppa Italiana": "ita.super_cup",
    },
    "Germany": {
        "Bundesliga": "ger.1",
        "2. Bundesliga": "ger.2",
        "DFB-Pokal": "ger.dfb_pokal",
        "DFL-Supercup": "ger.super_cup",
    },
    "France": {
        "Ligue 1": "fra.1",
        "Ligue 2": "fra.2",
        "Coupe de France": "fra.coupe_de_france",
        "Trophée des Champions": "fra.super_cup",
    },
    "Europe (UEFA)": {
        "UEFA Champions League": "uefa.champions",
        "UEFA Europa League": "uefa.europa",
        "UEFA Conference League": "uefa.europa.conf",
        "UEFA Super Cup": "uefa.super_cup",
        "UEFA Nations League": "uefa.nations",
    },
    "Other Europe": {
        "Eredivisie (NED)": "ned.1",
        "Primeira Liga (POR)": "por.1",
        "Scottish Premiership (SCO)": "sco.1",
        "Belgian Pro League (BEL)": "bel.1",
        "Süper Lig (TUR)": "tur.1",
    },
    "India": {
        "Indian Super League (ISL)": "ind.1",
    },
    "USA": {
        "MLS": "usa.1",
        "U.S. Open Cup": "usa.open",
    },
    "South America & Mexico": {
        "Liga MX (MEX)": "mex.1",
        "Brasileirão Série A (BRA)": "bra.1",
        "Argentine Primera División (ARG)": "arg.1",
        "Copa Libertadores": "conmebol.libertadores",
        "Copa Sudamericana": "conmebol.sudamericana",
    },
    "Asia & Oceania": {
        "Saudi Pro League (KSA)": "ksa.1",
        "J1 League (JPN)": "jpn.1",
        "A-League Men (AUS)": "aus.1",
    },
    "International (FIFA)": {
        "FIFA World Cup": "fifa.world",
        "FIFA Club World Cup": "fifa.cwc",
        "International Friendlies": "fifa.friendly",
    },
}

# Flat lookup for the Competition selector in Match Center
ALL_LEAGUES = {}
for country, comps in LEAGUES_BY_COUNTRY.items():
    for name, code in comps.items():
        ALL_LEAGUES[f"{name} ({country})"] = code

TIMEZONES = {
    "Eastern Time (EST/EDT)": "America/New_York",
    "Central Time (CST/CDT)": "America/Chicago",
    "Pacific Time (PST/PDT)": "America/Los_Angeles",
    "UK Time (GMT/BST)": "Europe/London",
    "Central Europe (CET/CEST)": "Europe/Madrid",
    "India Time (IST)": "Asia/Kolkata",
    "UTC": "UTC",
}

# --- CACHED API HELPERS ---
@st.cache_data(ttl=120)
def fetch_json(url):
    res = requests.get(url, timeout=10)
    res.raise_for_status()
    return res.json()

@st.cache_data(ttl=3600)
def get_league_logo(league_code):
    try:
        data = fetch_json(f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/scoreboard")
        leagues = data.get("leagues", [])
        if leagues:
            logos = leagues[0].get("logos", [])
            if logos:
                return logos[0].get("href", "")
    except Exception:
        pass
    return ""

def format_match_datetime(iso_date_str, tz_name):
    if not iso_date_str:
        return "Date/Time TBD"
    try:
        dt_utc = datetime.fromisoformat(iso_date_str.replace("Z", "+00:00"))
        dt_local = dt_utc.astimezone(ZoneInfo(tz_name))
        return dt_local.strftime("%a, %b %d, %Y • %I:%M %p %Z")
    except Exception:
        return iso_date_str[:10]

def get_event_status(ev):
    comp = (ev.get("competitions") or [{}])[0]
    status_obj = ev.get("status") or comp.get("status") or {}
    type_obj = status_obj.get("type") or {}
    short_detail = type_obj.get("shortDetail") or type_obj.get("description") or "Scheduled"
    state = type_obj.get("state") or ""
    return short_detail, state

def render_form_badges(form_str):
    if not form_str:
        return "<span style='color:#9aa0a6;'>-</span>"
    icons = []
    for ch in form_str[-5:]:
        c = ch.upper()
        if c == "W":
            icons.append('<span class="form-dot form-w" title="Win">✓</span>')
        elif c == "D":
            icons.append('<span class="form-dot form-d" title="Draw">−</span>')
        elif c == "L":
            icons.append('<span class="form-dot form-l" title="Loss">✕</span>')
    return f'<div class="form-wrap">{"".join(icons)}</div>'

def get_team_season_events(league_code, team_id):
    current_year = datetime.now().year
    urls_to_try = [
        f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/teams/{team_id}/schedule",
        f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/teams/{team_id}/schedule?season={current_year}",
        f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/teams/{team_id}/schedule?season={current_year - 1}",
    ]
    seen_ids = set()
    all_events = []
    for url in urls_to_try:
        try:
            data = fetch_json(url)
            for ev in data.get("events", []):
                ev_id = ev.get("id")
                if ev_id and ev_id not in seen_ids:
                    seen_ids.add(ev_id)
                    all_events.append(ev)
        except Exception:
            continue
    return all_events

def get_knockout_events(league_code):
    """Fetches matches for knockout cups across the current and previous year."""
    current_year = datetime.now().year
    urls = [
        f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/scoreboard",
        f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/scoreboard?dates={current_year}0101-{current_year}1231",
        f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/scoreboard?dates={current_year - 1}0101-{current_year - 1}1231",
    ]
    seen_ids = set()
    events = []
    for url in urls:
        try:
            data = fetch_json(url)
            for ev in data.get("events", []):
                ev_id = ev.get("id")
                if ev_id and ev_id not in seen_ids:
                    seen_ids.add(ev_id)
                    events.append(ev)
        except Exception:
            continue
    return events

def _round_sort_key(round_name):
    n = round_name.lower()
    if "round of 32" in n or "first" in n or "1st" in n:
        return 1
    if "round of 16" in n or "second" in n or "2nd" in n:
        return 2
    if "quarter" in n:
        return 3
    if "semi" in n:
        return 4
    if "third" in n or "3rd" in n:
        return 5
    if "final" in n:
        return 6
    return 0

def render_knockout_bracket(league_code, league_name, tz_name, team_map):
    """Renders a real tournament bracket with SVG connector lines between rounds."""
    st.caption(f"Tournament Bracket — **{league_name}**")
    events = get_knockout_events(league_code)
    if not events:
        st.info(f"No bracket matches found for **{league_name}** right now.")
        return

    events.sort(key=lambda e: e.get("date", ""))
    rounds = {}
    for ev in events:
        comp = (ev.get("competitions") or [{}])[0]
        for c in comp.get("competitors", []):
            t_obj = c.get("team", {})
            if t_obj.get("displayName") and t_obj.get("id"):
                team_map[t_obj["displayName"]] = t_obj["id"]

        round_name = ""
        notes = comp.get("notes") or ev.get("notes") or []
        if notes:
            round_name = notes[0].get("headline", "")
        if not round_name:
            round_name = (ev.get("season") or {}).get("slug", "").replace("-", " ").title()
        if not round_name:
            round_name = "Matches"

        rounds.setdefault(round_name, []).append(ev)

    sorted_round_names = sorted(rounds.keys(), key=_round_sort_key)

    bracket_data = []
    max_matches_in_round = 1
    for r_name in sorted_round_names:
        r_matches = []
        for ev in rounds[r_name]:
            comp = (ev.get("competitions") or [{}])[0]
            comps = comp.get("competitors", [])
            if len(comps) < 2:
                continue
            h = next((c for c in comps if c.get("homeAway") == "home"), comps[0])
            a = next((c for c in comps if c.get("homeAway") == "away"), comps[1])
            status_txt, _ = get_event_status(ev)
            ko_short = format_match_datetime(ev.get("date", ""), tz_name).split("•")[0].strip()

            r_matches.append({
                "meta_left": ko_short,
                "meta_right": status_txt,
                "h_name": h.get("team", {}).get("shortDisplayName") or h.get("team", {}).get("displayName", "TBD"),
                "h_logo": h.get("team", {}).get("logo", ""),
                "h_score": str(h.get("score", "-")),
                "h_win": bool(h.get("winner", False)),
                "a_name": a.get("team", {}).get("shortDisplayName") or a.get("team", {}).get("displayName", "TBD"),
                "a_logo": a.get("team", {}).get("logo", ""),
                "a_score": str(a.get("score", "-")),
                "a_win": bool(a.get("winner", False)),
            })
        if r_matches:
            max_matches_in_round = max(max_matches_in_round, len(r_matches))
            bracket_data.append({"name": r_name, "matches": r_matches})

    if not bracket_data:
        st.info(f"No bracket matches found for **{league_name}** right now.")
        return

    frame_height = max(320, min(900, max_matches_in_round * 118 + 90))
    data_json = json.dumps(bracket_data)

    bracket_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
      body {{
        margin: 0;
        padding: 12px;
        background: #0f172a;
        color: #f0f4f8;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        overflow-x: auto;
      }}
      #bracket-stage {{
        position: relative;
        display: flex;
        align-items: stretch;
        gap: 48px;
        min-height: 240px;
        padding: 8px 12px;
      }}
      #connector-svg {{
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        pointer-events: none;
        z-index: 0;
      }}
      .round-col {{
        position: relative;
        z-index: 1;
        min-width: 225px;
        display: flex;
        flex-direction: column;
      }}
      .round-title {{
        text-align: center;
        color: #38bdf8;
        font-weight: 800;
        font-size: 12px;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        padding-bottom: 8px;
        margin-bottom: 12px;
        border-bottom: 2px solid rgba(56, 189, 248, 0.35);
      }}
      .round-matches {{
        flex: 1;
        display: flex;
        flex-direction: column;
        justify-content: space-around;
        gap: 18px;
      }}
      .match-box {{
        background: #1e293b;
        border: 1px solid rgba(255, 255, 255, 0.16);
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 4px 12px rgba(0,0,0,0.35);
      }}
      .match-meta {{
        background: rgba(255,255,255,0.06);
        color: #94a3b8;
        font-size: 11px;
        padding: 4px 10px;
        display: flex;
        justify-content: space-between;
      }}
      .team-row {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 7px 10px;
        border-top: 1px solid rgba(255,255,255,0.07);
        font-size: 13px;
      }}
      .team-left {{
        display: flex;
        align-items: center;
        gap: 8px;
      }}
      .crest {{
        width: 20px;
        height: 20px;
        object-fit: contain;
      }}
      .winner {{
        color: #4ade80;
        font-weight: 800;
      }}
      .score {{
        font-weight: 800;
        min-width: 18px;
        text-align: right;
      }}
    </style>
    </head>
    <body>
      <div id="bracket-stage">
        <svg id="connector-svg"></svg>
      </div>
      <script>
        const rounds = {data_json};
        const stage = document.getElementById('bracket-stage');
        const svg = document.getElementById('connector-svg');
        const colNodes = [];

        rounds.forEach((round) => {{
          const col = document.createElement('div');
          col.className = 'round-col';

          const title = document.createElement('div');
          title.className = 'round-title';
          title.textContent = round.name;
          col.appendChild(title);

          const list = document.createElement('div');
          list.className = 'round-matches';
          const matchEls = [];

          round.matches.forEach(m => {{
            const box = document.createElement('div');
            box.className = 'match-box';
            const hImg = m.h_logo ? `<img class="crest" src="${{m.h_logo}}" />` : '';
            const aImg = m.a_logo ? `<img class="crest" src="${{m.a_logo}}" />` : '';
            box.innerHTML = `
              <div class="match-meta"><span>${{m.meta_left}}</span><span>${{m.meta_right}}</span></div>
              <div class="team-row ${{m.h_win ? 'winner' : ''}}">
                <div class="team-left">${{hImg}}<span>${{m.h_name}}</span></div>
                <span class="score">${{m.h_score}}</span>
              </div>
              <div class="team-row ${{m.a_win ? 'winner' : ''}}">
                <div class="team-left">${{aImg}}<span>${{m.a_name}}</span></div>
                <span class="score">${{m.a_score}}</span>
              </div>
            `;
            list.appendChild(box);
            matchEls.push(box);
          }});

          col.appendChild(list);
          stage.appendChild(col);
          colNodes.push(matchEls);
        }});

        function drawLines() {{
          const stageRect = stage.getBoundingClientRect();
          svg.setAttribute('width', stage.scrollWidth);
          svg.setAttribute('height', stage.scrollHeight);
          svg.innerHTML = '';

          for (let r = 0; r < colNodes.length - 1; r++) {{
            const curr = colNodes[r];
            const next = colNodes[r + 1];

            curr.forEach((box, idx) => {{
              const targetIdx = Math.min(Math.floor(idx / 2), next.length - 1);
              const target = next[targetIdx];
              if (!target) return;

              const a = box.getBoundingClientRect();
              const b = target.getBoundingClientRect();

              const x1 = a.right - stageRect.left;
              const y1 = a.top + a.height / 2 - stageRect.top;
              const x2 = b.left - stageRect.left;
              const y2 = b.top + b.height / 2 - stageRect.top;
              const midX = x1 + (x2 - x1) / 2;

              const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
              path.setAttribute('d', `M ${{x1}} ${{y1}} H ${{midX}} V ${{y2}} H ${{x2}}`);
              path.setAttribute('fill', 'none');
              path.setAttribute('stroke', '#38bdf8');
              path.setAttribute('stroke-width', '2');
              path.setAttribute('stroke-opacity', '0.65');
              svg.appendChild(path);
            }});
          }}
        }}

        setTimeout(drawLines, 80);
        window.addEventListener('resize', drawLines);
      </script>
    </body>
    </html>
    """
    components.html(bracket_html, height=frame_height, scrolling=True)

def get_match_summary(league_code, event_id):
    url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/summary?event={event_id}"
    try:
        return fetch_json(url)
    except Exception:
        return None

def parse_player_rating(player, did_win=False, did_draw=False):
    rating = 6.5
    if did_win:
        rating += 0.3
    elif not did_draw:
        rating -= 0.2

    stats_list = player.get("stats", [])
    stats_map = {}
    for s in stats_list:
        name = s.get("name", "")
        val = s.get("value", 0)
        try:
            stats_map[name] = float(val)
        except Exception:
            stats_map[name] = 0.0

    goals = stats_map.get("totalGoals", stats_map.get("goals", 0))
    assists = stats_map.get("goalAssists", stats_map.get("assists", 0))
    shots_on = stats_map.get("shotsOnTarget", 0)
    yellows = stats_map.get("yellowCards", 0)
    reds = stats_map.get("redCards", 0)
    saves = stats_map.get("saves", 0)
    fouls = stats_map.get("foulsCommitted", 0)

    rating += goals * 1.1 + assists * 0.7 + shots_on * 0.2 + saves * 0.25
    rating -= yellows * 0.4 + reds * 1.5 + fouls * 0.08
    rating = max(3.0, min(10.0, rating))
    return round(rating, 1), stats_map

def rating_badge_html(val):
    cls = "rating-high" if val >= 7.5 else ("rating-mid" if val >= 6.3 else "rating-low")
    return f"<span class='{cls}'>{val:.1f}</span>"

def render_match_center(league_code, event_id, home_name, away_name, home_score, away_score, status_text, kickoff_str="", venue=""):
    st.markdown('<div class="match-card">', unsafe_allow_html=True)
    if kickoff_str:
        st.markdown(f"<div class='datetime-line'>📅 {kickoff_str}</div>", unsafe_allow_html=True)

    c1, c2, c3 = st.columns([3, 2, 3])
    with c1:
        st.markdown(f"### {home_name}")
    with c2:
        st.markdown(
            f"<div class='score-pill'>{home_score} - {away_score}</div>"
            f"<div style='text-align:center;'><span class='status-badge'>{status_text}</span></div>",
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(f"<h3 style='text-align:right;'>{away_name}</h3>", unsafe_allow_html=True)
    if venue:
        st.caption(f"📍 {venue}")
    st.markdown('</div>', unsafe_allow_html=True)

    summary = get_match_summary(league_code, event_id)
    if not summary:
        st.warning("Detailed match report isn't available yet from ESPN for this match.")
        return

    # 0. Match Highlights (ESPN Video Clips + YouTube Fallback)
    videos = summary.get("videos", [])
    with st.expander("🎬 Match Highlights", expanded=True):
        if videos:
            vid_cols = st.columns(min(len(videos), 3))
            for idx, v in enumerate(videos[:6]):
                col = vid_cols[idx % len(vid_cols)]
                with col:
                    title = v.get("headline") or v.get("title") or "Match Highlight"
                    thumb = v.get("thumbnail", "")
                    duration = v.get("duration", 0)
                    links = v.get("links", {})
                    web_url = (links.get("web") or {}).get("href", "")
                    mp4_url = (
                        (links.get("source") or {}).get("HD", {}).get("href")
                        or (links.get("source") or {}).get("href")
                        or ""
                    )

                    if mp4_url and mp4_url.endswith(".mp4"):
                        st.video(mp4_url)
                    elif thumb:
                        st.image(thumb, use_container_width=True)

                    dur_str = f" ({int(duration)//60}:{int(duration)%60:02d})" if duration else ""
                    st.caption(f"**{title}**{dur_str}")
                    if web_url:
                        st.link_button("▶️ Watch on ESPN", web_url, use_container_width=True)
        else:
            st.caption("No direct ESPN video clip is available for this match yet.")

        search_date = kickoff_str.split("•")[0].strip() if kickoff_str else ""
        yt_query = quote_plus(f"{home_name} vs {away_name} {search_date} highlights")
        yt_url = f"https://www.youtube.com/results?search_query={yt_query}"
        st.link_button(
            f"🔎 Search Highlights on YouTube: {home_name} vs {away_name}",
            yt_url,
            use_container_width=True,
        )

    # 1. Team Boxscore Stats
    box_teams = summary.get("boxscore", {}).get("teams", [])
    if len(box_teams) == 2:
        st.markdown("#### 📈 Team Match Stats")
        t1_stats = {s["label"]: s["displayValue"] for s in box_teams[0].get("statistics", [])}
        t2_stats = {s["label"]: s["displayValue"] for s in box_teams[1].get("statistics", [])}
        t1_name = box_teams[0]["team"]["displayName"]
        t2_name = box_teams[1]["team"]["displayName"]
        all_labels = list(dict.fromkeys(list(t1_stats.keys()) + list(t2_stats.keys())))
        rows = [{t1_name: t1_stats.get(lbl, "-"), "Stat": lbl, t2_name: t2_stats.get(lbl, "-")} for lbl in all_labels]
        if rows:
            st.dataframe(rows, use_container_width=True, hide_index=True)

    # 2. Key Events Timeline
    key_events = summary.get("keyEvents", [])
    if key_events:
        with st.expander("⏱️ Match Timeline (Goals, Cards & Subs)", expanded=True):
            for ev in key_events:
                clock = ev.get("clock", {}).get("displayValue", "")
                text = ev.get("text", "")
                if text:
                    st.markdown(f"<div class='stat-box'><strong>{clock}</strong> — {text}</div>", unsafe_allow_html=True)

    # 3. Starting XI, Substitutes & Player Ratings
    rosters = summary.get("rosters", [])
    if rosters:
        st.markdown("#### 👥 Starting XI, Substitutes & Player Ratings")
        st.caption("ℹ️ Ratings are estimated from ESPN's match stats (goals, assists, shots, saves, cards, fouls & result).")
        try:
            hs_int, as_int = int(home_score), int(away_score)
        except Exception:
            hs_int, as_int = 0, 0

        rc1, rc2 = st.columns(2)
        for idx, r in enumerate(rosters[:2]):
            target_col = rc1 if idx == 0 else rc2
            team_name = r.get("team", {}).get("displayName", "Team")
            is_home = (r.get("homeAway") == "home") or (idx == 0)
            did_win = (hs_int > as_int) if is_home else (as_int > hs_int)
            did_draw = (hs_int == as_int)
            players = r.get("roster", [])
            starters = [p for p in players if p.get("starter", False)]
            subs = [p for p in players if not p.get("starter", False)]

            with target_col:
                st.markdown(f"##### {team_name}")
                st.markdown("**Starting XI**")
                for p in starters:
                    athlete = p.get("athlete", {}).get("displayName", "Unknown")
                    jersey = p.get("jersey", "")
                    pos = p.get("position", {}).get("abbreviation", "")
                    subbed_out = " 🔻" if p.get("subbedOut", False) else ""
                    rating, sm = parse_player_rating(p, did_win, did_draw)
                    extras = []
                    if sm.get("totalGoals", sm.get("goals", 0)) > 0:
                        extras.append(f"⚽ {int(sm.get('totalGoals', sm.get('goals', 0)))}")
                    if sm.get("goalAssists", sm.get("assists", 0)) > 0:
                        extras.append(f"🅰️ {int(sm.get('goalAssists', sm.get('assists', 0)))}")
                    if sm.get("yellowCards", 0) > 0:
                        extras.append("🟨")
                    if sm.get("redCards", 0) > 0:
                        extras.append("🟥")
                    st.markdown(f"{rating_badge_html(rating)} **#{jersey} {athlete}** ({pos}){subbed_out} {' '.join(extras)}", unsafe_allow_html=True)

                if subs:
                    st.markdown("**Substitutes**")
                    for p in subs:
                        athlete = p.get("athlete", {}).get("displayName", "Unknown")
                        jersey = p.get("jersey", "")
                        pos = p.get("position", {}).get("abbreviation", "")
                        subbed_in = p.get("subbedIn", False)
                        if subbed_in:
                            rating, sm = parse_player_rating(p, did_win, did_draw)
                            st.markdown(f"{rating_badge_html(rating)} #{jersey} {athlete} ({pos}) 🔺 (Played)", unsafe_allow_html=True)
                        else:
                            st.caption(f"— #{jersey} {athlete} ({pos}) (Unused)")
    else:
        st.info("Lineups & player stats aren't published yet for this match.")

# --- SIDEBAR CONTROLS: COUNTRY -> LEAGUE ---
with st.sidebar:
    st.markdown("## ⚽ Controls")
    selected_country = st.selectbox("1️⃣ Choose Country / Region:", list(LEAGUES_BY_COUNTRY.keys()))
    country_leagues = LEAGUES_BY_COUNTRY[selected_country]
    selected_league = st.selectbox("2️⃣ Choose League / Cup:", list(country_leagues.keys()))
    league_code = country_leagues[selected_league]
    league_logo = get_league_logo(league_code)

    if league_logo:
        st.image(league_logo, width=80)

    selected_tz_label = st.selectbox("Match Timezone:", list(TIMEZONES.keys()))
    tz_name = TIMEZONES[selected_tz_label]
    st.divider()
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
    st.caption("Powered by ESPN public endpoints.")

# --- HERO HEADER WITH LEAGUE SYMBOL ---
logo_html = f'<img src="{league_logo}" class="hero-logo" alt="{selected_league} logo" />' if league_logo else ""
st.markdown(f'<div class="hero-banner">{logo_html}<div><h1>World Soccer Hub</h1><p>Viewing: <strong>{selected_league} ({selected_country})</strong> • Times in <strong>{selected_tz_label}</strong></p></div></div>', unsafe_allow_html=True)

tab_standings_team, tab_matches, tab_game = st.tabs([
    "🏆 Standings / Bracket & Team Matches",
    "📺 Live / Recent Scoreboard",
    "🎮 Penalty Game"
])

# ==============================================================================
# TAB 1: REAL-STYLE STANDINGS OR AUTOMATIC SVG KNOCKOUT BRACKET + TEAM MATCHES
# ==============================================================================
with tab_standings_team:
    st.subheader(f"🏆 {selected_league}")

    team_map = {}
    standings_url = f"https://site.web.api.espn.com/apis/v2/sports/soccer/{league_code}/standings"
    try:
        s_data = fetch_json(standings_url)
        children = s_data.get("children", [])
        if not children:
            render_knockout_bracket(league_code, selected_league, tz_name, team_map)
        else:
            for group in children:
                st.markdown(f"**{group.get('name', 'League Table')}**")
                entries = group.get("standings", {}).get("entries", [])
                rows = []
                for entry in entries:
                    team_obj = entry.get("team", {})
                    t_name = team_obj.get("displayName", "Unknown")
                    t_id = team_obj.get("id", "")
                    logos = team_obj.get("logos", [])
                    t_logo = logos[0].get("href", "") if logos else ""
                    team_map[t_name] = t_id

                    stats = {s["name"]: s.get("displayValue", "0") for s in entry.get("stats", [])}
                    stats_num = {s["name"]: s.get("value", 0) for s in entry.get("stats", [])}
                    rank_val = stats_num.get("rank", 999)
                    pts_val = stats_num.get("points", 0)
                    gd_val = stats_num.get("pointDifferential", 0)

                    form_str = ""
                    for s in entry.get("stats", []):
                        if s.get("name") in ("form", "last5"):
                            form_str = s.get("displayValue", "")
                            break

                    rows.append({
                        "_sort_rank": rank_val,
                        "_sort_pts": pts_val,
                        "_sort_gd": gd_val,
                        "pos": int(rank_val) if rank_val != 999 else stats.get("rank", "-"),
                        "name": t_name,
                        "logo": t_logo,
                        "mp": stats.get("gamesPlayed", "0"),
                        "w": stats.get("wins", "0"),
                        "d": stats.get("ties", "0"),
                        "l": stats.get("losses", "0"),
                        "gf": stats.get("pointsFor", "0"),
                        "ga": stats.get("pointsAgainst", "0"),
                        "gd": stats.get("pointDifferential", "0"),
                        "pts": stats.get("points", "0"),
                        "form": form_str,
                    })

                rows.sort(key=lambda r: (r["_sort_rank"], -r["_sort_pts"], -r["_sort_gd"]))

                html_rows = ""
                for r in rows:
                    img_tag = f'<img src="{r["logo"]}" class="team-crest" alt="{r["name"]}" />' if r["logo"] else ""
                    form_html = render_form_badges(r["form"])
                    html_rows += f'<tr><td class="col-club"><div class="club-cell"><span class="pos-num">{r["pos"]}</span>{img_tag}<span>{r["name"]}</span></div></td><td>{r["mp"]}</td><td>{r["w"]}</td><td>{r["d"]}</td><td>{r["l"]}</td><td>{r["gf"]}</td><td>{r["ga"]}</td><td>{r["gd"]}</td><td class="pts-cell">{r["pts"]}</td><td>{form_html}</td></tr>'

                table_html = f'<div class="standings-wrap"><table class="standings-table"><thead><tr><th class="col-club">Club</th><th>MP</th><th>W</th><th>D</th><th>L</th><th>GF</th><th>GA</th><th>GD</th><th>Pts</th><th>Last 5</th></tr></thead><tbody>{html_rows}</tbody></table></div>'
                st.markdown(table_html, unsafe_allow_html=True)
    except Exception:
        render_knockout_bracket(league_code, selected_league, tz_name, team_map)

    if not team_map:
        try:
            teams_url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/teams"
            t_data = fetch_json(teams_url)
            team_items = (
                t_data.get("sports", [{}])[0]
                .get("leagues", [{}])[0]
                .get("teams", [])
            )
            team_map = {item["team"]["displayName"]: item["team"]["id"] for item in team_items}
        except Exception:
            pass

    st.divider()
    st.subheader("🛡️ Select a Team to View Past Matches This Season & Match Center")

    if not team_map:
        st.info("No teams available to select for this competition right now.")
    else:
        col_a, col_b = st.columns(2)
        with col_a:
            chosen_team = st.selectbox("1️⃣ Choose a Team:", list(team_map.keys()))
        with col_b:
            current_comp_label = f"{selected_league} ({selected_country})"
            default_idx = list(ALL_LEAGUES.keys()).index(current_comp_label) if current_comp_label in ALL_LEAGUES else 0
            chosen_comp_name = st.selectbox("2️⃣ Choose Competition to Inspect:", list(ALL_LEAGUES.keys()), index=default_idx)
        team_id = team_map[chosen_team]
        comp_code = ALL_LEAGUES[chosen_comp_name]

        comp_logo = get_league_logo(comp_code)
        if comp_logo:
            st.image(comp_logo, width=48)

        events = get_team_season_events(comp_code, team_id)

        if not events:
            st.warning(f"No matches found for **{chosen_team}** in **{chosen_comp_name}** this season. Try picking their main league or another cup in step 2!")
        else:
            events_sorted = sorted(events, key=lambda e: e.get("date", ""), reverse=True)
            match_options = {}
            for ev in events_sorted:
                ev_id = ev.get("id", "")
                kickoff_str = format_match_datetime(ev.get("date", ""), tz_name)
                status_desc, state = get_event_status(ev)
                tag = "✅ PAST" if state == "post" else ("🔴 LIVE" if state == "in" else "🕒 UPCOMING")

                comps = (ev.get("competitions") or [{}])[0].get("competitors", [])
                if len(comps) < 2:
                    continue
                h = next((c for c in comps if c.get("homeAway") == "home"), comps[0])
                a = next((c for c in comps if c.get("homeAway") == "away"), comps[1])
                h_sc = h.get("score", {}).get("displayValue", "-") if isinstance(h.get("score"), dict) else h.get("score", "-")
                a_sc = a.get("score", {}).get("displayValue", "-") if isinstance(a.get("score"), dict) else a.get("score", "-")

                h_name = h.get("team", {}).get("displayName", "Home")
                a_name = a.get("team", {}).get("displayName", "Away")
                venue_name = (ev.get("competitions") or [{}])[0].get("venue", {}).get("fullName", "")

                label = f"{tag} | {kickoff_str} | {h_name} {h_sc}-{a_sc} {a_name} ({status_desc})"
                match_options[label] = (ev_id, h_name, a_name, h_sc, a_sc, status_desc, kickoff_str, venue_name)

            if match_options:
                selected_label = st.selectbox(f"3️⃣ Pick a Match ({len(match_options)} found this season):", list(match_options.keys()))
                ev_id, hn, an, hs, as_, st_txt, ko_str, vn = match_options[selected_label]
                st.divider()
                render_match_center(comp_code, ev_id, hn, an, hs, as_, st_txt, ko_str, vn)

# ==============================================================================
# TAB 2: LIVE / RECENT SCOREBOARD
# ==============================================================================
with tab_matches:
    scoreboard_url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/scoreboard"
    try:
        data = fetch_json(scoreboard_url)
        events = data.get("events", [])
        if not events:
            st.info(f"No matches scheduled right now for **{selected_league}**. Use the **Standings / Bracket & Team Matches** tab to see all past matches this season!")
        else:
            for event in events:
                ev_id = event.get("id", "")
                kickoff_str = format_match_datetime(event.get("date", ""), tz_name)
                comp = (event.get("competitions") or [{}])[0]
                status, _ = get_event_status(event)
                venue = comp.get("venue", {}).get("fullName", "")
                teams = comp.get("competitors", [])
                if len(teams) < 2:
                    continue
                home = next((t for t in teams if t.get("homeAway") == "home"), teams[0])
                away = next((t for t in teams if t.get("homeAway") == "away"), teams[1])
                h_name = home.get("team", {}).get("displayName", "Home")
                a_name = away.get("team", {}).get("displayName", "Away")
                h_score = home.get("score", "0")
                a_score = away.get("score", "0")

                with st.expander(f"📅 {kickoff_str}  |  {h_name} {h_score} - {a_score} {a_name}  ({status})"):
                    render_match_center(league_code, ev_id, h_name, a_name, h_score, a_score, status, kickoff_str, venue)
    except Exception as e:
        st.error(f"Could not load scores right now: {e}")

# ==============================================================================
# TAB 3: PLAYABLE PENALTY SHOOTOUT GAME
# ==============================================================================
with tab_game:
    st.subheader("🎮 Penalty Shootout")
    st.write("Click where you want to shoot on the goal! Can you beat the keeper?")

    game_html = """
    <div style="text-align:center; font-family: sans-serif; color: white;">
      <canvas id="pitch" width="600" height="360" style="background:#1b5e20; border:4px solid white; border-radius:10px; cursor:crosshair;"></canvas>
      <div style="margin-top:10px; font-size:20px; color:#f0f4f8;">
        Goals: <span id="goals">0</span> | Saves: <span id="saves">0</span>
        <button onclick="resetBall()" style="margin-left:15px; padding:6px 14px; font-size:14px; cursor:pointer; border-radius:6px; border:none; background:#00b09b; color:#0b132b; font-weight:bold;">Next Shot</button>
      </div>
    </div>
    <script>
      const canvas = document.getElementById('pitch');
      const ctx = canvas.getContext('2d');
      let goals = 0, saves = 0, shooting = false;
      const ball = { x: 300, y: 310, r: 12, vx: 0, vy: 0, targetX: 300, targetY: 310 };
      const keeper = { x: 300, y: 95, w: 60, h: 20, targetX: 300 };

      function draw() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        ctx.strokeStyle = 'white'; ctx.lineWidth = 3;
        ctx.strokeRect(120, 40, 360, 120);
        ctx.fillStyle = 'rgba(255,255,255,0.2)';
        ctx.fillRect(150, 20, 300, 70);
        ctx.strokeRect(150, 20, 300, 70);
        ctx.fillStyle = '#ff9800';
        ctx.fillRect(keeper.x - keeper.w/2, keeper.y, keeper.w, keeper.h);
        ctx.beginPath();
        ctx.arc(ball.x, ball.y, ball.r, 0, Math.PI * 2);
        ctx.fillStyle = 'white'; ctx.fill();
        ctx.strokeStyle = 'black'; ctx.lineWidth = 2; ctx.stroke();
      }

      function update() {
        if (shooting) {
          ball.x += ball.vx; ball.y += ball.vy;
          keeper.x += (keeper.targetX - keeper.x) * 0.18;
          if (ball.y <= ball.targetY || ball.y <= 40) {
            shooting = false;
            const inGoal = ball.x > 150 && ball.x < 450 && ball.y < 100;
            const hitKeeper = Math.abs(ball.x - keeper.x) < keeper.w/2 + 8;
            if (inGoal && !hitKeeper) {
              goals++; document.getElementById('goals').textContent = goals;
            } else {
              saves++; document.getElementById('saves').textContent = saves;
            }
          }
        }
        draw();
        requestAnimationFrame(update);
      }

      canvas.addEventListener('click', (e) => {
        if (shooting) return;
        const rect = canvas.getBoundingClientRect();
        ball.targetX = e.clientX - rect.left;
        ball.targetY = Math.min(e.clientY - rect.top, 85);
        ball.vx = (ball.targetX - ball.x) / 18;
        ball.vy = (ball.targetY - ball.y) / 18;
        keeper.targetX = 180 + Math.random() * 240;
        shooting = true;
      });

      function resetBall() {
        shooting = false; ball.x = 300; ball.y = 310; keeper.x = 300; keeper.targetX = 300;
      }
      update();
    </script>
    """
    components.html(game_html, height=430)