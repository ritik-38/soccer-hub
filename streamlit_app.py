import streamlit as st
import streamlit.components.v1 as components
import requests
from datetime import datetime
from zoneinfo import ZoneInfo

st.set_page_config(page_title="World Soccer Hub", page_icon="⚽", layout="wide")

# --- CUSTOM STYLING ---
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(180deg, #0b132b 0%, #111d3a 100%);
        color: #f0f4f8;
    }
    .hero-banner {
        background: linear-gradient(90deg, #00b09b 0%, #0f3443 100%);
        padding: 18px 24px;
        border-radius: 14px;
        margin-bottom: 18px;
        border: 1px solid rgba(255,255,255,0.15);
        display: flex;
        align-items: center;
        gap: 18px;
    }
    .hero-logo {
        width: 64px;
        height: 64px;
        object-fit: contain;
        background: rgba(255,255,255,0.92);
        border-radius: 12px;
        padding: 6px;
    }
    .hero-banner h1 { margin: 0; color: #ffffff; font-size: 2rem; }
    .hero-banner p { margin: 4px 0 0 0; color: #d9f9f4; font-size: 0.95rem; }
    .match-card {
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(255, 255, 255, 0.12);
        border-radius: 12px;
        padding: 14px 18px;
        margin-bottom: 10px;
    }
    .score-pill {
        background: #1c2541;
        border: 1px solid #00d2ff;
        color: #ffffff;
        padding: 6px 14px;
        border-radius: 10px;
        font-size: 1.5rem;
        font-weight: 800;
        text-align: center;
    }
    .status-badge {
        display: inline-block;
        background: #00b09b;
        color: #0b132b;
        font-weight: 700;
        padding: 2px 10px;
        border-radius: 999px;
        font-size: 0.78rem;
        margin-top: 6px;
    }
    .datetime-line {
        text-align: center;
        color: #a5f3fc;
        font-size: 0.85rem;
        margin-bottom: 8px;
        font-weight: 600;
    }
    .stat-box {
        background: rgba(0, 176, 155, 0.12);
        border-left: 3px solid #00d2ff;
        padding: 8px 12px;
        border-radius: 6px;
        margin: 4px 0;
    }
    .rating-high {
        background: #00b09b; color: #0b132b; font-weight: 800;
        padding: 2px 8px; border-radius: 6px; font-size: 0.85rem;
    }
    .rating-mid {
        background: #f59e0b; color: #0b132b; font-weight: 800;
        padding: 2px 8px; border-radius: 6px; font-size: 0.85rem;
    }
    .rating-low {
        background: #ef4444; color: #ffffff; font-weight: 800;
        padding: 2px 8px; border-radius: 6px; font-size: 0.85rem;
    }
</style>
""", unsafe_allow_html=True)

# --- WORLDWIDE LEAGUES & CUPS (ESPN SLUGS) ---
LEAGUES = {
    "Premier League (ENG)": "eng.1",
    "EFL Championship (ENG)": "eng.2",
    "FA Cup (ENG)": "eng.fa",
    "EFL Cup / Carabao Cup (ENG)": "eng.league_cup",
    "FA Community Shield (ENG)": "eng.charity",
    "LaLiga (ESP)": "esp.1",
    "LaLiga 2 (ESP)": "esp.2",
    "Copa del Rey (ESP)": "esp.copa_del_rey",
    "Supercopa de España (ESP)": "esp.super_cup",
    "Serie A (ITA)": "ita.1",
    "Serie B (ITA)": "ita.2",
    "Coppa Italia (ITA)": "ita.coppa_italia",
    "Supercoppa Italiana (ITA)": "ita.super_cup",
    "Bundesliga (GER)": "ger.1",
    "2. Bundesliga (GER)": "ger.2",
    "DFB-Pokal (GER)": "ger.dfb_pokal",
    "DFL-Supercup (GER)": "ger.super_cup",
    "Ligue 1 (FRA)": "fra.1",
    "Ligue 2 (FRA)": "fra.2",
    "Coupe de France (FRA)": "fra.coupe_de_france",
    "Trophée des Champions (FRA)": "fra.super_cup",
    "Eredivisie (NED)": "ned.1",
    "Primeira Liga (POR)": "por.1",
    "Scottish Premiership (SCO)": "sco.1",
    "Belgian Pro League (BEL)": "bel.1",
    "Süper Lig (TUR)": "tur.1",
    "UEFA Champions League": "uefa.champions",
    "UEFA Europa League": "uefa.europa",
    "UEFA Conference League": "uefa.europa.conf",
    "UEFA Super Cup": "uefa.super_cup",
    "UEFA Nations League": "uefa.nations",
    "MLS (USA)": "usa.1",
    "U.S. Open Cup (USA)": "usa.open",
    "Liga MX (MEX)": "mex.1",
    "Brasileirão Série A (BRA)": "bra.1",
    "Argentine Primera División (ARG)": "arg.1",
    "Copa Libertadores (CONMEBOL)": "conmebol.libertadores",
    "Copa Sudamericana (CONMEBOL)": "conmebol.sudamericana",
    "Indian Super League (ISL)": "ind.1",
    "Saudi Pro League (KSA)": "ksa.1",
    "J1 League (JPN)": "jpn.1",
    "A-League Men (AUS)": "aus.1",
    "FIFA World Cup": "fifa.world",
    "FIFA Club World Cup": "fifa.cwc",
    "International Friendlies": "fifa.friendly",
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

# --- CACHED API HELPERS ---
@st.cache_data(ttl=120)
def fetch_json(url):
    res = requests.get(url, timeout=10)
    res.raise_for_status()
    return res.json()

@st.cache_data(ttl=3600)
def get_league_logo(league_code):
    """Fetches the official league symbol/logo from ESPN's scoreboard endpoint."""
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
    """Converts ESPN UTC ISO string into a readable local date & time."""
    if not iso_date_str:
        return "Date/Time TBD"
    try:
        dt_utc = datetime.fromisoformat(iso_date_str.replace("Z", "+00:00"))
        dt_local = dt_utc.astimezone(ZoneInfo(tz_name))
        return dt_local.strftime("%a, %b %d, %Y • %I:%M %p %Z")
    except Exception:
        return iso_date_str[:10]

def get_event_status(ev):
    """
    Safely extracts (shortDetail, state) from either ev['status']
    or ev['competitions'][0]['status'] so KeyError never happens.
    """
    comp = (ev.get("competitions") or [{}])[0]
    status_obj = ev.get("status") or comp.get("status") or {}
    type_obj = status_obj.get("type") or {}
    short_detail = type_obj.get("shortDetail") or type_obj.get("description") or "Scheduled"
    state = type_obj.get("state") or ""
    return short_detail, state

def get_team_season_events(league_code, team_id):
    """Fetches past and upcoming events for a team in the given competition."""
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

def get_match_summary(league_code, event_id):
    url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/summary?event={event_id}"
    try:
        return fetch_json(url)
    except Exception:
        return None

def parse_player_rating(player, did_win=False, did_draw=False):
    """Estimate a 1.0–10.0 match rating from ESPN's available boxscore stats."""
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

    rating += goals * 1.1
    rating += assists * 0.7
    rating += shots_on * 0.2
    rating += saves * 0.25
    rating -= yellows * 0.4
    rating -= reds * 1.5
    rating -= fouls * 0.08

    rating = max(3.0, min(10.0, rating))
    return round(rating, 1), stats_map

def rating_badge_html(val):
    cls = "rating-high" if val >= 7.5 else ("rating-mid" if val >= 6.3 else "rating-low")
    return f"<span class='{cls}'>{val:.1f}</span>"

def render_match_center(league_code, event_id, home_name, away_name, home_score, away_score, status_text, kickoff_str="", venue=""):
    """Reusable full Match Center showing Date/Time, Stats, Key Events, Starting XI, Subs & Ratings."""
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

    # 1. Team Boxscore Stats
    box_teams = summary.get("boxscore", {}).get("teams", [])
    if len(box_teams) == 2:
        st.markdown("#### 📈 Team Match Stats")
        t1_stats = {s["label"]: s["displayValue"] for s in box_teams[0].get("statistics", [])}
        t2_stats = {s["label"]: s["displayValue"] for s in box_teams[1].get("statistics", [])}
        t1_name = box_teams[0]["team"]["displayName"]
        t2_name = box_teams[1]["team"]["displayName"]
        all_labels = list(dict.fromkeys(list(t1_stats.keys()) + list(t2_stats.keys())))
        rows = [
            {t1_name: t1_stats.get(lbl, "-"), "Stat": lbl, t2_name: t2_stats.get(lbl, "-")}
            for lbl in all_labels
        ]
        if rows:
            st.dataframe(rows, use_container_width=True, hide_index=True)

    # 2. Key Events Timeline (Goals, Cards, Subs)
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
        st.caption("ℹ️ ESPN's free public API doesn't include official 1–10 ratings, so these ratings are automatically estimated from each player's match stats (goals, assists, shots, saves, cards, fouls & result).")

        try:
            hs_int = int(home_score)
            as_int = int(away_score)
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
                    extra_str = " ".join(extras)
                    st.markdown(
                        f"{rating_badge_html(rating)} **#{jersey} {athlete}** ({pos}){subbed_out} {extra_str}",
                        unsafe_allow_html=True,
                    )

                if subs:
                    st.markdown("**Substitutes**")
                    for p in subs:
                        athlete = p.get("athlete", {}).get("displayName", "Unknown")
                        jersey = p.get("jersey", "")
                        pos = p.get("position", {}).get("abbreviation", "")
                        subbed_in = p.get("subbedIn", False)
                        sub_tag = " 🔺 (Played)" if subbed_in else " (Unused)"
                        if subbed_in:
                            rating, sm = parse_player_rating(p, did_win, did_draw)
                            st.markdown(
                                f"{rating_badge_html(rating)} #{jersey} {athlete} ({pos}){sub_tag}",
                                unsafe_allow_html=True,
                            )
                        else:
                            st.caption(f"— #{jersey} {athlete} ({pos}){sub_tag}")
    else:
        st.info("Lineups & player stats aren't published yet for this match.")

# --- SIDEBAR CONTROLS ---
with st.sidebar:
    st.markdown("## ⚽ Controls")
    selected_league = st.selectbox("Primary League / Cup:", list(LEAGUES.keys()))
    league_code = LEAGUES[selected_league]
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
st.markdown(f"""
<div class="hero-banner">
    {logo_html}
    <div>
        <h1>World Soccer Hub</h1>
        <p>Viewing: <strong>{selected_league}</strong> • Times in <strong>{selected_tz_label}</strong></p>
    </div>
</div>
""", unsafe_allow_html=True)

tab_standings_team, tab_matches, tab_game = st.tabs([
    "🏆 Standings & Team Matches",
    "📺 Live / Recent Scoreboard",
    "🎮 Penalty Game"
])

# ==============================================================================
# TAB 1: STANDINGS FIRST -> CLICK A TEAM -> PAST SEASON MATCHES -> MATCH CENTER
# ==============================================================================
with tab_standings_team:
    st.subheader(f"🏆 {selected_league} Standings")

    team_map = {}
    standings_url = f"https://site.web.api.espn.com/apis/v2/sports/soccer/{league_code}/standings"
    try:
        s_data = fetch_json(standings_url)
        children = s_data.get("children", [])
        if not children:
            st.info("Standings aren't available for this competition (knockout cups don't have a league table). Use the team selector below!")
        else:
            for group in children:
                st.markdown(f"**{group.get('name', 'League Table')}**")
                entries = group.get("standings", {}).get("entries", [])
                rows = []
                for entry in entries:
                    t_name = entry["team"]["displayName"]
                    t_id = entry["team"]["id"]
                    team_map[t_name] = t_id
                    stats = {st_item["name"]: st_item["displayValue"] for st_item in entry.get("stats", [])}
                    stats_num = {st_item["name"]: st_item.get("value", 0) for st_item in entry.get("stats", [])}
                    rank_val = stats_num.get("rank", 999)
                    pts_val = stats_num.get("points", 0)
                    gd_val = stats_num.get("pointDifferential", 0)
                    rows.append({
                        "_sort_rank": rank_val,
                        "_sort_pts": pts_val,
                        "_sort_gd": gd_val,
                        "Pos": int(rank_val) if rank_val != 999 else stats.get("rank", "-"),
                        "Team": t_name,
                        "GP": stats.get("gamesPlayed", "0"),
                        "W": stats.get("wins", "0"),
                        "D": stats.get("ties", "0"),
                        "L": stats.get("losses", "0"),
                        "GD": stats.get("pointDifferential", "0"),
                        "Pts": stats.get("points", "0"),
                    })
                # Sort properly: by rank ascending (or points descending, GD descending)
                rows.sort(key=lambda r: (r["_sort_rank"], -r["_sort_pts"], -r["_sort_gd"]))
                display_rows = [
                    {k: v for k, v in r.items() if not k.startswith("_sort_")}
                    for r in rows
                ]
                if display_rows:
                    st.dataframe(display_rows, use_container_width=True, hide_index=True)
    except Exception:
        st.info("Standings aren't available for this competition right now.")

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
        st.info("Pick a main league (like LaLiga, Premier League, Serie A, Bundesliga, or ISL) in the sidebar to browse teams.")
    else:
        col_a, col_b = st.columns(2)
        with col_a:
            chosen_team = st.selectbox("1️⃣ Choose a Team:", list(team_map.keys()))
        with col_b:
            chosen_comp_name = st.selectbox(
                "2️⃣ Choose Competition to Inspect:",
                list(LEAGUES.keys()),
                index=list(LEAGUES.keys()).index(selected_league),
            )
        team_id = team_map[chosen_team]
        comp_code = LEAGUES[chosen_comp_name]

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
                match_options[label] = (
                    ev_id, h_name, a_name, h_sc, a_sc, status_desc, kickoff_str, venue_name
                )

            if match_options:
                selected_label = st.selectbox(
                    f"3️⃣ Pick a Match ({len(match_options)} found this season):",
                    list(match_options.keys())
                )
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
            st.info(f"No matches scheduled right now for **{selected_league}**. Use the **Standings & Team Matches** tab to see all past matches this season!")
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