import streamlit as st
import streamlit.components.v1 as components
import requests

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
    }
    .hero-banner h1 {
        margin: 0;
        color: #ffffff;
        font-size: 2rem;
    }
    .hero-banner p {
        margin: 4px 0 0 0;
        color: #d9f9f4;
        font-size: 0.95rem;
    }
    .match-card {
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(255, 255, 255, 0.12);
        border-radius: 12px;
        padding: 14px 18px;
        margin-bottom: 8px;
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
    .stat-box {
        background: rgba(0, 176, 155, 0.12);
        border-left: 3px solid #00d2ff;
        padding: 8px 12px;
        border-radius: 6px;
        margin: 4px 0;
    }
</style>
""", unsafe_allow_html=True)

# --- LEAGUES & CUPS ---
LEAGUES = {
    "Premier League (ENG)": "eng.1",
    "FA Cup (ENG)": "eng.fa",
    "EFL Cup / Carabao Cup (ENG)": "eng.league_cup",
    "LaLiga (ESP)": "esp.1",
    "Copa del Rey (ESP)": "esp.copa_del_rey",
    "Supercopa de España (ESP)": "esp.super_cup",
    "Serie A (ITA)": "ita.1",
    "Coppa Italia (ITA)": "ita.coppa_italia",
    "Bundesliga (GER)": "ger.1",
    "DFB-Pokal (GER)": "ger.dfb_pokal",
    "Ligue 1 (FRA)": "fra.1",
    "Coupe de France (FRA)": "fra.coupe_de_france",
    "Indian Super League (ISL)": "ind.1",
    "Champions League (UEFA)": "uefa.champions",
    "Europa League (UEFA)": "uefa.europa",
    "Conference League (UEFA)": "uefa.europa.conf",
    "UEFA Super Cup": "uefa.super_cup",
    "UEFA Nations League": "uefa.nations",
    "MLS (USA)": "usa.1",
    "Saudi Pro League": "ksa.1",
}

# --- CACHED API HELPERS ---
@st.cache_data(ttl=60)
def fetch_json(url):
    res = requests.get(url, timeout=10)
    res.raise_for_status()
    return res.json()

def get_match_summary(league_code, event_id):
    url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/summary?event={event_id}"
    try:
        return fetch_json(url)
    except Exception:
        return None

# --- SIDEBAR CONTROLS ---
with st.sidebar:
    st.markdown("## ⚽ League Selector")
    selected_league = st.selectbox("Choose competition:", list(LEAGUES.keys()))
    league_code = LEAGUES[selected_league]
    st.divider()
    if st.button("🔄 Refresh Live Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
    st.caption("Data powered by ESPN public endpoints. Live ratings & stats depend on match coverage.")

# --- HERO HEADER ---
st.markdown(f"""
<div class="hero-banner">
    <h1>⚽ World Soccer Hub</h1>
    <p>Currently viewing: <strong>{selected_league}</strong> • Live Scores, Match Stats, Team History & Standings</p>
</div>
""", unsafe_allow_html=True)

tab_matches, tab_teams, tab_standings, tab_game = st.tabs([
    "📺 Live Matches & Full Stats",
    "🛡️ Teams & Past Matches",
    "🏆 Standings",
    "🎮 Penalty Game"
])

# ==============================================================================
# TAB 1: LIVE MATCHES & FULL STATS (INCLUDING PASSES, EVENTS, LINEUPS)
# ==============================================================================
with tab_matches:
    scoreboard_url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/scoreboard"
    try:
        data = fetch_json(scoreboard_url)
        events = data.get("events", [])

        if not events:
            st.info(f"No matches scheduled right now for **{selected_league}**. Try another league in the sidebar!")
        else:
            for event in events:
                event_id = event["id"]
                comp = event["competitions"][0]
                status = event["status"]["type"]["shortDetail"]
                venue = comp.get("venue", {}).get("fullName", "")
                teams = comp["competitors"]
                home = next((t for t in teams if t["homeAway"] == "home"), teams[0])
                away = next((t for t in teams if t["homeAway"] == "away"), teams[1])

                h_name = home["team"]["displayName"]
                a_name = away["team"]["displayName"]
                h_logo = home["team"].get("logo", "")
                a_logo = away["team"].get("logo", "")
                h_score = home.get("score", "0")
                a_score = away.get("score", "0")

                # Match Card Header
                st.markdown('<div class="match-card">', unsafe_allow_html=True)
                c1, c2, c3, c4, c5 = st.columns([0.8, 2.7, 2.0, 2.7, 0.8])
                with c1:
                    if h_logo:
                        st.image(h_logo, width=48)
                with c2:
                    st.markdown(f"### {h_name}")
                with c3:
                    st.markdown(
                        f"<div class='score-pill'>{h_score} - {a_score}</div>"
                        f"<div style='text-align:center;'><span class='status-badge'>{status}</span></div>",
                        unsafe_allow_html=True,
                    )
                with c4:
                    st.markdown(f"<h3 style='text-align:right;'>{a_name}</h3>", unsafe_allow_html=True)
                with c5:
                    if a_logo:
                        st.image(a_logo, width=48)
                if venue:
                    st.caption(f"📍 {venue}")
                st.markdown('</div>', unsafe_allow_html=True)

                # Expandable Full Match Report (Stats, Passes, Events, Lineups)
                with st.expander(f"📊 Open full stats, passes & timeline: {h_name} vs {a_name}"):
                    summary = get_match_summary(league_code, event_id)
                    if not summary:
                        st.caption("Detailed match stats aren't available yet for this game.")
                    else:
                        # 1. Team Boxscore Stats (Possession, Shots, Passes, Fouls, Corners, Cards)
                        box_teams = summary.get("boxscore", {}).get("teams", [])
                        if len(box_teams) == 2:
                            st.markdown("#### 📈 Team Stats")
                            t1_stats = {s["label"]: s["displayValue"] for s in box_teams[0].get("statistics", [])}
                            t2_stats = {s["label"]: s["displayValue"] for s in box_teams[1].get("statistics", [])}
                            t1_name = box_teams[0]["team"]["displayName"]
                            t2_name = box_teams[1]["team"]["displayName"]

                            all_labels = list(dict.fromkeys(list(t1_stats.keys()) + list(t2_stats.keys())))
                            stat_rows = []
                            for label in all_labels:
                                stat_rows.append({
                                    t1_name: t1_stats.get(label, "-"),
                                    "Stat": label,
                                    t2_name: t2_stats.get(label, "-"),
                                })
                            if stat_rows:
                                st.dataframe(stat_rows, use_container_width=True, hide_index=True)
                        else:
                            # Fallback to basic scoreboard stats
                            h_s = {s["name"]: s["displayValue"] for s in home.get("statistics", [])}
                            a_s = {s["name"]: s["displayValue"] for s in away.get("statistics", [])}
                            if h_s or a_s:
                                st.write(f"**Possession:** {h_s.get('possessionPct', '-')}% vs {a_s.get('possessionPct', '-')}%")
                                st.write(f"**Shots:** {h_s.get('totalShots', '-')} vs {a_s.get('totalShots', '-')}")
                                st.write(f"**On Target:** {h_s.get('shotsOnTarget', '-')} vs {a_s.get('shotsOnTarget', '-')}")
                            else:
                                st.caption("Boxscore stats haven't been published for this match yet.")

                        # 2. Key Events / Goals / Cards
                        key_events = summary.get("keyEvents", [])
                        if key_events:
                            st.markdown("#### ⏱️ Key Events")
                            for ev in key_events:
                                clock = ev.get("clock", {}).get("displayValue", "")
                                text = ev.get("text", "")
                                if text:
                                    st.markdown(f"<div class='stat-box'><strong>{clock}</strong> — {text}</div>", unsafe_allow_html=True)

                        # 3. Lineups & Player Info (Note: ESPN public API doesn't publish 1–10 ratings)
                        rosters = summary.get("rosters", [])
                        if rosters:
                            st.markdown("#### 👥 Lineups")
                            rc1, rc2 = st.columns(2)
                            for idx, r in enumerate(rosters[:2]):
                                target_col = rc1 if idx == 0 else rc2
                                with target_col:
                                    st.markdown(f"**{r.get('team', {}).get('displayName', 'Team')}**")
                                    players = r.get("roster", [])
                                    for p in players[:11]:
                                        athlete = p.get("athlete", {}).get("displayName", "Unknown")
                                        jersey = p.get("jersey", "")
                                        pos = p.get("position", {}).get("abbreviation", "")
                                        st.caption(f"#{jersey} {athlete} ({pos})")
                            st.caption("ℹ️ Note: Official 1–10 player match ratings aren't included in ESPN's free public API, so goals, passes, stats, and lineups are shown instead.")
    except Exception as e:
        st.error(f"Could not load scores right now: {e}")

# ==============================================================================
# TAB 2: TEAMS & PAST MATCHES
# ==============================================================================
with tab_teams:
    st.subheader(f"🛡️ {selected_league} — Team Schedules & Past Matches")
    teams_url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/teams"
    try:
        t_data = fetch_json(teams_url)
        team_items = (
            t_data.get("sports", [{}])[0]
            .get("leagues", [{}])[0]
            .get("teams", [])
        )
        if not team_items:
            st.info("No team list available for this competition.")
        else:
            team_map = {item["team"]["displayName"]: item["team"]["id"] for item in team_items}
            chosen_team_name = st.selectbox("Select a team to view past matches & results:", sorted(team_map.keys()))
            team_id = team_map[chosen_team_name]

            sched_url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/teams/{team_id}/schedule"
            sched_data = fetch_json(sched_url)
            events = sched_data.get("events", [])

            if not events:
                st.info(f"No past or upcoming matches found for **{chosen_team_name}**.")
            else:
                past_rows = []
                for ev in reversed(events):
                    comp = ev["competitions"][0]
                    date_str = ev.get("date", "")[:10]
                    status_desc = ev["status"]["type"]["description"]
                    comps = comp["competitors"]
                    h = next((c for c in comps if c["homeAway"] == "home"), comps[0])
                    a = next((c for c in comps if c["homeAway"] == "away"), comps[1])
                    h_sc = h.get("score", {}).get("displayValue", "-") if isinstance(h.get("score"), dict) else h.get("score", "-")
                    a_sc = a.get("score", {}).get("displayValue", "-") if isinstance(a.get("score"), dict) else a.get("score", "-")

                    past_rows.append({
                        "Date": date_str,
                        "Home": h["team"]["displayName"],
                        "Score": f"{h_sc} - {a_sc}",
                        "Away": a["team"]["displayName"],
                        "Status": status_desc,
                    })
                st.dataframe(past_rows, use_container_width=True, hide_index=True)
    except Exception:
        st.info("Team schedule data isn't available for this cup/competition right now. Try a main league like Premier League, LaLiga, Serie A, Bundesliga, or ISL!")

# ==============================================================================
# TAB 3: STANDINGS
# ==============================================================================
with tab_standings:
    st.subheader(f"🏆 {selected_league} Standings")
    standings_url = f"https://site.web.api.espn.com/apis/v2/sports/soccer/{league_code}/standings"
    try:
        s_data = fetch_json(standings_url)
        children = s_data.get("children", [])
        if not children:
            st.info("Standings aren't available for this competition (knockout cups don't have a league table).")
        else:
            for group in children:
                st.markdown(f"**{group.get('name', 'League Table')}**")
                entries = group.get("standings", {}).get("entries", [])
                rows = []
                for entry in entries:
                    stats = {st_item["name"]: st_item["displayValue"] for st_item in entry.get("stats", [])}
                    rows.append({
                        "Pos": stats.get("rank", "-"),
                        "Team": entry["team"]["displayName"],
                        "GP": stats.get("gamesPlayed", "0"),
                        "W": stats.get("wins", "0"),
                        "D": stats.get("ties", "0"),
                        "L": stats.get("losses", "0"),
                        "GD": stats.get("pointDifferential", "0"),
                        "Pts": stats.get("points", "0"),
                    })
                if rows:
                    st.dataframe(rows, use_container_width=True, hide_index=True)
    except Exception:
        st.info("Standings aren't available for this competition right now.")

# ==============================================================================
# TAB 4: PLAYABLE PENALTY SHOOTOUT GAME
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