import streamlit as st
import streamlit.components.v1 as components
import requests

st.set_page_config(page_title="Soccer Hub", page_icon="⚽", layout="wide")
st.title("⚽ World Soccer Hub")

# Add any league or cup code ESPN supports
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

selected_league = st.selectbox("Choose a league or competition:", list(LEAGUES.keys()))
league_code = LEAGUES[selected_league]

tab_matches, tab_standings, tab_game = st.tabs(["📺 Live Matches & Stats", "🏆 Standings", "🎮 Soccer Game"])

# --- TAB 1: LIVE MATCHES & STATS ---
with tab_matches:
    if st.button("Refresh Scores"):
        st.rerun()

    url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league_code}/scoreboard"
    try:
        res = requests.get(url, timeout=10)
        data = res.json()
        events = data.get("events", [])

        if not events:
            st.info(f"No matches scheduled right now for {selected_league}.")
        else:
            for event in events:
                comp = event["competitions"][0]
                status = event["status"]["type"]["shortDetail"]
                teams = comp["competitors"]
                home = next((t for t in teams if t["homeAway"] == "home"), teams[0])
                away = next((t for t in teams if t["homeAway"] == "away"), teams[1])

                home_name = home["team"]["displayName"]
                away_name = away["team"]["displayName"]
                home_score = home.get("score", "0")
                away_score = away.get("score", "0")

                col1, col2, col3 = st.columns([3, 2, 3])
                with col1:
                    st.markdown(f"### {home_name}")
                with col2:
                    st.markdown(
                        f"<div style='text-align:center'><h2>{home_score} - {away_score}</h2><p>{status}</p></div>",
                        unsafe_allow_html=True,
                    )
                with col3:
                    st.markdown(f"### {away_name}")

                # Expandable Match Stats
                with st.expander(f"See Stats: {home_name} vs {away_name}"):
                    h_stats = {s["name"]: s["displayValue"] for s in home.get("statistics", [])}
                    a_stats = {s["name"]: s["displayValue"] for s in away.get("statistics", [])}
                    if h_stats or a_stats:
                        st.write(f"**Possession:** {h_stats.get('possessionPct', '-')}% vs {a_stats.get('possessionPct', '-')}%")
                        st.write(f"**Total Shots:** {h_stats.get('totalShots', '-')} vs {a_stats.get('totalShots', '-')}")
                        st.write(f"**Shots on Target:** {h_stats.get('shotsOnTarget', '-')} vs {a_stats.get('shotsOnTarget', '-')}")
                        st.write(f"**Fouls:** {h_stats.get('foulsCommitted', '-')} vs {a_stats.get('foulsCommitted', '-')}")
                    else:
                        st.caption("Detailed stats aren't available for this match yet.")
                st.divider()

    except Exception as e:
        st.error(f"Could not load scores right now: {e}")

# --- TAB 2: STANDINGS ---
with tab_standings:
    st.subheader(f"{selected_league} Standings")
    standings_url = f"https://site.web.api.espn.com/apis/v2/sports/soccer/{league_code}/standings"
    try:
        s_res = requests.get(standings_url, timeout=10)
        s_data = s_res.json()
        children = s_data.get("children", [])
        if not children:
            st.info("Standings aren't available for this competition (knockout cups don't have a league table).")
        else:
            for group in children:
                st.markdown(f"**{group.get('name', 'Table')}**")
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
    except Exception as e:
        st.info("Standings aren't available for this competition right now.")

# --- TAB 3: PLAYABLE SOCCER GAME ---
with tab_game:
    st.subheader("Penalty Shootout")
    st.write("Click where you want to shoot on the goal! Can you beat the keeper?")

    game_html = """
    <div style="text-align:center; font-family: sans-serif; color: white;">
      <canvas id="pitch" width="600" height="360" style="background:#1b5e20; border:4px solid white; border-radius:10px; cursor:crosshair;"></canvas>
      <div style="margin-top:10px; font-size:20px; color:#222;">
        Goals: <span id="goals">0</span> | Saves: <span id="saves">0</span>
        <button onclick="resetBall()" style="margin-left:15px; padding:6px 14px; font-size:14px; cursor:pointer;">Next Shot</button>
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