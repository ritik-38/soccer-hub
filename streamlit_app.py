import json
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import requests
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="World Soccer Hub • Made by Ritish", page_icon="⚽", layout="wide")

# --- COLORFUL MODERN STYLING ---
st.markdown("""<style>
.stApp {
    background: radial-gradient(circle at top right, #1e293b 0%, #0f172a 45%, #090d16 100%);
    color: #f8fafc;
}
.hero-banner {
    background: linear-gradient(120deg, #00c6ff 0%, #0072ff 45%, #7c3aed 100%);
    padding: 20px 26px;
    border-radius: 18px;
    margin-bottom: 16px;
    border: 1px solid rgba(255,255,255,0.22);
    display: flex;
    align-items: center;
    gap: 18px;
    box-shadow: 0 10px 30px rgba(0, 114, 255, 0.25);
}
.hero-logo {
    width: 68px; height: 68px; object-fit: contain;
    background: rgba(255,255,255,0.95);
    border-radius: 14px; padding: 6px;
}
.hero-banner h1 { margin: 0; color: #ffffff; font-size: 2.1rem; font-weight: 900; letter-spacing: -0.02em; }
.hero-banner p { margin: 4px 0 0 0; color: #e0f2fe; font-size: 0.96rem; font-weight: 600; }
.credit-pill {
    display: inline-block;
    background: rgba(255,255,255,0.2);
    color: #fff;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 800;
    margin-left: 8px;
}
.standings-wrap {
    background: linear-gradient(180deg, #161f33 0%, #101727 100%);
    border: 1px solid rgba(56, 189, 248, 0.25);
    border-radius: 14px;
    overflow-x: auto;
    margin-bottom: 16px;
    box-shadow: 0 8px 20px rgba(0,0,0,0.3);
}
.standings-table { width: 100%; border-collapse: collapse; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; color: #f1f5f9; font-size: 0.92rem; }
.standings-table th { text-align: center; color: #38bdf8; font-weight: 800; padding: 12px 10px; border-bottom: 2px solid rgba(56,189,248,0.25); font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.05em; }
.standings-table th.col-club, .standings-table td.col-club { text-align: left; min-width: 230px; }
.standings-table td { text-align: center; padding: 10px 10px; border-bottom: 1px solid rgba(255,255,255,0.06); vertical-align: middle; }
.standings-table tr:hover td { background: rgba(56, 189, 248, 0.10); }
.club-cell { display: flex; align-items: center; gap: 10px; font-weight: 600; }
.pos-num { width: 24px; height: 24px; border-radius: 6px; background: rgba(255,255,255,0.08); display: inline-flex; align-items: center; justify-content: center; color: #e2e8f0; font-weight: 800; font-size: 0.8rem; }
.team-crest { width: 24px; height: 24px; object-fit: contain; vertical-align: middle; }
.team-crest-lg { width: 42px; height: 42px; object-fit: contain; vertical-align: middle; }
.team-badge-inline { display: inline-flex; align-items: center; gap: 8px; }
.pts-cell { font-weight: 900; color: #38bdf8; font-size: 1rem; }
.form-wrap { display: inline-flex; align-items: center; gap: 5px; }
.form-dot { width: 20px; height: 20px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 800; color: #ffffff; }
.form-w { background: #10b981; }
.form-d { background: #64748b; }
.form-l { background: #ef4444; }
.match-card {
    background: linear-gradient(135deg, rgba(30, 41, 59, 0.92) 0%, rgba(15, 23, 42, 0.95) 100%);
    border: 1px solid rgba(56, 189, 248, 0.25);
    border-radius: 14px;
    padding: 16px 20px;
    margin-bottom: 12px;
    box-shadow: 0 6px 16px rgba(0,0,0,0.28);
}
.match-row { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
.match-team { flex: 1; display: flex; align-items: center; gap: 10px; font-size: 1.05rem; font-weight: 800; }
.match-team.away { justify-content: flex-end; text-align: right; }
.score-pill {
    background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%);
    border: 2px solid #38bdf8;
    color: #ffffff;
    padding: 6px 16px;
    border-radius: 12px;
    font-size: 1.4rem;
    font-weight: 900;
    text-align: center;
    min-width: 96px;
}
.status-badge { display: inline-block; background: #10b981; color: #052e16; font-weight: 800; padding: 2px 10px; border-radius: 999px; font-size: 0.76rem; margin-top: 6px; }
.datetime-line { text-align: center; color: #7dd3fc; font-size: 0.84rem; margin-bottom: 10px; font-weight: 700; }
.stat-box { background: rgba(56, 189, 248, 0.12); border-left: 4px solid #38bdf8; padding: 8px 12px; border-radius: 8px; margin: 5px 0; }
.rating-high { background: #10b981; color: #052e16; font-weight: 900; padding: 2px 8px; border-radius: 6px; font-size: 0.84rem; }
.rating-mid { background: #f59e0b; color: #451a03; font-weight: 900; padding: 2px 8px; border-radius: 6px; font-size: 0.84rem; }
.rating-low { background: #ef4444; color: #ffffff; font-weight: 900; padding: 2px 8px; border-radius: 6px; font-size: 0.84rem; }
.leader-card {
    background: linear-gradient(90deg, rgba(30, 41, 59, 0.9) 0%, rgba(15, 23, 42, 0.9) 100%);
    border: 1px solid rgba(168, 85, 247, 0.35);
    border-radius: 12px;
    padding: 10px 14px;
    margin-bottom: 8px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}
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
    "India": {"Indian Super League (ISL)": "ind.1"},
    "USA": {"MLS": "usa.1", "U.S. Open Cup": "usa.open"},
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

MAJOR_LEAGUES_STATS = {
    "Premier League": "eng.1",
    "LaLiga": "esp.1",
    "Serie A": "ita.1",
    "Bundesliga": "ger.1",
    "Ligue 1": "fra.1",
    "UEFA Champions League": "uefa.champions",
}

TIMEZONES = {
    "Eastern Time (EST/EDT)": "America/New_York",
    "Central Time (CST/CDT)": "America/Chicago",
    "Pacific Time (PST/PDT)": "America/Los_Angeles",
    "UK Time (GMT/BST)": "Europe/London",
    "Central Europe (CET/CEST)": "Europe/Madrid",
    "India Time (IST)": "Asia/Kolkata",
    "UTC": "UTC",
}

PAGES = [
    "🏠 Home",
    "🔥 Top Players",
    "🏆 Standings & Teams",
    "🎬 Recent Matches",
    "📺 Scoreboard",
    "🎮 Liquid Soccer Game",
]

# --- SESSION STATE DEFAULTS ---
if "selected_country" not in st.session_state:
    st.session_state["selected_country"] = "England"
if "selected_league" not in st.session_state:
    st.session_state["selected_league"] = "Premier League"
if "active_page" not in st.session_state:
    st.session_state["active_page"] = "🏠 Home"

# --- HELPERS ---
@st.cache_data(ttl=120)
def fetch_json(url):
    res = requests.get(url, timeout=10)
    res.raise_for_status()
    return res.json()

def badge_html(name, logo_url="", size=24):
    """Always returns a team name paired with its badge (or a crisp fallback shield)."""
    if logo_url:
        img = f'<img src="{logo_url}" style="width:{size}px;height:{size}px;object-fit:contain;vertical-align:middle;" alt="{name}" />'
    else:
        img = f'<span style="display:inline-flex;align-items:center;justify-content:center;width:{size}px;height:{size}px;border-radius:50%;background:#1e3a8a;color:#fff;font-size:{max(10, size//2)}px;font-weight:800;">🛡️</span>'
    return f'<span class="team-badge-inline">{img}<span>{name}</span></span>'

@st.cache_data(ttl=3600)
def get_league_logo(league_code):
    try:
        data = fetch_json(f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/scoreboard")
        leagues = data.get("leagues", [])
        if leagues and leagues[0].get("logos"):
            return leagues[0]["logos"][0].get("href", "")
    except Exception:
        pass
    return ""

@st.cache_data(ttl=600)
def get_league_leaders(league_code):
    goals_list, assists_list = [], []
    url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/statistics"
    try:
        data = fetch_json(url)
        for g in data.get("stats", []):
            name = (g.get("name") or "").lower()
            leaders = g.get("leaders", [])
            if "goal" in name and "assist" not in name and not goals_list:
                for l in leaders[:10]:
                    ath = l.get("athlete", {})
                    team = ath.get("team", {})
                    t_logos = team.get("logos", [])
                    goals_list.append({
                        "player": ath.get("displayName", "Unknown"),
                        "team": team.get("displayName", ""),
                        "team_logo": t_logos[0].get("href", "") if t_logos else "",
                        "value": l.get("displayValue", str(l.get("value", 0))),
                    })
            elif "assist" in name and not assists_list:
                for l in leaders[:10]:
                    ath = l.get("athlete", {})
                    team = ath.get("team", {})
                    t_logos = team.get("logos", [])
                    assists_list.append({
                        "player": ath.get("displayName", "Unknown"),
                        "team": team.get("displayName", ""),
                        "team_logo": t_logos[0].get("href", "") if t_logos else "",
                        "value": l.get("displayValue", str(l.get("value", 0))),
                    })
    except Exception:
        pass
    return goals_list, assists_list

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
    return (
        type_obj.get("shortDetail") or type_obj.get("description") or "Scheduled",
        type_obj.get("state") or "",
    )

def get_comp_team_logo(comp_entry):
    t = comp_entry.get("team", {})
    if t.get("logo"):
        return t["logo"]
    logos = t.get("logos", [])
    return logos[0].get("href", "") if logos else ""

@st.cache_data(ttl=120)
def get_recent_matches(league_code, limit=10):
    end_dt = datetime.now()
    start_dt = end_dt - timedelta(days=21)
    date_range = f"{start_dt.strftime('%Y%m%d')}-{end_dt.strftime('%Y%m%d')}"
    urls = [
        f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/scoreboard?dates={date_range}",
        f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/scoreboard",
    ]
    seen, events = set(), []
    for url in urls:
        try:
            data = fetch_json(url)
            for ev in data.get("events", []):
                eid = ev.get("id")
                if eid and eid not in seen:
                    seen.add(eid)
                    events.append(ev)
        except Exception:
            continue
    events.sort(key=lambda e: e.get("date", ""), reverse=True)
    finished = [ev for ev in events if get_event_status(ev)[1] in ("post", "in")]
    return (finished if finished else events)[:limit]

def render_form_badges(form_str):
    if not form_str:
        return "<span style='color:#94a3b8;'>-</span>"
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
    urls = [
        f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/teams/{team_id}/schedule",
        f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/teams/{team_id}/schedule?season={current_year}",
        f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/teams/{team_id}/schedule?season={current_year - 1}",
    ]
    seen, all_events = set(), []
    for url in urls:
        try:
            data = fetch_json(url)
            for ev in data.get("events", []):
                eid = ev.get("id")
                if eid and eid not in seen:
                    seen.add(eid)
                    all_events.append(ev)
        except Exception:
            continue
    return all_events

def get_knockout_events(league_code):
    current_year = datetime.now().year
    urls = [
        f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/scoreboard",
        f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/scoreboard?dates={current_year}0101-{current_year}1231",
        f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/scoreboard?dates={current_year - 1}0101-{current_year - 1}1231",
    ]
    seen, events = set(), []
    for url in urls:
        try:
            data = fetch_json(url)
            for ev in data.get("events", []):
                eid = ev.get("id")
                if eid and eid not in seen:
                    seen.add(eid)
                    events.append(ev)
        except Exception:
            continue
    return events

def _round_sort_key(round_name):
    n = round_name.lower()
    if "round of 32" in n or "first" in n or "1st" in n: return 1
    if "round of 16" in n or "second" in n or "2nd" in n: return 2
    if "quarter" in n: return 3
    if "semi" in n: return 4
    if "third" in n or "3rd" in n: return 5
    if "final" in n: return 6
    return 0

def render_knockout_bracket(league_code, league_name, tz_name, team_map, logo_map):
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
                logo_map[t_obj["displayName"]] = get_comp_team_logo(c)

        notes = comp.get("notes") or ev.get("notes") or []
        round_name = notes[0].get("headline", "") if notes else ""
        if not round_name:
            round_name = (ev.get("season") or {}).get("slug", "").replace("-", " ").title() or "Matches"
        rounds.setdefault(round_name, []).append(ev)

    bracket_data = []
    max_matches = 1
    for r_name in sorted(rounds.keys(), key=_round_sort_key):
        r_matches = []
        for ev in rounds[r_name]:
            comp = (ev.get("competitions") or [{}])[0]
            comps = comp.get("competitors", [])
            if len(comps) < 2:
                continue
            h = next((c for c in comps if c.get("homeAway") == "home"), comps[0])
            a = next((c for c in comps if c.get("homeAway") == "away"), comps[1])
            st_txt, _ = get_event_status(ev)
            ko_short = format_match_datetime(ev.get("date", ""), tz_name).split("•")[0].strip()
            r_matches.append({
                "meta_left": ko_short,
                "meta_right": st_txt,
                "h_name": h.get("team", {}).get("shortDisplayName") or h.get("team", {}).get("displayName", "TBD"),
                "h_logo": get_comp_team_logo(h),
                "h_score": str(h.get("score", "-")),
                "h_win": bool(h.get("winner", False)),
                "a_name": a.get("team", {}).get("shortDisplayName") or a.get("team", {}).get("displayName", "TBD"),
                "a_logo": get_comp_team_logo(a),
                "a_score": str(a.get("score", "-")),
                "a_win": bool(a.get("winner", False)),
            })
        if r_matches:
            max_matches = max(max_matches, len(r_matches))
            bracket_data.append({"name": r_name, "matches": r_matches})

    frame_height = max(320, min(900, max_matches * 118 + 90))
    data_json = json.dumps(bracket_data)
    bracket_html = f"""
    <!DOCTYPE html><html><head><style>
      body {{ margin:0; padding:12px; background:#0f172a; color:#f0f4f8; font-family:sans-serif; overflow-x:auto; }}
      #bracket-stage {{ position:relative; display:flex; align-items:stretch; gap:48px; min-height:240px; padding:8px 12px; }}
      #connector-svg {{ position:absolute; top:0; left:0; width:100%; height:100%; pointer-events:none; z-index:0; }}
      .round-col {{ position:relative; z-index:1; min-width:225px; display:flex; flex-direction:column; }}
      .round-title {{ text-align:center; color:#38bdf8; font-weight:800; font-size:12px; text-transform:uppercase; padding-bottom:8px; margin-bottom:12px; border-bottom:2px solid rgba(56,189,248,0.4); }}
      .round-matches {{ flex:1; display:flex; flex-direction:column; justify-content:space-around; gap:18px; }}
      .match-box {{ background:#1e293b; border:1px solid rgba(255,255,255,0.16); border-radius:10px; overflow:hidden; }}
      .match-meta {{ background:rgba(255,255,255,0.06); color:#94a3b8; font-size:11px; padding:4px 10px; display:flex; justify-content:space-between; }}
      .team-row {{ display:flex; align-items:center; justify-content:space-between; padding:7px 10px; border-top:1px solid rgba(255,255,255,0.07); font-size:13px; }}
      .team-left {{ display:flex; align-items:center; gap:8px; }}
      .crest {{ width:20px; height:20px; object-fit:contain; }}
      .winner {{ color:#4ade80; font-weight:800; }}
      .score {{ font-weight:800; }}
    </style></head><body>
      <div id="bracket-stage"><svg id="connector-svg"></svg></div>
      <script>
        const rounds = {data_json};
        const stage = document.getElementById('bracket-stage');
        const svg = document.getElementById('connector-svg');
        const colNodes = [];
        rounds.forEach((round) => {{
          const col = document.createElement('div'); col.className = 'round-col';
          const title = document.createElement('div'); title.className = 'round-title'; title.textContent = round.name;
          col.appendChild(title);
          const list = document.createElement('div'); list.className = 'round-matches';
          const matchEls = [];
          round.matches.forEach(m => {{
            const box = document.createElement('div'); box.className = 'match-box';
            const hImg = m.h_logo ? `<img class="crest" src="${{m.h_logo}}" />` : '🛡️';
            const aImg = m.a_logo ? `<img class="crest" src="${{m.a_logo}}" />` : '🛡️';
            box.innerHTML = `<div class="match-meta"><span>${{m.meta_left}}</span><span>${{m.meta_right}}</span></div>
              <div class="team-row ${{m.h_win ? 'winner' : ''}}"><div class="team-left">${{hImg}}<span>${{m.h_name}}</span></div><span class="score">${{m.h_score}}</span></div>
              <div class="team-row ${{m.a_win ? 'winner' : ''}}"><div class="team-left">${{aImg}}<span>${{m.a_name}}</span></div><span class="score">${{m.a_score}}</span></div>`;
            list.appendChild(box); matchEls.push(box);
          }});
          col.appendChild(list); stage.appendChild(col); colNodes.push(matchEls);
        }});
        function drawLines() {{
          const sr = stage.getBoundingClientRect();
          svg.setAttribute('width', stage.scrollWidth); svg.setAttribute('height', stage.scrollHeight); svg.innerHTML = '';
          for (let r = 0; r < colNodes.length - 1; r++) {{
            colNodes[r].forEach((box, idx) => {{
              const target = colNodes[r+1][Math.min(Math.floor(idx/2), colNodes[r+1].length-1)];
              if (!target) return;
              const a = box.getBoundingClientRect(), b = target.getBoundingClientRect();
              const x1 = a.right - sr.left, y1 = a.top + a.height/2 - sr.top;
              const x2 = b.left - sr.left, y2 = b.top + b.height/2 - sr.top;
              const midX = x1 + (x2 - x1)/2;
              const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
              p.setAttribute('d', `M ${{x1}} ${{y1}} H ${{midX}} V ${{y2}} H ${{x2}}`);
              p.setAttribute('fill', 'none'); p.setAttribute('stroke', '#38bdf8'); p.setAttribute('stroke-width', '2');
              svg.appendChild(p);
            }});
          }}
        }}
        setTimeout(drawLines, 80); window.addEventListener('resize', drawLines);
      </script></body></html>"""
    components.html(bracket_html, height=frame_height, scrolling=True)

def get_match_summary(league_code, event_id):
    try:
        return fetch_json(f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/summary?event={event_id}")
    except Exception:
        return None

def parse_player_rating(player, did_win=False, did_draw=False):
    rating = 6.5 + (0.3 if did_win else (0.0 if did_draw else -0.2))
    sm = {}
    for s in player.get("stats", []):
        try:
            sm[s.get("name", "")] = float(s.get("value", 0))
        except Exception:
            sm[s.get("name", "")] = 0.0
    rating += sm.get("totalGoals", sm.get("goals", 0)) * 1.1
    rating += sm.get("goalAssists", sm.get("assists", 0)) * 0.7
    rating += sm.get("shotsOnTarget", 0) * 0.2 + sm.get("saves", 0) * 0.25
    rating -= sm.get("yellowCards", 0) * 0.4 + sm.get("redCards", 0) * 1.5 + sm.get("foulsCommitted", 0) * 0.08
    return round(max(3.0, min(10.0, rating)), 1), sm

def rating_badge_html(val):
    cls = "rating-high" if val >= 7.5 else ("rating-mid" if val >= 6.3 else "rating-low")
    return f"<span class='{cls}'>{val:.1f}</span>"

def render_inpage_video_player(mp4_url, title="Match Highlight", poster_url=""):
    safe_title = title.replace('"', "&quot;").replace("'", "&#39;")
    video_html = f"""
    <!DOCTYPE html><html><head><style>
      body {{ margin:0; padding:0; background:#0f172a; font-family:sans-serif; }}
      .wrap {{ position:relative; border-radius:10px; overflow:hidden; border:1px solid rgba(56,189,248,0.4); background:#000; }}
      video {{ width:100%; max-height:240px; display:block; cursor:pointer; background:#000; }}
      .fs-btn {{ position:absolute; bottom:44px; right:10px; background:#00c6ff; color:#0f172a; border:none; border-radius:6px; padding:5px 10px; font-weight:800; font-size:12px; cursor:pointer; }}
      .cap {{ color:#f1f5f9; font-size:12px; font-weight:600; padding:6px 10px; background:#1e293b; }}
    </style></head><body>
      <div class="wrap">
        <video id="v" controls playsinline preload="metadata" poster="{poster_url}">
          <source src="{mp4_url}" type="video/mp4">
        </video>
        <button class="fs-btn" onclick="goFS()">⛶ Fullscreen</button>
        <div class="cap">{safe_title}</div>
      </div>
      <script>
        const v = document.getElementById('v');
        function goFS() {{ v.play(); if (v.requestFullscreen) v.requestFullscreen(); else if (v.webkitRequestFullscreen) v.webkitRequestFullscreen(); }}
        v.addEventListener('click', () => {{ if (!document.fullscreenElement) goFS(); }});
      </script></body></html>"""
    components.html(video_html, height=280)

def render_match_center(league_code, event_id, home_name, away_name, home_score, away_score, status_text, kickoff_str="", venue="", home_logo="", away_logo=""):
    st.markdown(
        f"<div class='match-card'>"
        f"<div class='datetime-line'>📅 {kickoff_str} {('• 📍 ' + venue) if venue else ''}</div>"
        f"<div class='match-row'>"
        f"<div class='match-team'>{badge_html(home_name, home_logo, 38)}</div>"
        f"<div><div class='score-pill'>{home_score} - {away_score}</div><div style='text-align:center;'><span class='status-badge'>{status_text}</span></div></div>"
        f"<div class='match-team away'>{badge_html(away_name, away_logo, 38)}</div>"
        f"</div></div>",
        unsafe_allow_html=True,
    )

    summary = get_match_summary(league_code, event_id)
    if not summary:
        st.warning("Detailed match report isn't available yet from ESPN for this match.")
        return

    # Inline ESPN Video Highlights (no YouTube redirects)
    videos = summary.get("videos", [])
    with st.expander("🎬 Match Highlights (Plays Inside App)", expanded=bool(videos)):
        if videos:
            cols = st.columns(min(len(videos), 2))
            for i, v in enumerate(videos[:4]):
                with cols[i % len(cols)]:
                    title = v.get("headline") or v.get("title") or "Match Highlight"
                    thumb = v.get("thumbnail", "")
                    source = (v.get("links") or {}).get("source") or {}
                    mp4_url = (source.get("HD") or {}).get("href") or (source.get("full") or {}).get("href") or source.get("href") or ""
                    if mp4_url:
                        render_inpage_video_player(mp4_url, title, thumb)
                    elif thumb:
                        st.image(thumb, use_container_width=True)
                        st.caption(f"**{title}** (No direct MP4 stream available from ESPN)")
        else:
            st.caption("No direct ESPN highlight video available for this match yet.")

    # Team Boxscore
    box_teams = summary.get("boxscore", {}).get("teams", [])
    if len(box_teams) == 2:
        st.markdown("#### 📈 Team Match Stats")
        t1_stats = {s["label"]: s["displayValue"] for s in box_teams[0].get("statistics", [])}
        t2_stats = {s["label"]: s["displayValue"] for s in box_teams[1].get("statistics", [])}
        t1_name, t2_name = box_teams[0]["team"]["displayName"], box_teams[1]["team"]["displayName"]
        all_labels = list(dict.fromkeys(list(t1_stats.keys()) + list(t2_stats.keys())))
        rows = [{t1_name: t1_stats.get(lbl, "-"), "Stat": lbl, t2_name: t2_stats.get(lbl, "-")} for lbl in all_labels]
        if rows:
            st.dataframe(rows, use_container_width=True, hide_index=True)

    # Timeline
    key_events = summary.get("keyEvents", [])
    if key_events:
        with st.expander("⏱️ Match Timeline", expanded=True):
            for ev in key_events:
                clock = ev.get("clock", {}).get("displayValue", "")
                text = ev.get("text", "")
                if text:
                    st.markdown(f"<div class='stat-box'><strong>{clock}</strong> — {text}</div>", unsafe_allow_html=True)

    # Lineups with Team Badges
    rosters = summary.get("rosters", [])
    if rosters:
        st.markdown("#### 👥 Lineups & Player Ratings")
        try:
            hs_int, as_int = int(home_score), int(away_score)
        except Exception:
            hs_int, as_int = 0, 0
        rc1, rc2 = st.columns(2)
        for idx, r in enumerate(rosters[:2]):
            col = rc1 if idx == 0 else rc2
            t_name = r.get("team", {}).get("displayName", "Team")
            t_logo = (home_logo if idx == 0 else away_logo) or (r.get("team", {}).get("logo", ""))
            is_home = (r.get("homeAway") == "home") or (idx == 0)
            did_win = (hs_int > as_int) if is_home else (as_int > hs_int)
            did_draw = (hs_int == as_int)
            starters = [p for p in r.get("roster", []) if p.get("starter", False)]
            with col:
                st.markdown(f"##### {badge_html(t_name, t_logo, 28)}", unsafe_allow_html=True)
                for p in starters:
                    athlete = p.get("athlete", {}).get("displayName", "Unknown")
                    jersey = p.get("jersey", "")
                    pos = p.get("position", {}).get("abbreviation", "")
                    rating, sm = parse_player_rating(p, did_win, did_draw)
                    extras = []
                    if sm.get("totalGoals", sm.get("goals", 0)) > 0: extras.append(f"⚽{int(sm.get('totalGoals', sm.get('goals', 0)))}")
                    if sm.get("goalAssists", sm.get("assists", 0)) > 0: extras.append(f"🅰️{int(sm.get('goalAssists', sm.get('assists', 0)))}")
                    if sm.get("yellowCards", 0) > 0: extras.append("🟨")
                    if sm.get("redCards", 0) > 0: extras.append("🟥")
                    st.markdown(f"{rating_badge_html(rating)} **#{jersey} {athlete}** ({pos}) {' '.join(extras)}", unsafe_allow_html=True)

# --- SIDEBAR CONTROLS ---
countries_list = list(LEAGUES_BY_COUNTRY.keys())
with st.sidebar:
    st.markdown("## ⚽ World Soccer Hub")
    st.caption("Made by **Ritish**")
    st.divider()
    selected_page = st.radio("📍 Navigate:", PAGES, index=PAGES.index(st.session_state["active_page"]), key="nav_radio")
    st.session_state["active_page"] = selected_page
    st.divider()
    c_idx = countries_list.index(st.session_state["selected_country"]) if st.session_state["selected_country"] in countries_list else 0
    selected_country = st.selectbox("🌍 Country / Region:", countries_list, index=c_idx)
    st.session_state["selected_country"] = selected_country
    leagues_list = list(LEAGUES_BY_COUNTRY[selected_country].keys())
    l_idx = leagues_list.index(st.session_state["selected_league"]) if st.session_state["selected_league"] in leagues_list else 0
    selected_league = st.selectbox("🏆 League / Cup:", leagues_list, index=l_idx)
    st.session_state["selected_league"] = selected_league
    league_code = LEAGUES_BY_COUNTRY[selected_country][selected_league]
    league_logo = get_league_logo(league_code)
    if league_logo:
        st.image(league_logo, width=78)
    selected_tz_label = st.selectbox("🕒 Timezone:", list(TIMEZONES.keys()))
    tz_name = TIMEZONES[selected_tz_label]
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

# --- HERO BANNER ---
logo_html = f'<img src="{league_logo}" class="hero-logo" alt="{selected_league}" />' if league_logo else ""
st.markdown(
    f'<div class="hero-banner">{logo_html}<div><h1>World Soccer Hub <span class="credit-pill">Made by Ritish</span></h1>'
    f'<p>🏆 {selected_league} ({selected_country}) &nbsp;•&nbsp; 🕒 {selected_tz_label}</p></div></div>',
    unsafe_allow_html=True,
)

# --- TOP QUICK-NAV BAR (EASY TO SEE & CLICK EVERYWHERE) ---
nav_cols = st.columns(len(PAGES))
for i, p_name in enumerate(PAGES):
    with nav_cols[i]:
        btn_type = "primary" if st.session_state["active_page"] == p_name else "secondary"
        if st.button(p_name, key=f"topnav_{i}", use_container_width=True, type=btn_type):
            st.session_state["active_page"] = p_name
            st.rerun()
st.write("")

# ==============================================================================
# PAGE 1: HOME
# ==============================================================================
if selected_page == "🏠 Home":
    st.subheader("🚀 Quick-Select Country & Competition")
    for country, comps in LEAGUES_BY_COUNTRY.items():
        with st.expander(f"**{country}** ({len(comps)} competitions)", expanded=(country == selected_country)):
            cols = st.columns(min(4, len(comps)))
            for i, (comp_name, _) in enumerate(comps.items()):
                with cols[i % len(cols)]:
                    if st.button(comp_name, key=f"qs_{country}_{comp_name}", use_container_width=True):
                        st.session_state["selected_country"] = country
                        st.session_state["selected_league"] = comp_name
                        st.session_state["active_page"] = "🏆 Standings & Teams"
                        st.rerun()

# ==============================================================================
# PAGE 2: TOP PLAYERS (WITH TEAM BADGES)
# ==============================================================================
elif selected_page == "🔥 Top Players":
    st.subheader("🔥 Top Performers (Goals & Assists)")
    leader_league_name = st.selectbox("Select Major League:", list(MAJOR_LEAGUES_STATS.keys()))
    goals_leaders, assists_leaders = get_league_leaders(MAJOR_LEAGUES_STATS[leader_league_name])
    g_col, a_col = st.columns(2)
    with g_col:
        st.markdown("#### ⚽ Top Scorers")
        if goals_leaders:
            for idx, item in enumerate(goals_leaders, 1):
                st.markdown(
                    f"<div class='leader-card'><div><strong>{idx}. {item['player']}</strong><br>"
                    f"<small style='color:#94a3b8;'>{badge_html(item['team'], item['team_logo'], 18)}</small></div>"
                    f"<span class='rating-high'>{item['value']} G</span></div>",
                    unsafe_allow_html=True,
                )
        else:
            st.info("No goal leader data available right now.")
    with a_col:
        st.markdown("#### 🅰️ Top Assists")
        if assists_leaders:
            for idx, item in enumerate(assists_leaders, 1):
                st.markdown(
                    f"<div class='leader-card'><div><strong>{idx}. {item['player']}</strong><br>"
                    f"<small style='color:#94a3b8;'>{badge_html(item['team'], item['team_logo'], 18)}</small></div>"
                    f"<span class='rating-mid'>{item['value']} A</span></div>",
                    unsafe_allow_html=True,
                )
        else:
            st.info("No assist leader data available right now.")

# ==============================================================================
# PAGE 3: STANDINGS / BRACKET & TEAM MATCHES (WITH BADGES EVERYWHERE)
# ==============================================================================
elif selected_page == "🏆 Standings & Teams":
    st.subheader(f"🏆 {selected_league}")
    team_map, logo_map = {}, {}
    try:
        s_data = fetch_json(f"https://site.web.api.espn.com/apis/v2/sports/soccer/{league_code}/standings")
        children = s_data.get("children", [])
        if not children:
            render_knockout_bracket(league_code, selected_league, tz_name, team_map, logo_map)
        else:
            for group in children:
                st.markdown(f"**{group.get('name', 'League Table')}**")
                rows = []
                for entry in group.get("standings", {}).get("entries", []):
                    t_obj = entry.get("team", {})
                    t_name = t_obj.get("displayName", "Unknown")
                    t_id = t_obj.get("id", "")
                    t_logo = t_obj["logos"][0].get("href", "") if t_obj.get("logos") else ""
                    team_map[t_name] = t_id
                    logo_map[t_name] = t_logo
                    stats = {s["name"]: s.get("displayValue", "0") for s in entry.get("stats", [])}
                    stats_num = {s["name"]: s.get("value", 0) for s in entry.get("stats", [])}
                    form_str = next((s.get("displayValue", "") for s in entry.get("stats", []) if s.get("name") in ("form", "last5")), "")
                    rows.append({
                        "_rank": stats_num.get("rank", 999),
                        "_pts": stats_num.get("points", 0),
                        "_gd": stats_num.get("pointDifferential", 0),
                        "pos": int(stats_num.get("rank", 999)) if stats_num.get("rank", 999) != 999 else "-",
                        "name": t_name, "logo": t_logo,
                        "mp": stats.get("gamesPlayed", "0"), "w": stats.get("wins", "0"),
                        "d": stats.get("ties", "0"), "l": stats.get("losses", "0"),
                        "gf": stats.get("pointsFor", "0"), "ga": stats.get("pointsAgainst", "0"),
                        "gd": stats.get("pointDifferential", "0"), "pts": stats.get("points", "0"),
                        "form": form_str,
                    })
                rows.sort(key=lambda r: (r["_rank"], -r["_pts"], -r["_gd"]))
                tr_html = "".join(
                    f"<tr><td class='col-club'><div class='club-cell'><span class='pos-num'>{r['pos']}</span>{badge_html(r['name'], r['logo'], 24)}</div></td>"
                    f"<td>{r['mp']}</td><td>{r['w']}</td><td>{r['d']}</td><td>{r['l']}</td>"
                    f"<td>{r['gf']}</td><td>{r['ga']}</td><td>{r['gd']}</td>"
                    f"<td class='pts-cell'>{r['pts']}</td><td>{render_form_badges(r['form'])}</td></tr>"
                    for r in rows
                )
                st.markdown(
                    "<div class='standings-wrap'><table class='standings-table'>"
                    "<thead><tr><th class='col-club'>Club</th><th>MP</th><th>W</th><th>D</th><th>L</th><th>GF</th><th>GA</th><th>GD</th><th>Pts</th><th>Last 5</th></tr></thead>"
                    f"<tbody>{tr_html}</tbody></table></div>",
                    unsafe_allow_html=True,
                )
    except Exception:
        render_knockout_bracket(league_code, selected_league, tz_name, team_map, logo_map)

    st.divider()
    st.subheader("🛡️ Team Season Matches & Match Center")
    if team_map:
        selected_team_name = st.selectbox("Select a team:", sorted(team_map.keys()))
        st.markdown(f"### {badge_html(selected_team_name, logo_map.get(selected_team_name, ''), 42)}", unsafe_allow_html=True)
        t_events = get_team_season_events(league_code, team_map[selected_team_name])
        if t_events:
            t_events.sort(key=lambda e: e.get("date", ""), reverse=True)
            match_lookup = {}
            for ev in t_events:
                comp = (ev.get("competitions") or [{}])[0]
                comps = comp.get("competitors", [])
                if len(comps) < 2: continue
                h = next((c for c in comps if c.get("homeAway") == "home"), comps[0])
                a = next((c for c in comps if c.get("homeAway") == "away"), comps[1])
                h_name, a_name = h.get("team", {}).get("displayName", "Home"), a.get("team", {}).get("displayName", "Away")
                h_logo, a_logo = get_comp_team_logo(h), get_comp_team_logo(a)
                h_score = h.get("score", {}).get("displayValue", "-") if isinstance(h.get("score"), dict) else h.get("score", "-")
                a_score = a.get("score", {}).get("displayValue", "-") if isinstance(a.get("score"), dict) else a.get("score", "-")
                st_txt, _ = get_event_status(ev)
                ko_str = format_match_datetime(ev.get("date", ""), tz_name)
                label = f"{ko_str.split('•')[0].strip()} | {h_name} {h_score}-{a_score} {a_name} ({st_txt})"
                match_lookup[label] = (ev, h_name, a_name, h_score, a_score, st_txt, ko_str, comp.get("venue", {}).get("fullName", ""), h_logo, a_logo)
            if match_lookup:
                picked = st.selectbox("Choose a match:", list(match_lookup.keys()))
                ev, hn, an, hs, as_, st_txt, ko_str, venue, hl, al = match_lookup[picked]
                render_match_center(league_code, ev.get("id"), hn, an, hs, as_, st_txt, ko_str, venue, hl, al)
        else:
            st.info("No season matches found for this team.")

# ==============================================================================
# PAGE 4: 10 MOST RECENT MATCHES (WITH TEAM BADGES)
# ==============================================================================
elif selected_page == "🎬 Recent Matches":
    st.subheader(f"🎬 10 Most Recent Matches — {selected_league}")
    events = get_recent_matches(league_code, limit=10)
    if not events:
        st.info("No recent matches found right now.")
    else:
        for ev in events:
            comp = (ev.get("competitions") or [{}])[0]
            comps = comp.get("competitors", [])
            if len(comps) < 2: continue
            h = next((c for c in comps if c.get("homeAway") == "home"), comps[0])
            a = next((c for c in comps if c.get("homeAway") == "away"), comps[1])
            hn, an = h.get("team", {}).get("displayName", "Home"), a.get("team", {}).get("displayName", "Away")
            hl, al = get_comp_team_logo(h), get_comp_team_logo(a)
            hs, as_ = h.get("score", "-"), a.get("score", "-")
            st_txt, _ = get_event_status(ev)
            ko_str = format_match_datetime(ev.get("date", ""), tz_name)
            with st.expander(f"{hn}  {hs} - {as_}  {an}   ({st_txt})"):
                render_match_center(league_code, ev.get("id"), hn, an, hs, as_, st_txt, ko_str, comp.get("venue", {}).get("fullName", ""), hl, al)

# ==============================================================================
# PAGE 5: LIVE / RECENT SCOREBOARD (WITH TEAM BADGES)
# ==============================================================================
elif selected_page == "📺 Scoreboard":
    st.subheader(f"📺 Scoreboard — {selected_league}")
    try:
        sb_events = fetch_json(f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/scoreboard").get("events", [])
        if not sb_events:
            st.info("No matches scheduled or live right now.")
        else:
            for ev in sb_events:
                comp = (ev.get("competitions") or [{}])[0]
                comps = comp.get("competitors", [])
                if len(comps) < 2: continue
                h = next((c for c in comps if c.get("homeAway") == "home"), comps[0])
                a = next((c for c in comps if c.get("homeAway") == "away"), comps[1])
                hn, an = h.get("team", {}).get("displayName", "Home"), a.get("team", {}).get("displayName", "Away")
                hl, al = get_comp_team_logo(h), get_comp_team_logo(a)
                hs, as_ = h.get("score", "-"), a.get("score", "-")
                st_txt, _ = get_event_status(ev)
                ko_str = format_match_datetime(ev.get("date", ""), tz_name)
                with st.expander(f"{hn}  {hs} - {as_}  {an}   ({st_txt})"):
                    render_match_center(league_code, ev.get("id"), hn, an, hs, as_, st_txt, ko_str, comp.get("venue", {}).get("fullName", ""), hl, al)
    except Exception as e:
        st.error(f"Could not load scoreboard: {e}")

# ==============================================================================
# PAGE 6: SUPER LIQUID SOCCER–STYLE 2D PHYSICS GAME
# ==============================================================================
elif selected_page == "🎮 Liquid Soccer Game":
    st.subheader("🎮 Liquid Soccer Arena")
    st.caption("**Controls:** Move with `WASD` or `Arrow Keys` • **Kick/Shoot** with `SPACE` • **Dash/Boost** with `SHIFT`")
    liquid_soccer_html = """
    <!DOCTYPE html>
    <html>
    <head>
      <style>
        body { margin:0; padding:12px; background:#090d16; color:#f8fafc; font-family:system-ui,sans-serif; text-align:center; }
        .hud { display:flex; justify-content:center; align-items:center; gap:24px; margin-bottom:10px; font-weight:900; font-size:1.1rem; }
        .score-badge { background:#1e293b; border:2px solid #38bdf8; padding:4px 16px; border-radius:999px; }
        canvas { border:4px solid #ffffff; border-radius:14px; box-shadow:0 12px 32px rgba(0,198,255,0.28); display:block; margin:0 auto; background:#15803d; }
        .msg { margin-top:10px; font-size:1.1rem; font-weight:800; color:#38bdf8; min-height:24px; }
        button { margin-top:6px; background:linear-gradient(90deg,#00c6ff,#0072ff); color:#fff; border:none; border-radius:8px; padding:8px 18px; font-weight:800; cursor:pointer; }
      </style>
    </head>
    <body>
      <div class="hud">
        <span style="color:#38bdf8;">YOU (Blue)</span>
        <span class="score-badge"><span id="pscore">0</span> - <span id="ascore">0</span></span>
        <span style="color:#f43f5e;">AI (Red)</span>
      </div>
      <canvas id="pitch" width="760" height="420"></canvas>
      <div class="msg" id="msg">Click inside the pitch, then move with WASD / Arrows + SPACE to shoot!</div>
      <button onclick="resetMatch()">🔄 Reset Match</button>
      <script>
        const c = document.getElementById('pitch');
        const ctx = c.getContext('2d');
        const W = c.width, H = c.height;
        const GOAL_H = 140, GOAL_TOP = (H - GOAL_H) / 2, GOAL_BOT = GOAL_TOP + GOAL_H;

        let pScore = 0, aScore = 0, keys = {}, bannerTimer = 0;
        const player = { x: 180, y: H/2, vx: 0, vy: 0, r: 18, color: '#00c6ff', boost: 100 };
        const ai     = { x: W - 180, y: H/2, vx: 0, vy: 0, r: 18, color: '#f43f5e' };
        const ball   = { x: W/2, y: H/2, vx: 0, vy: 0, r: 11 };

        window.addEventListener('keydown', e => {
          if (['ArrowUp','ArrowDown','ArrowLeft','ArrowRight','Space'].includes(e.code)) e.preventDefault();
          keys[e.code] = true;
          if (e.code === 'Space') tryKick(player, 11.5);
        });
        window.addEventListener('keyup', e => { keys[e.code] = false; });

        function resetPositions() {
          player.x = 180; player.y = H/2; player.vx = 0; player.vy = 0;
          ai.x = W - 180; ai.y = H/2; ai.vx = 0; ai.vy = 0;
          ball.x = W/2; ball.y = H/2; ball.vx = 0; ball.vy = 0;
        }
        function resetMatch() {
          pScore = 0; aScore = 0;
          document.getElementById('pscore').innerText = 0;
          document.getElementById('ascore').innerText = 0;
          document.getElementById('msg').innerText = 'Kickoff! First to 5 wins!';
          resetPositions();
        }
        function tryKick(ent, power) {
          const dx = ball.x - ent.x, dy = ball.y - ent.y;
          const dist = Math.hypot(dx, dy);
          if (dist < ent.r + ball.r + 22) {
            ball.vx = (dx / (dist || 1)) * power + ent.vx * 0.4;
            ball.vy = (dy / (dist || 1)) * power + ent.vy * 0.4;
          }
        }
        function resolveCollision(ent) {
          const dx = ball.x - ent.x, dy = ball.y - ent.y;
          const dist = Math.hypot(dx, dy);
          const minDist = ent.r + ball.r;
          if (dist < minDist && dist > 0) {
            const nx = dx / dist, ny = dy / dist;
            ball.x = ent.x + nx * minDist;
            ball.y = ent.y + ny * minDist;
            const speed = Math.hypot(ent.vx, ent.vy);
            ball.vx = nx * Math.max(4.5, speed * 1.45) + ent.vx * 0.3;
            ball.vy = ny * Math.max(4.5, speed * 1.45) + ent.vy * 0.3;
          }
        }
        function update() {
          // Player movement (liquid inertia)
          let ax = 0, ay = 0;
          if (keys['KeyW'] || keys['ArrowUp']) ay -= 1;
          if (keys['KeyS'] || keys['ArrowDown']) ay += 1;
          if (keys['KeyA'] || keys['ArrowLeft']) ax -= 1;
          if (keys['KeyD'] || keys['ArrowRight']) ax += 1;
          const boosting = (keys['ShiftLeft'] || keys['ShiftRight']) && player.boost > 5;
          const accel = boosting ? 0.95 : 0.55;
          if (boosting && (ax || ay)) player.boost -= 1.4;
          else player.boost = Math.min(100, player.boost + 0.6);

          player.vx = (player.vx + ax * accel) * 0.88;
          player.vy = (player.vy + ay * accel) * 0.88;
          player.x = Math.max(player.r, Math.min(W - player.r, player.x + player.vx));
          player.y = Math.max(player.r, Math.min(H - player.r, player.y + player.vy));

          // Smart AI chase + goal defense
          const targetX = ball.x > W * 0.25 ? ball.x + 12 : W - 110;
          const targetY = ball.y;
          const adx = targetX - ai.x, ady = targetY - ai.y;
          const adist = Math.hypot(adx, ady) || 1;
          ai.vx = (ai.vx + (adx / adist) * 0.42) * 0.87;
          ai.vy = (ai.vy + (ady / adist) * 0.42) * 0.87;
          ai.x = Math.max(ai.r, Math.min(W - ai.r, ai.x + ai.vx));
          ai.y = Math.max(ai.r, Math.min(H - ai.r, ai.y + ai.vy));
          if (Math.hypot(ball.x - ai.x, ball.y - ai.y) < ai.r + ball.r + 12 && ball.x < ai.x) {
            tryKick(ai, 8.5);
          }

          // Ball physics
          ball.x += ball.vx;
          ball.y += ball.vy;
          ball.vx *= 0.985;
          ball.vy *= 0.985;

          if (ball.y < ball.r) { ball.y = ball.r; ball.vy *= -0.82; }
          if (ball.y > H - ball.r) { ball.y = H - ball.r; ball.vy *= -0.82; }

          // Check Goals
          if (ball.x < 0 && ball.y > GOAL_TOP && ball.y < GOAL_BOT) {
            aScore++;
            document.getElementById('ascore').innerText = aScore;
            document.getElementById('msg').innerText = '😱 AI Scored!';
            bannerTimer = 60;
            resetPositions();
          } else if (ball.x > W && ball.y > GOAL_TOP && ball.y < GOAL_BOT) {
            pScore++;
            document.getElementById('pscore').innerText = pScore;
            document.getElementById('msg').innerText = '⚽ GOAL! What a strike!';
            bannerTimer = 60;
            resetPositions();
          } else {
            if (ball.x < ball.r) { ball.x = ball.r; ball.vx *= -0.82; }
            if (ball.x > W - ball.r) { ball.x = W - ball.r; ball.vx *= -0.82; }
          }

          resolveCollision(player);
          resolveCollision(ai);
          if (bannerTimer > 0) bannerTimer--;
        }
        function drawPitch() {
          // Striped grass
          for (let i = 0; i < 10; i++) {
            ctx.fillStyle = i % 2 === 0 ? '#16a34a' : '#15803d';
            ctx.fillRect(i * (W/10), 0, W/10, H);
          }
          ctx.strokeStyle = 'rgba(255,255,255,0.8)';
          ctx.lineWidth = 3;
          ctx.beginPath(); ctx.moveTo(W/2, 0); ctx.lineTo(W/2, H); ctx.stroke();
          ctx.beginPath(); ctx.arc(W/2, H/2, 58, 0, Math.PI*2); ctx.stroke();
          // Goals
          ctx.fillStyle = 'rgba(255,255,255,0.25)';
          ctx.fillRect(0, GOAL_TOP, 10, GOAL_H);
          ctx.fillRect(W-10, GOAL_TOP, 10, GOAL_H);
          // Boost bar
          ctx.fillStyle = 'rgba(0,0,0,0.45)';
          ctx.fillRect(14, H - 22, 110, 10);
          ctx.fillStyle = '#38bdf8';
          ctx.fillRect(14, H - 22, 1.1 * player.boost, 10);
        }
        function drawCircle(obj, stroke='#fff') {
          ctx.beginPath(); ctx.arc(obj.x, obj.y, obj.r, 0, Math.PI*2);
          ctx.fillStyle = obj.color; ctx.fill();
          ctx.lineWidth = 3; ctx.strokeStyle = stroke; ctx.stroke();
        }
        function loop() {
          update();
          drawPitch();
          drawCircle(player, '#e0f2fe');
          drawCircle(ai, '#ffe4e6');
          ctx.beginPath(); ctx.arc(ball.x, ball.y, ball.r, 0, Math.PI*2);
          ctx.fillStyle = '#ffffff'; ctx.fill();
          ctx.lineWidth = 2; ctx.strokeStyle = '#0f172a'; ctx.stroke();
          requestAnimationFrame(loop);
        }
        loop();
      </script>
    </body>
    </html>
    """
    components.html(liquid_soccer_html, height=520)

# --- FOOTER ---
st.divider()
st.markdown(
    "<div style='text-align:center; color:#94a3b8; font-size:0.88rem;'>"
    "World Soccer Hub • Made by <strong>Ritish</strong></div>",
    unsafe_allow_html=True,
)