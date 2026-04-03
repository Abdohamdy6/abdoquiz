<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<meta name="referrer" content="no-referrer">
<title>Hamdy Quiz</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>🧠</text></svg>">
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@300;400;600;700;900&family=Tajawal:wght@300;400;500;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/chessground@8.3.1/assets/chessground.base.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/chessground@8.3.1/assets/chessground.brown.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/chessground@8.3.1/assets/chessground.cburnett.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/chess.js/0.10.3/chess.min.js"></script>
<link href="https://cdn.jsdelivr.net/npm/maplibre-gl@4.7.1/dist/maplibre-gl.css" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/maplibre-gl@4.7.1/dist/maplibre-gl.js"></script>
<style>
:root {
  --bg: #0a0a0f; --surface: #12121a; --surface2: #1a1a26; --border: #2a2a3e;
  --accent: #6c63ff; --accent2: #ff6b9d; --accent3: #00d4aa; --gold: #ffd700;
  --text: #e8e8f0; --text-dim: #7a7a9a; --team1: #4f8ef7; --team2: #f7614f;
  --card-yellow: #f59e0b; --card-red: #ef4444; --hole: #8b5cf6;
}
* { margin:0; padding:0; box-sizing:border-box; }
body { font-family:'Cairo',sans-serif; background:var(--bg); color:var(--text); min-height:100vh; overflow-x:hidden; }
#bg-canvas { position:fixed; inset:0; z-index:0; pointer-events:none; }

.page { display:none !important; position:relative; z-index:1; }
.page.active { display:block !important; }
#auth-page.active, #setup-page.active, #end-page.active { display:flex !important; flex-direction:column; align-items:center; }

.user-header-controls { position: absolute; top: 20px; left: 20px; z-index: 10; display: flex; align-items: center; gap: 10px; }
.user-header-controls span { color: var(--text-dim); font-weight: bold; font-size: 14px; }
.user-header-controls button { background: transparent; border: 1px solid var(--accent2); color: var(--accent2); padding: 5px 15px; border-radius: 8px; cursor: pointer; font-family: 'Cairo'; font-weight: bold; font-size: 13px; transition: all 0.2s; }
.user-header-controls button:hover { background: rgba(255, 107, 157, 0.1); }

#auth-page { min-height:100vh; padding:40px 20px; justify-content: center; }
.auth-card { background:var(--surface); border:1px solid var(--border); border-radius:20px; padding:40px; width:100%; max-width:400px; text-align:center; }
.auth-switch { margin-top: 15px; color: var(--text-dim); font-size: 14px; cursor: pointer; transition: color .3s; }
.auth-switch:hover { color: var(--accent); }

#setup-page { min-height:100vh; padding:40px 20px; }
.logo { text-align:center; margin-bottom:50px; position:relative; }
.logo h1 {
  font-family:'Tajawal',sans-serif; font-size:72px; font-weight:900; letter-spacing:-2px; line-height:1;
  background: linear-gradient(110deg, var(--accent) 0%, var(--accent2) 25%, var(--gold) 45%, #fff8c0 50%, var(--gold) 55%, var(--accent2) 75%, var(--accent) 100%);
  background-size: 250% auto;
  -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;
  animation: logo-shimmer 3.5s linear infinite;
  filter: drop-shadow(0 0 28px rgba(108,99,255,.45));
}
@keyframes logo-shimmer {
  0%   { background-position: 200% center; }
  100% { background-position: -50% center; }
}
.logo::after {
  content:''; position:absolute; top:40%; left:50%; transform:translate(-50%,-50%);
  width:340px; height:80px; pointer-events:none;
  background: radial-gradient(ellipse, rgba(108,99,255,.18) 0%, transparent 70%);
  animation: logo-glow 2.8s ease-in-out infinite;
}
@keyframes logo-glow { 0%,100%{opacity:.5;transform:translate(-50%,-50%) scale(1);} 50%{opacity:1;transform:translate(-50%,-50%) scale(1.2);} }
.logo p { color:var(--text-dim); font-size:16px; margin-top:8px; letter-spacing:4px; text-transform:uppercase; position:relative; }
.teams-setup { display:grid; grid-template-columns:1fr 1fr; gap:24px; width:100%; max-width:900px; margin-bottom:40px; }
.team-card { background:var(--surface); border:1px solid var(--border); border-radius:20px; padding:28px; }
.team-card.team1 { border-top:3px solid var(--team1); }
.team-card.team2 { border-top:3px solid var(--team2); }
.team-card h3 { font-size:18px; font-weight:700; margin-bottom:16px; display:flex; align-items:center; gap:8px; }
.team1 h3 { color:var(--team1); } .team2 h3 { color:var(--team2); }
.team-dot { width:10px; height:10px; border-radius:50%; }
.team1 .team-dot { background:var(--team1); } .team2 .team-dot { background:var(--team2); }
.input-field { width:100%; background:var(--surface2); border:1px solid var(--border); border-radius:12px; padding:12px 16px;
  color:var(--text); font-family:'Cairo',sans-serif; font-size:15px; outline:none; transition:border-color .3s,box-shadow .3s; margin-bottom:12px; }
.input-field:focus { border-color:var(--accent); box-shadow:0 0 0 3px rgba(108,99,255,.15); }
.players-section { margin-top:8px; }
.players-section label { font-size:13px; color:var(--text-dim); display:block; margin-bottom:8px; }
.player-input-row { display:flex; gap:8px; margin-bottom:8px; align-items:center; }
.player-input-row .input-field { margin-bottom:0; flex:1; }
.player-num { width:28px; height:28px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:12px; font-weight:700; flex-shrink:0; }
.team1 .player-num { background:rgba(79,142,247,.2); color:var(--team1); }
.team2 .player-num { background:rgba(247,97,79,.2); color:var(--team2); }
.btn-add-player { width:100%; padding:10px; border:1px dashed var(--border); border-radius:10px; background:transparent; color:var(--text-dim);
  cursor:pointer; font-family:'Cairo',sans-serif; font-size:14px; transition:all .2s; margin-top:4px; display:flex; align-items:center; justify-content:center; gap:6px; }
.btn-add-player:hover { border-color:var(--accent); color:var(--accent); background:rgba(108,99,255,.05); }
.btn-remove-player { width:28px; height:28px; border-radius:50%; background:rgba(255,107,157,.1); border:none; color:var(--accent2);
  cursor:pointer; font-size:16px; display:flex; align-items:center; justify-content:center; flex-shrink:0; transition:background .2s; }
.btn-remove-player:hover { background:rgba(255,107,157,.25); }

#categories-page { min-height:100vh; padding:40px 20px; max-width:1100px; margin:0 auto; }
.page-header { text-align:center; margin-bottom:40px; }
.page-header h2 { font-size:36px; font-weight:900; background:linear-gradient(135deg,var(--accent),var(--accent2)); -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text; }
.page-header p { color:var(--text-dim); margin-top:8px; font-size:15px; }
.selected-count { display:inline-block; background:var(--surface2); border:1px solid var(--border); border-radius:20px; padding:6px 20px; font-size:14px; margin-top:12px; }
.selected-count span { color:var(--accent); font-weight:700; font-size:18px; }
.sticky-pip { display:inline-block; width:10px; height:10px; border-radius:50%; background:var(--border); border:1px solid rgba(255,255,255,.1); transition:all .25s; }
.sticky-pip.filled { background:var(--accent); border-color:var(--accent); box-shadow:0 0 6px rgba(108,99,255,.6); }
.group-section { margin-bottom:32px; }
.group-title { font-size:14px; font-weight:700; color:var(--text-dim); letter-spacing:3px; text-transform:uppercase; margin-bottom:14px; padding-right:12px; border-right:3px solid var(--accent); }
.categories-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(180px,1fr)); gap:12px; }
.cat-card { background:var(--surface); border:2px solid var(--border); border-radius:16px; padding:18px 14px; cursor:pointer; transition:all .25s; text-align:center; position:relative; }
.cat-card:hover { border-color:var(--accent); transform:translateY(-2px); box-shadow:0 8px 24px rgba(108,99,255,.2); }
.cat-card.selected { border-color:var(--accent); background:rgba(108,99,255,.1); box-shadow:0 0 0 1px var(--accent),0 8px 24px rgba(108,99,255,.2); }
.cat-card.selected::after { content:'✓'; position:absolute; top:8px; left:8px; width:22px; height:22px; background:var(--accent); border-radius:50%; font-size:12px; display:flex; align-items:center; justify-content:center; color:white; font-weight:700; }
.cat-card.no-games { opacity:.4; cursor:not-allowed; }
.cat-name { font-size:15px; font-weight:700; margin-bottom:8px; }
.cat-games-left { font-size:12px; color:var(--text-dim); }
.cat-games-left.good { color:var(--accent3); } .cat-games-left.warn { color:var(--gold); } .cat-games-left.bad { color:var(--accent2); }

.btn-primary { background:linear-gradient(135deg,var(--accent),#8b83ff); color:white; border:none; border-radius:14px; padding:16px 40px;
  font-family:'Cairo',sans-serif; font-size:17px; font-weight:700; cursor:pointer; transition:all .3s; box-shadow:0 4px 20px rgba(108,99,255,.4); display:block; margin:0 auto; width: 100%; max-width: 300px; }
.btn-primary:hover:not(:disabled) { transform:translateY(-2px); box-shadow:0 8px 30px rgba(108,99,255,.5); }
.btn-primary:disabled { opacity:.4; cursor:not-allowed; transform:none; }
.btn-back { background:var(--surface2); border:1px solid var(--border); color:var(--text-dim); border-radius:10px; padding:10px 20px;
  font-family:'Cairo',sans-serif; font-size:14px; cursor:pointer; transition:all .2s; margin-bottom:24px; display:inline-flex; align-items:center; gap:6px; }
.btn-back:hover { border-color:var(--accent); color:var(--text); }

#game-page { min-height:100vh; padding:12px; }
.btn-end-game { background:rgba(239,68,68,.1); border:1px solid rgba(239,68,68,.4); color:var(--card-red); padding:8px 16px; border-radius:10px; font-family:'Cairo',sans-serif; font-size:13px; font-weight:bold; cursor:pointer; transition:all .2s; margin-bottom: 12px; display: flex; align-items: center; gap: 6px; margin-right: auto; }
.btn-end-game:hover { background:rgba(239,68,68,.2); }

/* ===== GAME HEADER — STADIUM REDESIGN ===== */
.game-header {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: stretch;
  margin-bottom: 16px;
  border-radius: 20px;
  border: 1px solid var(--border);
  overflow: hidden;
  box-shadow: 0 8px 32px rgba(0,0,0,.5);
  background: var(--surface);
  min-height: 88px;
  padding: 0;
  transition: border-color .4s, box-shadow .4s;
  position: relative;
}
.game-header.turn-t1 { border-color: rgba(79,142,247,.45); box-shadow: 0 0 24px rgba(79,142,247,.12), 0 8px 32px rgba(0,0,0,.5); }
.game-header.turn-t2 { border-color: rgba(247,97,79,.45);  box-shadow: 0 0 24px rgba(247,97,79,.12),  0 8px 32px rgba(0,0,0,.5); }

.gh-team { display:flex; flex-direction:column; align-items:center; justify-content:center; padding:12px 20px; gap:4px; position:relative; overflow:hidden; }
.gh-team::before { content:''; position:absolute; inset:0; opacity:.07; transition:opacity .4s; pointer-events:none; }
.gh-team.active-turn::before { opacity:.16; }
.gh-team.t1::before { background: linear-gradient(135deg, var(--team1), transparent); }
.gh-team.t2::before { background: linear-gradient(225deg, var(--team2), transparent); }
.gh-team-name { font-size:11px; font-weight:700; letter-spacing:2px; text-transform:uppercase; position:relative; }
.gh-team.t1 .gh-team-name { color:var(--team1); }
.gh-team.t2 .gh-team-name { color:var(--team2); }
.gh-score-row { display:flex; align-items:center; gap:10px; position:relative; }
.gh-score { font-family:'Tajawal',sans-serif; font-size:46px; font-weight:900; line-height:1; display:inline-block; }
.gh-team.t1 .gh-score { color:var(--team1); text-shadow: 0 0 20px rgba(79,142,247,.3); }
.gh-team.t2 .gh-score { color:var(--team2); text-shadow: 0 0 20px rgba(247,97,79,.3); }
.gh-adj { display:flex; flex-direction:column; gap:4px; }
.gh-adj-btn { width:20px; height:20px; border-radius:5px; border:1px solid; cursor:pointer; font-size:12px; font-weight:700; display:flex; align-items:center; justify-content:center; background:transparent; transition:all .15s; }
.gh-adj-btn.plus { border-color:var(--accent3); color:var(--accent3); }
.gh-adj-btn.plus:hover { background:rgba(0,212,170,.15); }
.gh-adj-btn.minus { border-color:var(--accent2); color:var(--accent2); }
.gh-adj-btn.minus:hover { background:rgba(255,107,157,.15); }

.gh-center { display:flex; flex-direction:column; align-items:center; justify-content:center; padding:10px 22px; gap:6px; border-right:1px solid var(--border); border-left:1px solid var(--border); min-width:130px; background: linear-gradient(180deg, var(--surface2), var(--surface)); }
.gh-logo { font-family:'Tajawal',sans-serif; font-size:15px; font-weight:900; background:linear-gradient(135deg,var(--accent),var(--accent2)); -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text; letter-spacing:-.5px; }
.gh-vs-dot { width:4px; height:4px; border-radius:50%; background:var(--border); }
.gh-turn-pill { font-size:10px; padding:4px 12px; border-radius:20px; font-weight:700; display:inline-block; text-align:center; transition:all .35s; white-space:nowrap; }
.gh-turn-pill.t1 { background:rgba(79,142,247,.15); color:var(--team1); border:1px solid rgba(79,142,247,.4); }
.gh-turn-pill.t2 { background:rgba(247,97,79,.15);  color:var(--team2); border:1px solid rgba(247,97,79,.4); }

/* keep legacy IDs working */
.score-display { display:flex; align-items:center; gap:16px; }
.team-score-box { text-align:center; min-width:130px; }
.team-score-box .team-name { font-size:12px; font-weight:600; margin-bottom:2px; }
.team-score-box .score-row { display:flex; align-items:center; justify-content:center; gap:6px; }
.score-val { font-size:30px; font-weight:900; line-height:1; display:inline-block; }
.team1-color { color:var(--team1); } .team2-color { color:var(--team2); }
.score-adj-btn { width:24px; height:24px; border-radius:6px; border:1px solid; cursor:pointer; font-size:14px; font-weight:700; display:flex; align-items:center; justify-content:center; background:transparent; transition:all .15s; }
.score-adj-btn.plus { border-color:var(--accent3); color:var(--accent3); }
.score-adj-btn.plus:hover { background:rgba(0,212,170,.15); }
.score-adj-btn.minus { border-color:var(--accent2); color:var(--accent2); }
.score-adj-btn.minus:hover { background:rgba(255,107,157,.15); }
.score-divider { font-size:24px; color:var(--border); font-weight:300; }
.game-title-small { font-size:22px; font-weight:900; background:linear-gradient(135deg,var(--accent),var(--accent2)); -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text; }
.turn-indicator { font-size:12px; padding:4px 12px; border-radius:20px; font-weight:700; display:inline-block; }
.turn-indicator.t1 { background:rgba(79,142,247,.15); color:var(--team1); border:1px solid rgba(79,142,247,.3); }
.turn-indicator.t2 { background:rgba(247,97,79,.15); color:var(--team2); border:1px solid rgba(247,97,79,.3); }

.game-board-wrap { max-width:1100px; margin:0 auto; }
.game-board-row { display:grid; grid-template-columns:repeat(3,1fr); gap:14px; margin-bottom:14px; }
.category-node { display:flex; flex-direction:column; align-items:center; gap:6px; }

/* ===== GLASSMORPHISM CATEGORY PILL ===== */
.cat-glass {
  position: relative;
  width: 100%;
  padding: 7px 10px;
  border-radius: 14px;
  text-align: center;
  /* glass effect */
  background: rgba(255,255,255,.04);
  backdrop-filter: blur(12px) saturate(1.4);
  -webkit-backdrop-filter: blur(12px) saturate(1.4);
  border: 1px solid rgba(255,255,255,.09);
  box-shadow:
    0 4px 16px rgba(0,0,0,.35),
    inset 0 1px 0 rgba(255,255,255,.08),
    inset 0 -1px 0 rgba(0,0,0,.2);
  overflow: hidden;
  transition: box-shadow .3s, border-color .3s;
}
/* subtle shimmer sweep on the glass */
.cat-glass::before {
  content: '';
  position: absolute;
  top: 0; left: -100%; width: 60%; height: 100%;
  background: linear-gradient(100deg, transparent, rgba(255,255,255,.07), transparent);
  animation: glass-sweep 4s ease-in-out infinite;
  pointer-events: none;
}
@keyframes glass-sweep {
  0%   { left: -100%; }
  40%  { left: 140%; }
  100% { left: 140%; }
}
/* accent line at top changes colour per index via JS class */
.cat-glass::after {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0; height: 2px;
  border-radius: 14px 14px 0 0;
  background: linear-gradient(90deg, var(--cat-color-a, var(--accent)), var(--cat-color-b, var(--accent2)));
  opacity: .8;
}
.cat-glass-name {
  font-size: 11px;
  font-weight: 700;
  line-height: 1.35;
  color: #e8e8f0;
  position: relative;
  letter-spacing: .3px;
}

/* q-arms */
.q-arms { display:flex; flex-direction:column; gap:4px; width:100%; }
.q-pair  { display:flex; gap:4px; }

/* base button */
.q-btn {
  flex: 1; border: none; border-radius: 9px;
  font-family: 'Cairo', sans-serif; font-weight: 700;
  cursor: pointer; transition: all .22s; position: relative;
  display: flex; align-items: center; justify-content: center;
  overflow: hidden;
}
/* shimmer on hover */
.q-btn::after {
  content: ''; position: absolute; inset: 0;
  background: linear-gradient(110deg, transparent 30%, rgba(255,255,255,.12) 50%, transparent 70%);
  transform: translateX(-100%);
  transition: transform .35s ease;
  pointer-events: none;
}
.q-btn:hover:not(.done)::after { transform: translateX(100%); }

/* ── 200 pts: compact ── */
.q-btn.pts-200 {
  height: 28px; font-size: 11px;
  background: rgba(79,142,247,.12);
  border: 1px solid rgba(79,142,247,.28);
  color: #4f8ef7; opacity: .88;
}
/* ── 400 pts: medium ── */
.q-btn.pts-400 {
  height: 38px; font-size: 13px; font-weight: 800;
  background: rgba(0,212,170,.14);
  border: 1px solid rgba(0,212,170,.32);
  color: #00d4aa;
}
/* ── 600 pts: tall + glow ── */
.q-btn.pts-600 {
  height: 52px; font-size: 15px; font-weight: 900;
  background: linear-gradient(160deg, rgba(255,215,0,.18), rgba(255,140,0,.08));
  border: 1.5px solid rgba(255,215,0,.48);
  color: #ffd700;
  text-shadow: 0 0 10px rgba(255,215,0,.55);
  box-shadow: 0 3px 14px rgba(255,215,0,.16);
}
.q-btn.double { animation: pulse-gold 2s infinite; }
@keyframes pulse-gold {
  0%,100% { box-shadow: 0 3px 14px rgba(255,215,0,.2); }
  50%      { box-shadow: 0 0 22px rgba(255,215,0,.75), 0 0 45px rgba(255,215,0,.25); }
}
.q-btn:hover:not(.done) { transform: scale(1.06) translateY(-1px); filter: brightness(1.28); }
.q-btn.done { cursor:not-allowed; transform:none !important; filter:none !important; overflow:hidden; }
.q-btn.done::after { display:none; }
.q-btn.done-nobody { background:rgba(42,42,62,.6) !important; border-color:var(--border) !important; color:var(--text-dim) !important; box-shadow:none !important; text-shadow:none !important; }
.q-btn.done-t1 { background:rgba(79,142,247,.2) !important; border-color:rgba(79,142,247,.5) !important; color:rgba(79,142,247,.85) !important; box-shadow:inset 0 0 10px rgba(79,142,247,.08) !important; text-shadow:none !important; }
.q-btn.done-t2 { background:rgba(247,97,79,.2) !important;  border-color:rgba(247,97,79,.5) !important;  color:rgba(247,97,79,.85) !important;  box-shadow:inset 0 0 10px rgba(247,97,79,.08)  !important; text-shadow:none !important; }
.q-btn-inner { display:flex; flex-direction:column; align-items:center; justify-content:center; gap:1px; width:100%; pointer-events:none; }
.q-btn.pts-200 .q-btn-pts { font-size:11px; font-weight:700; line-height:1; }
.q-btn.pts-400 .q-btn-pts { font-size:13px; font-weight:800; line-height:1; }
.q-btn.pts-600 .q-btn-pts { font-size:15px; font-weight:900; line-height:1; }
.q-btn-who { font-size:7px; font-weight:600; opacity:.82; line-height:1.1; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; max-width:92%; letter-spacing:.3px; }

/* ===== COUNTDOWN OVERLAY ===== */
#countdown-overlay { display:none; position:fixed; inset:0; z-index:1060; background:var(--bg); justify-content:center; align-items:center; flex-direction:column; gap:16px; overflow:hidden; }
#countdown-overlay.active { display:flex; }
.cd-teams-row { display:flex; align-items:center; gap:20px; margin-bottom:8px; }
.cd-team-badge { padding:7px 22px; border-radius:30px; font-size:15px; font-weight:700; }
.cd-team-badge.t1 { background:rgba(79,142,247,.12); border:1px solid rgba(79,142,247,.4); color:var(--team1); }
.cd-team-badge.t2 { background:rgba(247,97,79,.12);  border:1px solid rgba(247,97,79,.4);  color:var(--team2); }
.cd-vs-txt { font-size:12px; font-weight:700; color:var(--text-dim); letter-spacing:4px; }
.cd-number {
  font-family:'Tajawal',sans-serif; font-size:clamp(110px,26vw,200px); font-weight:900; line-height:1;
  background:linear-gradient(135deg,var(--accent),var(--accent2));
  -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;
  filter:drop-shadow(0 0 50px rgba(108,99,255,.55));
}
.cd-number.pop  { animation:cd-pop  .42s cubic-bezier(.34,1.56,.64,1) both; }
.cd-number.exit { animation:cd-exit .28s ease-in both; }
@keyframes cd-pop  { 0%{transform:scale(.25) rotate(-12deg);opacity:0;} 65%{transform:scale(1.1) rotate(2deg);opacity:1;} 82%{transform:scale(.96);} 100%{transform:scale(1);opacity:1;} }
@keyframes cd-exit { 0%{transform:scale(1);opacity:1;} 100%{transform:scale(1.9);opacity:0;} }
.cd-label { font-size:14px; color:var(--text-dim); letter-spacing:5px; margin-top:-6px; }
.cd-go {
  display:none; font-family:'Tajawal',sans-serif; font-size:clamp(60px,16vw,110px); font-weight:900;
  color:var(--accent3); filter:drop-shadow(0 0 40px rgba(0,212,170,.7));
  letter-spacing:-2px;
}
.cd-go.show { display:block; animation:cd-go-anim .55s cubic-bezier(.34,1.56,.64,1) both; }
@keyframes cd-go-anim { 0%{transform:scale(.4);opacity:0;filter:drop-shadow(0 0 0 rgba(0,212,170,0));} 55%{transform:scale(1.15);opacity:1;filter:drop-shadow(0 0 70px rgba(0,212,170,.9));} 100%{transform:scale(1);filter:drop-shadow(0 0 30px rgba(0,212,170,.5));} }
/* ring bursting behind countdown number */
.cd-ring { position:absolute; border-radius:50%; border:2px solid; pointer-events:none; animation:cd-ring-expand 1s ease-out forwards; }
@keyframes cd-ring-expand { 0%{transform:scale(.2);opacity:.8;} 100%{transform:scale(3.5);opacity:0;} }

.modal-overlay { display:none; position:fixed; inset:0; background:rgba(0,0,0,.85); backdrop-filter:blur(8px); z-index:1000; justify-content:center; align-items:center; padding:16px; overflow-y:auto; }
.modal-overlay.open { display:flex; }
.modal-box { background:var(--surface); border:1px solid var(--border); border-radius:22px; width:100%; max-width:680px; max-height:92vh; overflow-y:auto;
  box-shadow:0 24px 80px rgba(0,0,0,.6); animation:modal-in .3s cubic-bezier(.34,1.56,.64,1); }
@keyframes modal-in { from { transform:scale(.85) translateY(20px); opacity:0; } to { transform:scale(1) translateY(0); opacity:1; } }
.modal-top { background:linear-gradient(135deg,var(--surface2),var(--bg)); padding:20px 24px 16px; border-bottom:1px solid var(--border); }
.modal-top-row { display:flex; justify-content:space-between; align-items:flex-start; gap:12px; }
.modal-cat-label { font-size:11px; color:var(--text-dim); letter-spacing:3px; text-transform:uppercase; margin-bottom:8px; }
.modal-question-text { font-size:21px; font-weight:700; line-height:1.5; color:var(--text); flex:1; }
/* ---- DOUBLE BADGE: breathing scale animation ---- */
.double-reveal-badge {
  display:none;
  padding:7px 16px;
  background:linear-gradient(135deg,rgba(255,215,0,.25),rgba(255,140,0,.15));
  border:1.5px solid rgba(255,215,0,.6);
  border-radius:14px;
  color:var(--gold);
  font-size:13px;
  font-weight:900;
  text-align:center;
  white-space:nowrap;
  letter-spacing:1px;
  text-shadow: 0 0 10px rgba(255,215,0,.6);
  box-shadow: 0 0 14px rgba(255,215,0,.25);
}
.double-reveal-badge.shown {
  display:block;
  animation: double-breathe 1.8s ease-in-out infinite;
}
@keyframes double-breathe {
  0%,100% {
    transform: scale(1);
    box-shadow: 0 0 10px rgba(255,215,0,.3), 0 0 25px rgba(255,215,0,.1);
    filter: brightness(1);
  }
  50% {
    transform: scale(1.13);
    box-shadow: 0 0 22px rgba(255,215,0,.75), 0 0 55px rgba(255,215,0,.35);
    filter: brightness(1.35);
  }
}

.modal-pts-badge { display:inline-block; padding:4px 14px; border-radius:20px; font-size:13px; font-weight:700; margin-top:10px; }

/* ---- DOUBLE DRAMA OVERLAY ---- */
#double-drama-overlay {
  display: none;
  position: fixed;
  inset: 0;
  z-index: 1050;
  background: radial-gradient(ellipse at center, #1a1200 0%, #0a0a0f 70%);
  justify-content: center;
  align-items: center;
  flex-direction: column;
  gap: 20px;
  overflow: hidden;
}
#double-drama-overlay.active { display: flex; }
.drama-lightning {
  position: absolute;
  inset: 0;
  pointer-events: none;
  animation: lightning-flash 0.12s ease-in-out 3;
}
@keyframes lightning-flash {
  0%,100% { background: transparent; }
  50% { background: rgba(255,215,0,.12); }
}
.drama-pts-label {
  font-family: 'Tajawal', sans-serif;
  font-size: 22px;
  font-weight: 700;
  color: rgba(255,215,0,.7);
  letter-spacing: 6px;
  text-transform: uppercase;
  animation: drama-fade-in .4s ease .15s both;
}
.drama-main-text {
  font-family: 'Tajawal', sans-serif;
  font-size: clamp(52px, 12vw, 96px);
  font-weight: 900;
  background: linear-gradient(135deg, #ffd700, #ffaa00, #fff4a0, #ffd700);
  background-size: 200% 200%;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  line-height: 1;
  text-align: center;
  animation: drama-zoom-in .5s cubic-bezier(.34,1.56,.64,1) .05s both,
             drama-shimmer 1.5s linear .5s infinite;
  filter: drop-shadow(0 0 30px rgba(255,215,0,.8));
}
@keyframes drama-zoom-in {
  from { transform: scale(0.2) rotate(-6deg); opacity: 0; }
  to   { transform: scale(1) rotate(0deg);    opacity: 1; }
}
@keyframes drama-shimmer {
  0%   { background-position: 0% 50%; }
  100% { background-position: 200% 50%; }
}
@keyframes drama-fade-in {
  from { opacity: 0; transform: translateY(10px); }
  to   { opacity: 1; transform: translateY(0); }
}
.drama-sub-text {
  font-size: 18px;
  font-weight: 700;
  color: rgba(255,215,0,.6);
  letter-spacing: 3px;
  animation: drama-fade-in .4s ease .4s both;
}
/* Stars/sparks orbiting */
.drama-spark {
  position: absolute;
  width: 6px; height: 6px;
  border-radius: 50%;
  background: var(--gold);
  box-shadow: 0 0 8px var(--gold);
  pointer-events: none;
}

/* ---- MINI SCOREBOARD IN MODAL ---- */
.modal-mini-score {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding: 8px 16px;
  background: var(--bg);
  border-bottom: 1px solid var(--border);
}
.modal-mini-score .mms-team {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  font-weight: 700;
}
.modal-mini-score .mms-name {
  font-size: 11px;
  color: var(--text-dim);
  max-width: 90px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.modal-mini-score .mms-score {
  font-size: 22px;
  font-weight: 900;
  line-height: 1;
  display: inline-block;
}
.modal-mini-score .mms-vs {
  font-size: 12px;
  color: var(--border);
  font-weight: 700;
  flex-shrink: 0;
}
.mms-score-bump { animation: score-bump .45s cubic-bezier(.34,1.56,.64,1) !important; }

/* double question: modal gets gold border */
.modal-box.is-double {
  border-color: rgba(255,215,0,.5) !important;
  box-shadow: 0 24px 80px rgba(0,0,0,.6), 0 0 40px rgba(255,215,0,.15) !important;
}

.active-power-banner { display:none; padding:10px 16px; border-radius:12px; font-size:13px; font-weight:700; margin-bottom:12px; text-align:center; border: 1px solid transparent; }
.active-power-banner.shown { display:block; animation: banner-pulse 2s ease-in-out infinite; }
@keyframes banner-pulse {
  0%,100% { filter: brightness(1); transform: scale(1); }
  50% { filter: brightness(1.25); transform: scale(1.01); }
}

.modal-body { padding:16px 24px 20px; }

.timer-row { display:flex; align-items:center; gap:16px; margin-bottom:14px; background:var(--surface2); border-radius:14px; padding:12px 16px; transition: all .3s; }
.timer-row.timer-warning-anim { animation: timer-shake .35s ease; }
@keyframes timer-shake {
  0%,100% { transform: translateX(0); }
  15% { transform: translateX(-5px); }
  30% { transform: translateX(5px); }
  45% { transform: translateX(-4px); }
  60% { transform: translateX(4px); }
  75% { transform: translateX(-2px); }
}
.timer-ring-wrap { position:relative; width:68px; height:68px; flex-shrink:0; }
.timer-ring-wrap svg { transform:rotate(-90deg); width:100%; height:100%; }
.timer-circle-bg { fill:none; stroke:var(--border); stroke-width:5; }
.timer-circle-fg { fill:none; stroke-width:5; stroke-linecap:round; transition:stroke-dashoffset 1s linear,stroke .5s; stroke-dasharray:188; stroke-dashoffset:0; }
.timer-num { position:absolute; inset:0; display:flex; align-items:center; justify-content:center; font-size:20px; font-weight:900; transition: color .3s; }
.timer-info { flex:1; }
.timer-label { font-size:12px; color:var(--text-dim); margin-bottom:2px; }
.timer-team-indicator { font-size:17px; font-weight:700; }

.phase-controls { display:flex; flex-wrap:wrap; gap:8px; margin-bottom:12px; }
.btn-modal { padding:9px 16px; border-radius:10px; border:none; font-family:'Cairo',sans-serif; font-size:13px; font-weight:600; cursor:pointer; transition:all .2s; flex:1; }
.btn-start-timer { background:#f59e0b; color:#000; }
.btn-pass { background:#8b5cf6; color:white; }
.btn-reveal { background:var(--surface2); border:1px solid var(--border); color:var(--text); }
.btn-modal:hover:not(:disabled) { filter:brightness(1.15); transform:translateY(-1px); }
.btn-modal:disabled { opacity:.4; cursor:not-allowed; transform:none; }

/* ========== POWER SECTION (BOARD) REDESIGN ========== */
#board-powers-section {
  max-width: 1100px;
  margin: 0 auto 16px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 20px;
  padding: 18px 20px;
}
.powers-container {
  display: flex;
  gap: 16px;
  justify-content: center;
  align-items: center;
  flex-wrap: wrap;
}
.power-group-wrap {
  display: flex;
  flex-direction: column;
  gap: 10px;
  align-items: center;
}
.power-group-title {
  font-size: 10px;
  font-weight: 700;
  color: var(--text-dim);
  letter-spacing: 2px;
  text-transform: uppercase;
  text-align: center;
}
.power-cards-row { display: flex; gap: 10px; }
.power-divider {
  width: 1px;
  height: 70px;
  background: linear-gradient(to bottom, transparent, var(--border), transparent);
  flex-shrink: 0;
}

/* Power card base */
.power-card {
  position: relative;
  width: 100px;
  height: 68px;
  border-radius: 14px;
  border: 2px solid;
  background: transparent;
  cursor: pointer;
  font-family: 'Cairo', sans-serif;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 3px;
  transition: all .35s cubic-bezier(.34,1.56,.64,1);
  overflow: hidden;
}
.power-card::before {
  content: '';
  position: absolute;
  inset: 0;
  opacity: 0;
  border-radius: inherit;
  transition: opacity .3s;
}
.power-card:hover:not(:disabled):not(.used)::before { opacity: 1; }
.power-card:hover:not(:disabled):not(.used) {
  transform: translateY(-5px) scale(1.06);
}
.power-card:disabled, .power-card.used {
  opacity: .2;
  cursor: not-allowed;
  transform: none !important;
  box-shadow: none !important;
  filter: grayscale(0.5);
}
.power-card .pc-icon { font-size: 20px; line-height: 1; display: block; transition: transform .35s cubic-bezier(.34,1.56,.64,1); pointer-events: none; }
.power-card:hover:not(:disabled):not(.used) .pc-icon { transform: scale(1.25) rotate(-8deg); }
.power-card .pc-name { font-size: 10px; font-weight: 700; display: block; pointer-events: none; }

/* Power card colors */
.power-card.hole-p { border-color: var(--hole); color: var(--hole); }
.power-card.hole-p::before { background: rgba(139,92,246,.18); }
.power-card.hole-p:hover:not(:disabled):not(.used) { box-shadow: 0 10px 35px rgba(139,92,246,.55), 0 0 15px rgba(139,92,246,.3); border-color: #a78bfa; }

.power-card.double-ans-p { border-color: var(--accent3); color: var(--accent3); }
.power-card.double-ans-p::before { background: rgba(0,212,170,.18); }
.power-card.double-ans-p:hover:not(:disabled):not(.used) { box-shadow: 0 10px 35px rgba(0,212,170,.55); }

.power-card.yellow-p { border-color: var(--card-yellow); color: var(--card-yellow); }
.power-card.yellow-p::before { background: rgba(245,158,11,.18); }
.power-card.yellow-p:hover:not(:disabled):not(.used) { box-shadow: 0 10px 35px rgba(245,158,11,.55); }

/* New power card colors */
.power-card.mute-p { border-color: #a855f7; color: #a855f7; }
.power-card.mute-p::before { background: rgba(168,85,247,.18); }
.power-card.mute-p:hover:not(:disabled):not(.used) { box-shadow: 0 10px 35px rgba(168,85,247,.55); }
.power-card.dictator-p { border-color: #f97316; color: #f97316; }
.power-card.dictator-p::before { background: rgba(249,115,22,.18); }
.power-card.dictator-p:hover:not(:disabled):not(.used) { box-shadow: 0 10px 35px rgba(249,115,22,.55); }
.power-card.shield-p { border-color: #22d3ee; color: #22d3ee; }
.power-card.shield-p::before { background: rgba(34,211,238,.18); }
.power-card.shield-p:hover:not(:disabled):not(.used) { box-shadow: 0 10px 35px rgba(34,211,238,.55); }
.power-card.bomb-p { border-color: #ef4444; color: #ef4444; }
.power-card.bomb-p::before { background: rgba(239,68,68,.18); }
.power-card.bomb-p:hover:not(:disabled):not(.used) { box-shadow: 0 10px 35px rgba(239,68,68,.55); }
.power-card.extraTurn-p { border-color: #fbbf24; color: #fbbf24; }
.power-card.extraTurn-p::before { background: rgba(251,191,36,.18); }
.power-card.extraTurn-p:hover:not(:disabled):not(.used) { box-shadow: 0 10px 35px rgba(251,191,36,.55); }
.power-card.finalWager-p { border-color: #ec4899; color: #ec4899; }
.power-card.finalWager-p::before { background: rgba(236,72,153,.18); }
.power-card.finalWager-p:hover:not(:disabled):not(.used) { box-shadow: 0 10px 35px rgba(236,72,153,.55); }

/* Power Reveal Overlay */
#power-reveal-overlay {
  display:none; position:fixed; inset:0; z-index:1200;
  background:rgba(0,0,0,.92); backdrop-filter:blur(14px);
  justify-content:center; align-items:center; flex-direction:column; gap:20px; padding:20px;
}
#power-reveal-overlay.active { display:flex; }
.pr-title { font-family:'Tajawal',sans-serif; font-size:20px; font-weight:900; color:var(--gold); letter-spacing:4px; text-transform:uppercase; text-align:center; }
.pr-teams-row { display:flex; gap:28px; flex-wrap:wrap; justify-content:center; }
.pr-team-col { display:flex; flex-direction:column; gap:12px; align-items:center; }
.pr-team-label { font-size:13px; font-weight:700; letter-spacing:2px; padding:4px 16px; border-radius:20px; }
.pr-team-label.t1 { background:rgba(79,142,247,.15); color:var(--team1); border:1px solid rgba(79,142,247,.4); }
.pr-team-label.t2 { background:rgba(247,97,79,.15);  color:var(--team2); border:1px solid rgba(247,97,79,.4); }
.pr-cards-row { display:flex; gap:10px; }
.pr-card {
  width:82px; height:96px; border-radius:14px; border:2px solid;
  display:flex; flex-direction:column; align-items:center; justify-content:center; gap:5px;
  background:var(--surface); opacity:0; transform:scale(0) rotateY(90deg);
  transition:all .55s cubic-bezier(.34,1.56,.64,1);
}
.pr-card.revealed { opacity:1; transform:scale(1) rotateY(0deg); }
.pr-card-icon { font-size:28px; line-height:1; }
.pr-card-name { font-size:10px; font-weight:700; text-align:center; padding:0 4px; line-height:1.2; }
.pr-continue-btn { margin-top:8px; padding:10px 32px; border-radius:12px; border:none; background:linear-gradient(135deg,var(--accent),var(--accent2)); color:white; font-family:'Cairo',sans-serif; font-size:15px; font-weight:700; cursor:pointer; transition:all .2s; }
.pr-continue-btn:hover { filter:brightness(1.15); transform:translateY(-2px); }

/* Final Wager Overlay */
#final-wager-overlay {
  display:none; position:fixed; inset:0; z-index:1300; overflow-y:auto;
  background:radial-gradient(ellipse at center, #1a0014 0%, #0a0a0f 75%);
  flex-direction:column; align-items:center; padding:20px;
}
#final-wager-overlay.active { display:flex; }
.fw-header { text-align:center; margin-bottom:16px; margin-top:10px; }
.fw-title { font-family:'Tajawal',sans-serif; font-size:clamp(26px,6vw,48px); font-weight:900;
  background:linear-gradient(135deg,#ec4899,#ffd700); -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text; }
.fw-subtitle { color:var(--text-dim); font-size:13px; margin-top:4px; }
.fw-cat-reveal { font-size:20px; font-weight:900; color:#ec4899; padding:8px 22px; border:2px solid #ec4899;
  border-radius:14px; margin-bottom:16px; text-align:center; animation:double-breathe 2s ease-in-out infinite; }
.fw-teams-row { display:grid; grid-template-columns:1fr 1fr; gap:14px; width:100%; max-width:580px; margin-bottom:14px; }
.fw-team-col { background:var(--surface); border-radius:16px; padding:14px; text-align:center; }
.fw-team-col.t1 { border-top:3px solid var(--team1); }
.fw-team-col.t2 { border-top:3px solid var(--team2); }
.fw-team-name { font-size:12px; font-weight:700; margin-bottom:3px; }
.fw-team-score { font-size:26px; font-weight:900; margin-bottom:10px; }
.fw-team-col.t1 .fw-team-name, .fw-team-col.t1 .fw-team-score { color:var(--team1); }
.fw-team-col.t2 .fw-team-name, .fw-team-col.t2 .fw-team-score { color:var(--team2); }
.fw-wager-label { font-size:11px; color:var(--text-dim); margin-bottom:5px; }
.fw-wager-input { width:100%; background:var(--surface2); border:2px solid var(--border); border-radius:10px;
  padding:9px; color:var(--text); font-family:'Cairo',sans-serif; font-size:22px; font-weight:700; text-align:center; outline:none; transition:border-color .3s; }
.fw-wager-input:focus { border-color:#ec4899; }
.fw-wager-max { font-size:11px; color:var(--text-dim); margin-top:3px; }
.fw-question-box { width:100%; max-width:580px; background:var(--surface); border:2px solid #ec4899;
  border-radius:16px; padding:18px; margin-bottom:14px; display:none; }
.fw-question-box.shown { display:block; animation:modal-in .4s cubic-bezier(.34,1.56,.64,1); }
.fw-q-text { font-size:18px; font-weight:700; line-height:1.5; margin-bottom:10px; }
.fw-answer-box { background:rgba(0,212,170,.08); border:1px solid rgba(0,212,170,.2); border-radius:10px; padding:12px; display:none; }
.fw-answer-box.shown { display:block; animation:fade-up .3s ease; }
.fw-answer-label { font-size:11px; color:var(--accent3); letter-spacing:2px; margin-bottom:4px; }
.fw-answer-text { font-size:18px; font-weight:700; color:var(--accent3); }
.fw-timer-section { display:flex; align-items:center; gap:14px; background:var(--surface2); border-radius:14px; padding:12px 16px; margin-bottom:12px; width:100%; max-width:580px; }
.fw-btn { padding:11px 22px; border-radius:12px; border:none; font-family:'Cairo',sans-serif; font-size:14px; font-weight:700; cursor:pointer; transition:all .2s; }
.fw-btn:hover:not(:disabled) { filter:brightness(1.15); transform:translateY(-2px); }
.fw-btn:disabled { opacity:.4; cursor:not-allowed; transform:none; }
.fw-btn-primary { background:linear-gradient(135deg,#ec4899,#a855f7); color:white; }
.fw-actions { display:flex; gap:10px; flex-wrap:wrap; justify-content:center; margin-bottom:14px; width:100%; max-width:580px; }
.fw-judge-grid { display:grid; grid-template-columns:1fr 1fr; gap:10px; width:100%; max-width:580px; margin-bottom:14px; }
.fw-judge-btn { padding:14px; border-radius:12px; border:2px solid; background:transparent; font-family:'Cairo',sans-serif; font-size:13px; font-weight:700; cursor:pointer; transition:all .2s; }
.fw-judge-btn:hover { transform:scale(1.02); filter:brightness(1.2); }

/* Mute power modal extras */
.mute-players-list { display:flex; flex-direction:column; gap:8px; margin:12px 0; max-height:200px; overflow-y:auto; }
.mute-player-btn { width:100%; padding:10px 14px; background:var(--surface2); border:1px solid var(--border); border-radius:10px;
  color:var(--text); font-family:'Cairo',sans-serif; font-size:14px; cursor:pointer; transition:all .2s; text-align:center; }
.mute-player-btn:hover { border-color:#a855f7; color:#a855f7; background:rgba(168,85,247,.1); }

.power-card.deadly-p { border-color: #dc2626; color: #dc2626; }
.power-card.deadly-p::before { background: rgba(220,38,38,.18); }
.power-card.deadly-p:hover:not(:disabled):not(.used) { box-shadow: 0 10px 35px rgba(220,38,38,.6); }
.power-card.fog-p { border-color: #64748b; color: #94a3b8; }
.power-card.fog-p::before { background: rgba(100,116,139,.18); }
.power-card.fog-p:hover:not(:disabled):not(.used) { box-shadow: 0 10px 35px rgba(100,116,139,.5); }

/* Deadly countdown pts badge ticking */
#modal-pts-badge.deadly-ticking {
  animation: deadly-pts-pulse 1s ease-in-out infinite;
}
@keyframes deadly-pts-pulse {
  0%,100% { filter:brightness(1); transform:scale(1); }
  50% { filter:brightness(1.4); transform:scale(1.06); color: #ef4444 !important; }
}

/* FOG board effect - single neutral button per category */
.fog-active .q-btn:not(.done) .q-btn-pts { 
  color: transparent !important;
  text-shadow: 0 0 8px currentColor;
  filter: blur(4px);
}
.fog-active .q-btn:not(.done) {
  filter: blur(0.5px) brightness(0.7);
}
.q-btn-fog {
  width: 100%; padding: 14px 8px; border-radius: 12px; cursor: pointer;
  border: 2px dashed rgba(100,116,139,.5);
  background: rgba(100,116,139,.08);
  color: #94a3b8; font-family: 'Cairo', sans-serif;
  font-size: 13px; font-weight: 700; text-align: center;
  transition: all .25s cubic-bezier(.34,1.56,.64,1);
  display: flex; flex-direction: column; align-items: center; gap: 4px;
}
.q-btn-fog:hover:not(:disabled) {
  border-color: #94a3b8;
  background: rgba(100,116,139,.18);
  transform: scale(1.04) translateY(-2px);
  box-shadow: 0 8px 24px rgba(100,116,139,.3);
  color: #cbd5e1;
}
.q-btn-fog:disabled {
  opacity: .35; cursor: not-allowed; transform: none;
}
.q-btn-fog .fog-icon { font-size: 20px; line-height: 1; }
.q-btn-fog .fog-label { font-size: 11px; opacity: .7; }
.fog-banner {
  position: fixed; top: 100px; left: 50%; transform: translateX(-50%);
  background: rgba(100,116,139,.2); border: 1px solid #64748b;
  color: #94a3b8; padding: 6px 18px; border-radius: 20px;
  font-size: 12px; font-weight: 700; z-index: 100; pointer-events: none;
  animation: banner-pulse 3s ease-in-out infinite;
}

/* GUIDE PAGE */
#guide-page { min-height:100vh; padding:20px; max-width:900px; margin:0 auto; }
#guide-page.active { display:block !important; }
.guide-header { text-align:center; margin-bottom:30px; margin-top:20px; }
.guide-header h2 { font-size:32px; font-weight:900; background:linear-gradient(135deg,var(--accent),var(--accent2)); -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text; }
.guide-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(260px,1fr)); gap:14px; margin-bottom:30px; }
.guide-card { background:var(--surface); border:1px solid var(--border); border-radius:16px; padding:18px; border-top:3px solid; transition:transform .2s; }
.guide-card:hover { transform:translateY(-3px); }
.guide-card-header { display:flex; align-items:center; gap:10px; margin-bottom:10px; }
.guide-card-icon { font-size:28px; line-height:1; }
.guide-card-name { font-size:16px; font-weight:900; }
.guide-card-timing { font-size:11px; color:var(--text-dim); margin-bottom:8px; padding:4px 10px; background:var(--surface2); border-radius:8px; display:inline-block; }
.guide-card-desc { font-size:13px; color:var(--text-dim); line-height:1.7; }
.guide-card-risk { margin-top:8px; font-size:12px; font-weight:700; padding:5px 10px; border-radius:8px; }

/* Final Wager choice overlay */
#fw-choice-overlay {
  display:none; position:fixed; inset:0; z-index:1250;
  background:rgba(0,0,0,.9); backdrop-filter:blur(12px);
  flex-direction:column; align-items:center; justify-content:center; gap:20px; padding:20px;
}
#fw-choice-overlay.active { display:flex; }
.fw-choice-title { font-family:'Tajawal',sans-serif; font-size:clamp(24px,5vw,40px); font-weight:900; color:#ec4899; text-align:center; }
.fw-choice-subtitle { color:var(--text-dim); font-size:14px; text-align:center; max-width:400px; line-height:1.6; }
.fw-choice-teams { display:flex; gap:16px; flex-wrap:wrap; justify-content:center; margin:10px 0; }
.fw-choice-team-badge { padding:8px 20px; border-radius:20px; font-size:14px; font-weight:700; }
.fw-choice-btns { display:flex; gap:14px; flex-wrap:wrap; justify-content:center; }
.fw-choice-btn { padding:14px 32px; border-radius:14px; border:none; font-family:'Cairo',sans-serif; font-size:16px; font-weight:700; cursor:pointer; transition:all .2s; }
.fw-choice-btn:hover { filter:brightness(1.15); transform:translateY(-2px); }
.fw-choice-yes { background:linear-gradient(135deg,#ec4899,#a855f7); color:white; }
.fw-choice-no { background:var(--surface2); border:1px solid var(--border); color:var(--text-dim); }

/* Active power card pulse */
@keyframes card-active-pulse {
  0%,100% { box-shadow: 0 0 10px currentColor; filter: brightness(1.1); }
  50% { box-shadow: 0 0 30px currentColor, 0 0 60px currentColor; filter: brightness(1.4); }
}
.power-card.active-glow { animation: card-active-pulse 1.5s ease-in-out infinite; }

/* ========== MODAL POWER BUTTONS ========== */
.modal-powers { display:none; gap:8px; margin-bottom:12px; align-items:center; }
.modal-powers.shown { display:flex; flex-wrap:wrap; }
.modal-powers-label { font-size:12px; color:var(--text-dim); margin-bottom:6px; width: 100%; }
.modal-power-btn {
  padding:10px 16px; border-radius:12px; border:2px solid; cursor:pointer;
  font-family:'Cairo',sans-serif; font-size:12px; font-weight:700;
  background:transparent; transition:all .3s cubic-bezier(.34,1.56,.64,1);
  display:flex; align-items:center; gap:6px; flex:1; justify-content:center;
  position: relative; overflow: hidden;
}
.modal-power-btn::before {
  content: ''; position: absolute; inset: 0; opacity: 0;
  border-radius: inherit; transition: opacity .3s;
}
.modal-power-btn:hover:not(:disabled)::before { opacity: 1; }
.modal-power-btn.hole-p { border-color:var(--hole); color:var(--hole); }
.modal-power-btn.hole-p::before { background: rgba(139,92,246,.15); }
.modal-power-btn.yellow-p { border-color:var(--card-yellow); color:var(--card-yellow); }
.modal-power-btn.yellow-p::before { background: rgba(245,158,11,.15); }
.modal-power-btn.red-p { border-color:var(--card-red); color:var(--card-red); }
.modal-power-btn.red-p::before { background: rgba(239,68,68,.15); }
.modal-power-btn.double-ans-p { border-color:var(--accent3); color:var(--accent3); }
.modal-power-btn.double-ans-p::before { background: rgba(0,212,170,.15); }
.modal-power-btn:hover:not(:disabled) { transform:scale(1.04) translateY(-2px); box-shadow: 0 6px 20px currentColor; }
.modal-power-btn:disabled, .modal-power-btn.used { opacity:.25; cursor:not-allowed; transform:none; }
.modal-power-btn.active-p { animation: card-active-pulse 1.5s ease-in-out infinite; }

.answer-section { display:none; background:rgba(0,212,170,.08); border:1px solid rgba(0,212,170,.2); border-radius:12px; padding:14px 18px; margin-bottom:12px; }
.answer-section.visible { display:block; animation: fade-up .3s ease; }
@keyframes fade-up { from { opacity:0; transform:translateY(8px); } to { opacity:1; transform:translateY(0); } }
.answer-label { font-size:11px; color:var(--accent3); letter-spacing:2px; margin-bottom:5px; }
.answer-text { font-size:19px; font-weight:700; color:var(--accent3); }

.scoring-section { display:none; }
.scoring-section.visible { display:block; animation: fade-up .3s ease .1s both; }
.scoring-teams { display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-bottom:10px; }
.scoring-team-col { background:var(--surface2); border-radius:12px; padding:12px; }
.scoring-team-col.t1 { border-top:2px solid var(--team1); }
.scoring-team-col.t2 { border-top:2px solid var(--team2); }
.scoring-team-name { font-size:12px; font-weight:700; margin-bottom:8px; }
.t1 .scoring-team-name { color:var(--team1); } .t2 .scoring-team-name { color:var(--team2); }
.player-score-btn { width:100%; padding:7px 10px; margin-bottom:5px; background:var(--surface); border:1px solid var(--border); border-radius:8px;
  color:var(--text); font-family:'Cairo',sans-serif; font-size:12px; cursor:pointer; transition:all .2s; text-align:right; }
.player-score-btn:hover { border-color:var(--accent); background:rgba(108,99,255,.1); }
.player-score-btn.selected-winner { background:rgba(0,212,170,.15); border-color:var(--accent3); color:var(--accent3); font-weight:700; }
.btn-nobody { width:100%; padding:9px; background:var(--surface2); border:1px solid var(--border); border-radius:9px; color:var(--text-dim);
  font-family:'Cairo',sans-serif; font-size:13px; cursor:pointer; transition:all .2s; margin-bottom:8px; }
.btn-nobody:hover { border-color:var(--accent2); color:var(--accent2); }
.btn-confirm-score { width:100%; padding:12px; background:linear-gradient(135deg,var(--accent3),#00a88a); border:none; border-radius:11px;
  color:#000; font-family:'Cairo',sans-serif; font-size:15px; font-weight:700; cursor:pointer; transition:all .2s; }
.btn-confirm-score:hover:not(:disabled) { filter:brightness(1.1); transform:translateY(-1px); }
.btn-confirm-score:disabled { opacity:.4; cursor:not-allowed; transform:none; }



/* ========== GUESS THE DIAGNOSIS ========== */
#diagnosis-ui { display:none; width:100%; flex-direction:column; gap:12px; margin-top:8px; }
#diagnosis-ui.shown { display:flex; }
.diagnosis-team-pill { align-self:center; padding:6px 18px; border-radius:20px; font-size:13px; font-weight:800; }
.diagnosis-case-card { background:linear-gradient(135deg,rgba(108,99,255,.12),rgba(255,107,157,.06)); border:1px solid rgba(108,99,255,.25); border-radius:16px; padding:14px; }
.diagnosis-case-title { font-size:11px; color:var(--text-dim); letter-spacing:2px; margin-bottom:6px; }
.diagnosis-progress { display:flex; justify-content:space-between; align-items:center; gap:10px; font-size:12px; color:var(--text-dim); }
.diagnosis-current-points { font-weight:900; color:var(--gold); }
.diagnosis-clues { display:flex; flex-direction:column; gap:8px; }
.diagnosis-clue { background:var(--surface2); border:1px solid var(--border); border-radius:12px; padding:12px 14px; line-height:1.7; font-size:14px; }
.diagnosis-clue.current { border-color:rgba(255,215,0,.45); box-shadow:0 0 0 1px rgba(255,215,0,.15) inset; }
.diagnosis-answer-row { display:flex; gap:8px; }
.diagnosis-answer-row .input-field { margin-bottom:0; flex:1; }
.diagnosis-actions { display:flex; gap:8px; flex-wrap:wrap; }
.diagnosis-hint { font-size:12px; color:var(--text-dim); text-align:center; }
.diagnosis-result { display:none; text-align:center; padding:12px 14px; border-radius:12px; font-weight:700; }
.diagnosis-result.shown { display:block; }
.diagnosis-result.ok { background:rgba(0,212,170,.1); border:1px solid rgba(0,212,170,.3); color:var(--accent3); }
.diagnosis-result.bad { background:rgba(239,68,68,.1); border:1px solid rgba(239,68,68,.3); color:var(--card-red); }
@media (max-width: 768px) { .diagnosis-answer-row { flex-direction:column; } }

/* ========== POWER ACTIVATION MODAL ========== */
.power-modal { display:none; position:fixed; inset:0; background:rgba(0,0,0,.7); z-index:1100; justify-content:center; align-items:center; padding: 16px; }
.power-modal.open { display:flex; }
.power-modal-box { background:var(--surface); border-radius:20px; padding:28px; max-width:380px; width:100%; text-align:center; border:2px solid; animation:power-modal-in .4s cubic-bezier(.34,1.56,.64,1); }
@keyframes power-modal-in {
  from { transform: scale(.6) rotate(-5deg); opacity:0; }
  to { transform: scale(1) rotate(0deg); opacity:1; }
}
.power-modal-box.hole-modal { border-color:var(--hole); box-shadow: 0 0 40px rgba(139,92,246,.3); }
.power-modal-box.yellow-modal { border-color:var(--card-yellow); box-shadow: 0 0 40px rgba(245,158,11,.3); }
.power-modal-box.red-modal { border-color:var(--card-red); box-shadow: 0 0 40px rgba(239,68,68,.3); }
.power-modal-icon { font-size:52px; margin-bottom:10px; animation: icon-bounce .6s cubic-bezier(.34,1.56,.64,1); display:block; }
@keyframes icon-bounce {
  from { transform: scale(0) rotate(-20deg); }
  to { transform: scale(1) rotate(0deg); }
}
.power-modal-title { font-size:22px; font-weight:700; margin-bottom:6px; }
.power-modal-desc { color:var(--text-dim); font-size:13px; margin-bottom:18px; line-height:1.6; }
.power-modal-btns { display:flex; gap:10px; flex-direction: row; }
.btn-confirm-power { flex:1; padding:12px; border:none; border-radius:10px; font-family:'Cairo',sans-serif; font-size:14px; font-weight:700; cursor:pointer; transition: all .2s; }
.btn-confirm-power:hover { filter: brightness(1.15); transform: translateY(-1px); }
.btn-cancel-power { flex:1; padding:12px; background:var(--surface2); border:1px solid var(--border); border-radius:10px; color:var(--text-dim); font-family:'Cairo',sans-serif; font-size:14px; cursor:pointer; transition: all .2s; }
.btn-cancel-power:hover { border-color: var(--accent2); color: var(--text); }

/* ========== SCORE ANIMATION ========== */
@keyframes score-bump {
  0% { transform: scale(1); }
  25% { transform: scale(1.55); filter: brightness(1.5); }
  55% { transform: scale(0.92); }
  75% { transform: scale(1.12); }
  100% { transform: scale(1); filter: brightness(1); }
}
.score-bump-anim { animation: score-bump .55s cubic-bezier(.34,1.56,.64,1) !important; }

/* ========== END PAGE ========== */
#end-page { min-height:100vh; padding:40px 20px; max-width:900px; margin:0 auto; }
.winner-banner { text-align:center; margin-bottom:40px; }
.winner-trophy { font-size:80px; margin-bottom:16px; display:block; }
.winner-title { font-size:48px; font-weight:900; background:linear-gradient(135deg,var(--gold),#ffaa00); -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text; }
.winner-name { font-size:28px; font-weight:700; margin-top:8px; }
.stats-grid { display:grid; grid-template-columns:1fr 1fr; gap:20px; width:100%; margin-bottom:32px; }
.stats-card { background:var(--surface); border:1px solid var(--border); border-radius:20px; padding:24px; }
.stats-card h3 { font-size:14px; color:var(--text-dim); letter-spacing:2px; text-transform:uppercase; margin-bottom:16px; }
.mvp-card { text-align:center; padding:28px; background:linear-gradient(135deg,rgba(255,215,0,.1),rgba(255,170,0,.05)); border-color:rgba(255,215,0,.3); }
.mvp-icon { font-size:36px; margin-bottom:8px; }
.mvp-name { font-size:24px; font-weight:900; color:var(--gold); }
.mvp-team { font-size:14px; color:var(--text-dim); margin-top:4px; }
.mvp-stat { font-size:13px; color:var(--text-dim); margin-top:8px; }
.player-stat-row { display:flex; justify-content:space-between; align-items:center; padding:8px 0; border-bottom:1px solid var(--border); }
.player-stat-row:last-child { border-bottom:none; }
.player-stat-name { font-weight:600; }
.player-stat-pts { font-weight:700; }

.toast { position:fixed; bottom:24px; left:50%; width: 90%; max-width: 400px; text-align: center; transform:translateX(-50%) translateY(100px); background:var(--surface); border:1px solid var(--border);
  border-radius:12px; padding:12px 24px; font-size:14px; font-weight:600; z-index:9999; transition:transform .3s cubic-bezier(.34,1.56,.64,1); pointer-events:none; }
.toast.show { transform:translateX(-50%) translateY(0); }

/* ========== MUTE BUTTON ========== */
#mute-btn {
  position: fixed; bottom: 20px; right: 20px; z-index: 9990;
  width: 40px; height: 40px; border-radius: 50%;
  background: var(--surface); border: 1px solid var(--border);
  color: var(--text-dim); font-size: 18px; cursor: pointer;
  display: flex; align-items: center; justify-content: center;
  transition: all .2s; box-shadow: 0 4px 12px rgba(0,0,0,.3);
}
#mute-btn:hover { border-color: var(--accent); color: var(--text); transform: scale(1.1); }

@media (max-width: 768px) {
  .user-header-controls { top: 10px; left: 10px; gap: 6px; }
  .user-header-controls span { font-size: 12px; }
  .user-header-controls button { padding: 4px 10px; font-size: 11px; }
  .logo h1 { font-size: 48px; }
  .auth-card { padding: 30px 20px; }
  .teams-setup { grid-template-columns: 1fr; gap: 16px; margin-bottom: 24px; }
  .team-card { padding: 20px; }
  .btn-primary { padding: 14px 20px; font-size: 16px; max-width: 100%; }
  .page-header h2 { font-size: 28px; }
  .categories-grid { grid-template-columns: repeat(auto-fill, minmax(130px, 1fr)); }
  .cat-card { padding: 14px 10px; }
  .game-header { padding: 10px 14px; gap: 8px; flex-wrap: wrap; justify-content: space-around; }
  .team-score-box { min-width: auto; flex: 1; }
  .game-header { min-height:72px; }
  .gh-score { font-size:34px; }
  .gh-team { padding:8px 10px; }
  .gh-team-name { font-size:9px; letter-spacing:1px; }
  .gh-center { padding:8px 12px; min-width:100px; }
  .gh-logo { font-size:12px; }
  .gh-turn-pill { font-size:9px; padding:3px 8px; }
  .score-val { font-size: 24px; }
  .score-adj-btn { width: 22px; height: 22px; font-size: 14px; }
  .game-title-small { font-size: 18px; margin-bottom: 4px; }
  .score-divider { margin: 0 4px; font-size: 18px; }
  .turn-indicator { font-size: 10px; padding: 4px 8px; }
  .game-board-row { gap: 6px; margin-bottom: 6px; }
  .cat-glass { padding: 5px 6px; border-radius: 10px; }
  .cat-glass-name { font-size: 9px; }
  .q-btn.pts-200 { height: 22px; font-size: 9px; }
  .q-btn.pts-400 { height: 30px; font-size: 11px; }
  .q-btn.pts-600 { height: 42px; font-size: 12px; }
  .q-pair { gap: 3px; }
  .q-arms { gap: 3px; }
  .modal-box { border-radius: 16px; max-height: 95vh; }
  .modal-top { padding: 16px; }
  .modal-question-text { font-size: 18px; }
  .modal-body { padding: 14px; }
  .timer-row { padding: 10px; gap: 10px; }
  .timer-ring-wrap { width: 50px; height: 50px; }
  .timer-num { font-size: 16px; }
  .timer-team-indicator { font-size: 15px; }
  .scoring-teams { grid-template-columns: 1fr; gap: 12px; }
  .phase-controls { flex-direction: column; }
  .btn-modal { width: 100%; text-align: center; padding: 12px; }
  .modal-powers { gap: 6px; }
  .modal-power-btn { padding: 8px; font-size: 11px; }
  .power-modal-box { padding: 20px; border-radius: 16px; }
  .power-modal-icon { font-size: 40px; margin-bottom: 8px; }
  .power-modal-title { font-size: 18px; }
  .power-modal-desc { font-size: 12px; margin-bottom: 14px; }
  .power-modal-btns { flex-direction: column; }
  .winner-title { font-size: 36px; }
  .winner-name { font-size: 24px; }
  .winner-trophy { font-size: 60px; }
  .stats-grid { grid-template-columns: 1fr; gap: 16px; }
  .stats-card { padding: 18px; }
  .power-card { width: 80px; height: 58px; }
  .power-card .pc-icon { font-size: 16px; }
  .power-card .pc-name { font-size: 9px; }
  .power-divider { height: 55px; }
}
cg-board { box-sizing: content-box; }
/* توضيح وتكبير حروف وأرقام الرقعة وضبط محاذاتها (Lichess Style) */
.cg-wrap coords {
  font-family: Arial, sans-serif;
  font-size: 11px;
  font-weight: 900;
  pointer-events: none;
}
/* أرقام الصفوف (1-8) - فوق على الشمال */
.cg-wrap coords.ranks {
  left: 3px !important;   /* نقلناها للشمال */
  right: auto !important; /* نلغي أي تأثير من اليمين */
  top: 3px !important;    /* مسافة بسيطة من فوق */
}
/* حروف الأعمدة (a-h) - تحت على اليمين */
.cg-wrap coords.files {
  right: 3px !important;  /* في اليمين */
  left: auto !important;  /* نلغي أي تأثير من الشمال */
  bottom: 1px !important; /* مسافة بسيطة من تحت */
}
/* WHEEL OF DESTINY */
.power-card.wheel-p { border-color: #f59e0b; color: #f59e0b; }
.power-card.wheel-p::before { background: rgba(245,158,11,.18); }
.power-card.wheel-p:hover:not(:disabled):not(.used) { box-shadow: 0 10px 35px rgba(245,158,11,.55); }

#wheel-overlay {
  display:none; position:fixed; inset:0; z-index:1400;
  background:radial-gradient(ellipse at center, #0d0d1a 0%, #050508 100%);
  flex-direction:column; align-items:center; justify-content:center; gap:18px; padding:20px; overflow-y:auto;
}
#wheel-overlay.active { display:flex; }
.wheel-title { font-family:'Tajawal',sans-serif; font-size:clamp(24px,5vw,42px); font-weight:900;
  background:linear-gradient(135deg,#f59e0b,#ffd700,#ff6b9d); -webkit-background-clip:text;
  -webkit-text-fill-color:transparent; background-clip:text; text-align:center; }
.wheel-subtitle { color:var(--text-dim); font-size:13px; text-align:center; }

.wheel-wrap { position:relative; width:min(320px,80vw); height:min(320px,80vw); flex-shrink:0; }
.wheel-canvas { width:100%; height:100%; border-radius:50%;
  box-shadow:0 0 0 6px rgba(245,158,11,.4), 0 0 40px rgba(245,158,11,.25), 0 0 80px rgba(255,107,157,.15);
  transition:transform 4s cubic-bezier(.17,.67,.12,.99); }
.wheel-pointer {
  position:absolute; top:-18px; left:50%; transform:translateX(-50%);
  width:0; height:0;
  border-left:14px solid transparent; border-right:14px solid transparent;
  border-top:28px solid #ffd700;
  filter:drop-shadow(0 0 8px rgba(255,215,0,.8));
  z-index:2;
}
.wheel-prize-reveal {
  display:none; text-align:center; padding:16px 24px;
  background:var(--surface); border-radius:18px; border:2px solid; max-width:380px; width:100%;
  animation:modal-in .4s cubic-bezier(.34,1.56,.64,1);
}
.wheel-prize-reveal.shown { display:block; }
.wheel-prize-icon { font-size:42px; display:block; margin-bottom:6px; }
.wheel-prize-name { font-size:20px; font-weight:900; margin-bottom:6px; }
.wheel-prize-desc { color:var(--text-dim); font-size:13px; margin-bottom:14px; line-height:1.6; }

.wheel-question-box { width:100%; max-width:420px; background:var(--surface);
  border-radius:16px; padding:16px; border:2px solid rgba(245,158,11,.4);
  display:none; animation:modal-in .4s cubic-bezier(.34,1.56,.64,1); }
.wheel-question-box.shown { display:block; }
.wheel-q-text { font-size:17px; font-weight:700; line-height:1.5; margin-bottom:12px; }
.wheel-answer-box { background:rgba(0,212,170,.08); border:1px solid rgba(0,212,170,.2);
  border-radius:10px; padding:10px 14px; display:none; }
.wheel-answer-box.shown { display:block; animation:fade-up .3s ease; }
.wheel-actions { display:flex; gap:10px; flex-wrap:wrap; justify-content:center; margin-top:12px; }
.wheel-btn { padding:11px 22px; border-radius:12px; border:none; font-family:'Cairo',sans-serif;
  font-size:14px; font-weight:700; cursor:pointer; transition:all .2s; }
.wheel-btn:hover:not(:disabled) { filter:brightness(1.15); transform:translateY(-2px); }
.wheel-btn-spin { background:linear-gradient(135deg,#f59e0b,#ffd700); color:#000; }
.wheel-btn-reveal { background:var(--surface2); border:1px solid var(--border); color:var(--text); }
.wheel-judge-row { display:grid; grid-template-columns:1fr 1fr; gap:10px; width:100%; max-width:420px; }
.wheel-judge-btn { padding:13px; border-radius:12px; border:2px solid; background:transparent;
  font-family:'Cairo',sans-serif; font-size:13px; font-weight:700; cursor:pointer; transition:all .2s; }
.wheel-judge-btn:hover { transform:scale(1.03); filter:brightness(1.2); }

.wheel-player-pick { width:100%; max-width:420px; background:var(--surface); border-radius:14px; padding:16px; border:2px solid #a855f7; display:none; }
.wheel-player-pick.shown { display:block; animation:modal-in .4s cubic-bezier(.34,1.56,.64,1); }
.wheel-player-pick-title { font-size:14px; font-weight:700; color:#a855f7; margin-bottom:12px; text-align:center; }
.wheel-player-btn { width:100%; padding:10px 14px; background:var(--surface2); border:1px solid var(--border); border-radius:10px; color:var(--text); font-family:'Cairo',sans-serif; font-size:14px; cursor:pointer; transition:all .2s; margin-bottom:8px; text-align:center; }
.wheel-player-btn:hover { border-color:#a855f7; background:rgba(168,85,247,.1); color:#a855f7; font-weight:700; }

/* ========== FPL CARD STYLE ========== */
.fpl-card {
  background: linear-gradient(135deg, #37003c 0%, #1a001d 100%);
  border: 2px solid #00ff85;
  border-radius: 20px;
  padding: 24px;
  margin: 20px auto 0;
  color: white;
  box-shadow: 0 15px 35px rgba(0, 255, 133, 0.15), inset 0 0 20px rgba(2, 239, 255, 0.1);
  position: relative;
  overflow: hidden;
  font-family: 'Tajawal', sans-serif;
  max-width: 400px;
  animation: fpl-card-in 0.5s cubic-bezier(0.34, 1.56, 0.64, 1);
  direction: ltr; /* لضمان ظهور الأرقام والكلمات الإنجليزية بشكل سليم */
}
@keyframes fpl-card-in {
  from { transform: scale(0.8) translateY(20px); opacity: 0; }
  to { transform: scale(1) translateY(0); opacity: 1; }
}
/* تأثير اللمعان على الكارت */
.fpl-card::after {
  content: ''; position: absolute; top: -50%; left: -50%; width: 200%; height: 200%;
  background: linear-gradient(to right, rgba(255,255,255,0) 0%, rgba(255,255,255,0.05) 50%, rgba(255,255,255,0) 100%);
  transform: rotate(30deg);
  animation: fpl-shimmer 4s infinite linear;
  pointer-events: none;
}
@keyframes fpl-shimmer {
  0% { transform: translateX(-100%) rotate(30deg); }
  100% { transform: translateX(100%) rotate(30deg); }
}
.fpl-header {
  display: flex; justify-content: space-between; align-items: center;
  border-bottom: 1px solid rgba(255, 255, 255, 0.15);
  padding-bottom: 12px; margin-bottom: 20px;
}
.fpl-season {
  background: #02efff; color: #37003c; padding: 4px 12px;
  border-radius: 14px; font-weight: 900; font-size: 13px; letter-spacing: 1px;
}
.fpl-pos {
  font-size: 18px; font-weight: 900; color: #eaeaeb;
  background: rgba(255,255,255,0.1); padding: 4px 12px; border-radius: 8px;
}
.fpl-total-pts { text-align: center; margin-bottom: 24px; position: relative; }
.fpl-pts-val {
  font-size: 72px; font-weight: 900; color: #00ff85; line-height: 1;
  text-shadow: 0 0 25px rgba(0, 255, 133, 0.6);
}
.fpl-pts-lbl {
  font-size: 14px; color: #02efff; font-weight: 700;
  text-transform: uppercase; letter-spacing: 3px; margin-top: 4px;
}
.fpl-stats-grid {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px;
}
.fpl-stat-box {
  background: rgba(255, 255, 255, 0.05); padding: 12px 8px;
  border-radius: 12px; text-align: center;
  border: 1px solid rgba(255, 255, 255, 0.08);
  transition: transform 0.2s;
}
.fpl-stat-box:hover { transform: translateY(-3px); background: rgba(255, 255, 255, 0.1); border-color: #00ff85; }
.fpl-stat-val { font-size: 20px; font-weight: 900; color: #fff; }
.fpl-stat-lbl { font-size: 10px; color: #02efff; margin-top: 5px; font-weight: 700; text-transform: uppercase; letter-spacing: 1px; }

/* ========== ULTIMATE TEAM CARD STYLE ========== */
.fut-card {
  background: linear-gradient(135deg, #f9d976 0%, #e9b646 30%, #fff2a8 50%, #e9b646 70%, #f9d976 100%);
  border: 2px solid #fff;
  border-radius: 12px;
  width: 240px;
  height: 360px; /* طول الكارت عشان يكون مستطيل زي الحقيقي */
  margin: 20px auto 0;
  color: #3e2804;
  box-shadow: 0 15px 35px rgba(0,0,0,0.4), inset 0 0 15px rgba(255,255,255,0.6);
  font-family: 'Arial', sans-serif;
  position: relative;
  text-transform: uppercase;
  animation: fut-card-in 0.5s cubic-bezier(0.34, 1.56, 0.64, 1);
  direction: ltr;
  overflow: hidden;
}

@keyframes fut-card-in {
  from { transform: scale(0.6) rotate(-5deg); opacity: 0; }
  to { transform: scale(1) rotate(0deg); opacity: 1; }
}

/* الشريط العلوي لاسم النسخة */
.fut-version {
  text-align: center; font-size: 15px; font-weight: 900; letter-spacing: 2px;
  padding: 6px 0; background: rgba(0,0,0,0.08); border-bottom: 1px solid rgba(0,0,0,0.1);
}

/* العمود الأيسر (التقييم، المركز، العلم، النادي) */
.fut-top-left {
  position: absolute; top: 45px; left: 25px;
  display: flex; flex-direction: column; align-items: center; gap: 4px;
}
.fut-ovr { font-size: 40px; font-weight: 900; line-height: 1; }
.fut-pos { font-size: 16px; font-weight: 700; line-height: 1; margin-bottom: 5px; }
.fut-nation { font-size: 28px; line-height: 1; filter: drop-shadow(0 2px 3px rgba(0,0,0,0.3)); }
.fut-club img { width: 32px; height: 32px; object-fit: contain; filter: drop-shadow(0 2px 3px rgba(0,0,0,0.3)); margin-top: 4px; }
.fut-club-fallback { font-size: 10px; font-weight: 900; text-align: center; line-height: 1.1; margin-top: 5px; width: 40px; word-wrap: break-word;}

/* شبكة الطاقات في الأسفل */
.fut-stats {
  position: absolute; bottom: 25px; left: 50%; transform: translateX(-50%);
  width: 85%; display: grid; grid-template-columns: 1fr 1fr; gap: 6px 15px;
  padding-top: 12px; border-top: 2px solid rgba(62, 40, 4, 0.2);
}
.fut-stat-item { display: flex; align-items: center; gap: 8px; font-size: 17px; font-weight: 800; }
.fut-stat-val { width: 28px; text-align: right; }
.fut-stat-name { font-weight: 400; font-size: 15px; }

/* --- تصميم لعبة التشكيلات --- */
/* ===== PITCH DESIGN ===== */
.pitch {
  width: 100%; max-width: 650px;
  position: relative; margin: 12px auto; border-radius: 14px;
  overflow: hidden;
  border: 3px solid rgba(255,255,255,0.18);
  box-shadow: 0 20px 50px rgba(0,0,0,0.75), inset 0 0 80px rgba(0,0,0,0.25);
  background:
    repeating-linear-gradient(
      180deg,
      transparent 0px, transparent 36px,
      rgba(0,0,0,0.06) 36px, rgba(0,0,0,0.06) 72px
    ),
    linear-gradient(180deg, #1a5c1f 0%, #236b28 30%, #2d8a32 50%, #236b28 70%, #1a5c1f 100%);
  display: flex; flex-direction: column; justify-content: space-evenly;
  padding: 8px 4px;
  min-height: 420px;
}
.pitch-markings {
  position: absolute; inset: 0; pointer-events: none; z-index: 1;
}
/* خط المنتصف */
.pitch-markings::before {
  content: ''; position: absolute; top: 50%; left: 4%; right: 4%;
  height: 1.5px; background: rgba(255,255,255,0.28); transform: translateY(-50%);
}
/* دائرة المنتصف */
.pitch-markings::after {
  content: ''; position: absolute; top: 50%; left: 50%;
  width: 88px; height: 88px; border: 1.5px solid rgba(255,255,255,0.28);
  border-radius: 50%; transform: translate(-50%, -50%);
}
/* منطقة جزاء أعلى */
.pitch-box-top {
  position: absolute; top: 0; left: 28%; right: 28%;
  height: 36px; border: 1.5px solid rgba(255,255,255,0.28);
  border-top: none; z-index: 1; pointer-events: none;
}
/* منطقة جزاء أسفل */
.pitch-box-bottom {
  position: absolute; bottom: 0; left: 28%; right: 28%;
  height: 36px; border: 1.5px solid rgba(255,255,255,0.28);
  border-bottom: none; z-index: 1; pointer-events: none;
}
/* نقطة الجزاء العليا */
.pitch-dot-top {
  position: absolute; top: 44px; left: 50%; width: 4px; height: 4px;
  background: rgba(255,255,255,0.35); border-radius: 50%;
  transform: translateX(-50%); z-index: 1; pointer-events: none;
}
/* نقطة الجزاء السفلية */
.pitch-dot-bottom {
  position: absolute; bottom: 44px; left: 50%; width: 4px; height: 4px;
  background: rgba(255,255,255,0.35); border-radius: 50%;
  transform: translateX(-50%); z-index: 1; pointer-events: none;
}
.pitch-line {
  display: flex; justify-content: space-around; align-items: center;
  width: 100%; z-index: 2; position: relative; padding: 2px 10px;
}
/* ===== PLAYER SPOT ===== */
.player-spot {
  display: flex; flex-direction: column; align-items: center;
  min-width: 54px; gap: 2px; transition: all 0.3s ease;
}
.player-shirt {
  width: 58px; height: 58px; position: relative;
  transition: all 0.4s cubic-bezier(.34,1.56,.64,1);
  filter: drop-shadow(0 3px 5px rgba(0,0,0,0.55));
}
.player-shirt svg { width: 100%; height: 100%; }
.shirt-body   { transition: fill 0.35s; }
.shirt-sleeve { transition: fill 0.35s; }
.shirt-collar { transition: fill 0.35s; }
.shirt-num {
  font-family: 'Tajawal', sans-serif; font-weight: 900; font-size: 14px;
  fill: #1a1a2e; text-anchor: middle; dominant-baseline: middle;
  pointer-events: none; user-select: none;
  filter: drop-shadow(0 1px 1px rgba(255,255,255,0.3));
}
.shirt-pos {
  font-family: 'Cairo', sans-serif; font-weight: 700; font-size: 7px;
  fill: rgba(255,255,255,0.7); text-anchor: middle; pointer-events: none;
}
.player-name {
  color: white; font-size: 9.5px; font-weight: 700; text-align: center;
  text-shadow: 0 1px 4px #000;
  opacity: 0; transform: translateY(5px); transition: all 0.4s;
  max-width: 64px; line-height: 1.3; white-space: normal;
  word-break: break-word;
  background: rgba(0,0,0,0.5); border-radius: 4px; padding: 2px 4px;
}
/* default: grey shirt */
.player-spot .shirt-body   { fill: #b0b0b0; }
.player-spot .shirt-sleeve { fill: #909090; }
.player-spot .shirt-collar { fill: #c8c8c8; }
/* revealed team 1: blue */
.player-spot.revealed-t1 .shirt-body   { fill: #4f8ef7; }
.player-spot.revealed-t1 .shirt-sleeve { fill: #2563d4; }
.player-spot.revealed-t1 .shirt-collar { fill: #7aaeff; }
.player-spot.revealed-t1 .player-shirt {
  filter: drop-shadow(0 0 10px rgba(79,142,247,0.85)) drop-shadow(0 3px 5px rgba(0,0,0,0.5));
  transform: scale(1.13);
}
.player-spot.revealed-t1 .player-name { opacity:1; transform:translateY(0); color:#c0daff; }
/* revealed team 2: orange-red */
.player-spot.revealed-t2 .shirt-body   { fill: #f7614f; }
.player-spot.revealed-t2 .shirt-sleeve { fill: #c9392a; }
.player-spot.revealed-t2 .shirt-collar { fill: #ff8575; }
.player-spot.revealed-t2 .player-shirt {
  filter: drop-shadow(0 0 10px rgba(247,97,79,0.85)) drop-shadow(0 3px 5px rgba(0,0,0,0.5));
  transform: scale(1.13);
}
.player-spot.revealed-t2 .player-name { opacity:1; transform:translateY(0); color:#ffc4bb; }
/* missed: dark grey */
.player-spot.missed .shirt-body   { fill: #3a3a3a; }
.player-spot.missed .shirt-sleeve { fill: #282828; }
.player-spot.missed .shirt-collar { fill: #444; }
.player-spot.missed .player-name  { opacity:1; transform:translateY(0); color:#ff6b9d; }
/* unknown number */
.player-spot .shirt-num.unknown { fill: rgba(60,60,60,0.9); font-size: 11px; }

/* ========== GOAL MAP ENGINE v2 ========== */
.goal-pitch-container {
    width: 100%; max-width: 340px; aspect-ratio: 1 / 1.3;
    background: repeating-linear-gradient(to right,#1a6624 0%,#1a6624 11.1%,#175e21 11.1%,#175e21 22.2%,#1a6624 22.2%,#1a6624 33.3%,#175e21 33.3%,#175e21 44.4%,#1a6624 44.4%,#1a6624 55.5%,#175e21 55.5%,#175e21 66.6%,#1a6624 66.6%,#1a6624 77.7%,#175e21 77.7%,#175e21 88.8%,#1a6624 88.8%,#1a6624 100%);
    border: 2px solid rgba(255,255,255,0.2); border-radius: 10px;
    position: relative; overflow: hidden; box-shadow: 0 10px 30px rgba(0,0,0,0.6);
}
svg.goal-svg { position:absolute; top:0; left:0; pointer-events:none; z-index:5; overflow:visible; }
canvas.gm-trail-canvas { position:absolute; inset:0; width:100%; height:100%; pointer-events:none; z-index:8; border-radius:10px; }
canvas.gm-conf-canvas  { position:absolute; inset:0; width:100%; height:100%; pointer-events:none; z-index:45; border-radius:10px; }
.goal-ball {
    position:absolute; width:12px; height:12px; background:white; border-radius:50%;
    transform:translate(-50%,-50%); z-index:20;
    box-shadow:0 0 9px rgba(255,255,255,.85); transition:none;
}
/* Player nodes */
.gm-pnode {
    position:absolute; width:28px; height:28px; border-radius:50%;
    transform:translate(-50%,-50%); z-index:15;
    display:flex; align-items:center; justify-content:center;
    font-size:11px; font-weight:900; color:white;
    border:2.5px solid white; pointer-events:none;
    transition:opacity .4s ease, box-shadow .3s;
    animation: gm-pop .25s cubic-bezier(.34,1.56,.64,1);
}
@keyframes gm-pop { from{transform:translate(-50%,-50%) scale(0.2)} to{transform:translate(-50%,-50%) scale(1)} }
.gm-pnode.gm-idle   { opacity:.4; box-shadow:none; border-color:rgba(255,255,255,.4); }
.gm-pnode.gm-active { opacity:1; }
.gm-pnode.gm-fading { opacity:0; box-shadow:none; }
.gm-pnode.gm-mystery { background:#991b1b !important; border-color:#ffd700 !important; box-shadow:0 0 18px rgba(239,68,68,.8) !important; font-size:16px !important; }
.gm-pname {
    position:absolute; background:rgba(0,0,0,.88); color:white;
    padding:2px 7px; border-radius:4px; font-size:9.5px; font-weight:700;
    white-space:nowrap; z-index:16; pointer-events:none;
    transform:translate(-50%,-200%); transition:opacity .3s;
}
.gm-pname.gm-mystery { background:#7f1d1d; border:1px solid #ffd700; color:#ffd700; font-size:11px; padding:3px 10px; }
/* Ring flash on shot */
@keyframes gm-ring { 0%{transform:translate(-50%,-50%) scale(1);opacity:.9} 100%{transform:translate(-50%,-50%) scale(6);opacity:0} }
.gm-ring { position:absolute; width:14px; height:14px; border:2px solid white; border-radius:50%;
    transform:translate(-50%,-50%); z-index:25; animation:gm-ring .5s ease-out forwards; }
/* Goal overlay */
.gm-goal-overlay { position:absolute; inset:0; background:rgba(0,0,0,.82); display:none;
    flex-direction:column; align-items:center; justify-content:center;
    z-index:50; border-radius:8px; gap:5px; }
@keyframes gm-gw { from{transform:scale(.15) rotate(-20deg);opacity:0} to{transform:scale(1);opacity:1} }
@keyframes gm-fu { from{opacity:0;transform:translateY(10px)} to{opacity:1;transform:translateY(0)} }
.gm-goal-word { font-size:50px; font-weight:900; color:#ffd700; letter-spacing:6px; animation:gm-gw .55s cubic-bezier(.34,1.56,.64,1) both; }
.gm-goal-name { font-size:22px; font-weight:900; color:white; animation:gm-fu .4s ease .35s both; text-align:center; padding:0 10px; }
.gm-goal-sub  { font-size:13px; color:rgba(255,255,255,.7); animation:gm-fu .4s ease .55s both; font-weight:600; letter-spacing:1px; }
/* Progress dots */
.gm-dots-row { display:flex; align-items:center; justify-content:space-between; width:100%; max-width:340px; }
.gm-dots-lbl { font-size:10.5px; color:var(--text-dim); }
.gm-dots { display:flex; gap:4px; }
.gm-dot { width:7px; height:7px; border-radius:50%; background:var(--surface2); border:1px solid rgba(255,255,255,.1); transition:all .3s; }
.gm-dot.gm-dot-act { background:#ffd700; border-color:#ffd700; box-shadow:0 0 5px #ffd700; transform:scale(1.3); }
.gm-dot.gm-dot-dn  { background:var(--accent); border-color:var(--accent); }
/* Legend */
.gm-legend { display:flex; gap:16px; font-size:10.5px; color:var(--text-dim); font-weight:600; }
.gm-legend-item { display:flex; align-items:center; gap:5px; }
.gm-ld { width:20px; height:2px; border-bottom:2px dashed rgba(255,255,255,.6); }
.gm-lc { width:20px; height:3px; background:#ffd700; border-radius:1px; }
.gm-ls { width:20px; height:4px; background:#ef4444; border-radius:2px; }
/* legacy aliases - keep for backward compat */
.legend-container { display:flex; justify-content:center; gap:20px; font-size:13px; font-weight:bold; color:#ddd; margin-bottom:10px; }
.legend-item { display:flex; align-items:center; gap:5px; }
.line-dash { width:20px; height:3px; background:transparent; border-bottom:3px dashed #fff; }
.line-solid-y { width:20px; height:3px; background:#ffd700; }
.line-solid-r { width:20px; height:4px; background:#ef4444; }

/* ══════════════════════════════════════════ GOAL SORT ══ */
#goal-sort-ui{display:none;width:100%;flex-direction:column;align-items:center;gap:10px;margin-top:10px;margin-bottom:8px;user-select:none;}

/* header */
.gs-match-header{
  width:100%;border-radius:14px;padding:10px 16px;text-align:center;
  background:linear-gradient(135deg,rgba(108,99,255,.13),rgba(255,107,157,.08));
  border:1px solid rgba(108,99,255,.25);
  box-shadow:0 4px 20px rgba(108,99,255,.12), inset 0 1px 0 rgba(255,255,255,.06);
  backdrop-filter:blur(8px);
}
.gs-match-title{font-size:15px;font-weight:800;color:white;margin-bottom:4px;letter-spacing:.3px;}
.gs-match-meta{font-size:11px;color:#aaa;display:flex;align-items:center;justify-content:center;gap:10px;flex-wrap:wrap;}
.gs-score-badge{
  background:rgba(0,212,170,.12);border:1px solid rgba(0,212,170,.35);
  color:#00d4aa;border-radius:10px;padding:2px 10px;font-size:12px;font-weight:800;
  box-shadow:0 0 8px rgba(0,212,170,.15);
}

/* hint */
.gs-hint{
  font-size:11.5px;color:var(--text-dim);text-align:center;padding:3px 0;
  display:flex;align-items:center;justify-content:center;gap:6px;
}
.gs-hint::before,.gs-hint::after{content:'';flex:1;height:1px;background:linear-gradient(90deg,transparent,rgba(108,99,255,.3),transparent);}

/* drop zone ghost */
#gs-drop-zone{
  height:0;overflow:hidden;transition:height .2s cubic-bezier(.4,0,.2,1);
  background:linear-gradient(135deg,rgba(108,99,255,.06),rgba(255,107,157,.04));
  border:2px dashed rgba(108,99,255,.4);border-radius:12px;
  display:flex;align-items:center;justify-content:center;
  color:rgba(108,99,255,.5);font-size:12px;font-weight:700;
}
#gs-drop-zone.active{height:62px;}

/* list */
#gs-list{width:100%;display:flex;flex-direction:column;gap:6px;padding:2px 0;position:relative;}

/* card */
.gs-card{
  display:flex;align-items:center;gap:10px;
  background:rgba(26,26,38,.7);
  border:1.5px solid rgba(42,42,62,.8);
  border-radius:13px;padding:9px 13px;
  cursor:grab;
  transition:border-color .18s,box-shadow .18s,transform .18s,background .18s,opacity .18s;
  touch-action:none;position:relative;will-change:transform;
  backdrop-filter:blur(6px);
}
.gs-card::before{
  content:'';position:absolute;inset:0;border-radius:13px;opacity:0;
  background:linear-gradient(135deg,rgba(108,99,255,.08),rgba(255,107,157,.05));
  transition:opacity .18s;pointer-events:none;
}
.gs-card:hover::before{opacity:1;}
.gs-card:hover{border-color:rgba(108,99,255,.4);transform:translateY(-1px);box-shadow:0 4px 16px rgba(108,99,255,.12);}
.gs-card:active{cursor:grabbing;}

/* dragging state */
.gs-card.gs-dragging{
  border-color:var(--accent) !important;
  box-shadow:0 12px 40px rgba(108,99,255,.55),0 0 0 1px rgba(108,99,255,.3);
  transform:scale(1.04) translateY(-2px) rotate(.4deg) !important;
  z-index:999;opacity:.95;
  background:rgba(108,99,255,.12) !important;
}

/* over (where it will drop) */
.gs-card.gs-over{
  border-color:rgba(108,99,255,.5) !important;
  background:rgba(108,99,255,.06) !important;
  box-shadow:0 0 0 3px rgba(108,99,255,.15) inset;
}

/* result states */
.gs-card.gs-correct{
  border-color:#00d4aa !important;
  background:rgba(0,212,170,.08) !important;
  animation:gs-correct-pop .5s cubic-bezier(.34,1.56,.64,1);
}
.gs-card.gs-wrong{
  border-color:#ef4444 !important;
  background:rgba(239,68,68,.08) !important;
  animation:gs-shake .42s ease;
}

@keyframes gs-correct-pop{
  0%{transform:scale(1)}
  35%{transform:scale(1.05)}
  65%{transform:scale(.98)}
  100%{transform:scale(1)}
}
@keyframes gs-shake{
  0%,100%{transform:translateX(0)}
  18%{transform:translateX(-8px)}
  36%{transform:translateX(8px)}
  54%{transform:translateX(-5px)}
  72%{transform:translateX(4px)}
  86%{transform:translateX(-2px)}
}

/* rank badge */
.gs-rank{
  min-width:30px;height:30px;border-radius:50%;
  background:rgba(42,42,62,.8);
  border:1.5px solid rgba(60,60,90,.9);
  display:flex;align-items:center;justify-content:center;
  font-size:13px;font-weight:800;color:var(--text-dim);
  flex-shrink:0;transition:all .3s;font-family:'Cairo',sans-serif;
}
.gs-card.gs-correct .gs-rank{background:#0d3d2e;color:#4ade80;border-color:#00d4aa;}
.gs-card.gs-wrong .gs-rank{background:#3d0d0d;color:#f87171;border-color:#ef4444;}

/* info */
.gs-info{flex:1;min-width:0;}
.gs-scorer{font-size:14px;font-weight:800;color:var(--text);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.gs-assister{font-size:11px;color:var(--text-dim);margin-top:2px;}
.gs-team-badge{
  font-size:10px;font-weight:700;padding:2px 9px;border-radius:8px;
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis;
  max-width:130px;display:inline-block;margin-top:3px;
}

/* minute display */
.gs-minute{
  min-width:50px;text-align:center;font-size:18px;font-weight:900;
  color:rgba(120,120,160,.6);flex-shrink:0;
  transition:color .3s,text-shadow .3s;
  font-family:'Cairo',sans-serif;
}
.gs-minute.gs-revealed{
  color:#f0b429;
  text-shadow:0 0 12px rgba(240,180,41,.5);
  animation:gs-min-pop .55s cubic-bezier(.34,1.56,.64,1);
}
@keyframes gs-min-pop{
  0%{transform:scale(.2) rotate(-10deg);opacity:0}
  50%{transform:scale(1.3) rotate(2deg);opacity:1}
  75%{transform:scale(.95) rotate(0deg)}
  100%{transform:scale(1);opacity:1}
}

/* handle */
.gs-handle{
  font-size:16px;color:rgba(60,60,90,.9);cursor:grab;
  padding:0 3px;flex-shrink:0;transition:color .2s;
  display:flex;flex-direction:column;gap:2px;align-items:center;
}
.gs-handle-dot{width:4px;height:4px;border-radius:50%;background:currentColor;}
.gs-card:hover .gs-handle{color:rgba(108,99,255,.7);}

/* moving card (FLIP animation) */
.gs-card.gs-moving{transition:transform .5s cubic-bezier(.34,.05,.2,1.1);pointer-events:none;}

/* result banner */
#gs-result{
  display:none;width:100%;text-align:center;
  font-size:14px;font-weight:700;padding:10px 14px;border-radius:12px;
  animation:gs-result-enter .4s cubic-bezier(.34,1.56,.64,1);
}
@keyframes gs-result-enter{0%{opacity:0;transform:translateY(8px) scale(.96)}100%{opacity:1;transform:none}}
#gs-result.gs-full-correct{display:block;background:linear-gradient(135deg,rgba(0,212,170,.12),rgba(0,212,170,.06));border:1px solid rgba(0,212,170,.35);color:#00d4aa;box-shadow:0 0 20px rgba(0,212,170,.1);}
#gs-result.gs-partial{display:block;background:linear-gradient(135deg,rgba(240,180,41,.1),rgba(240,180,41,.05));border:1px solid rgba(240,180,41,.35);color:#f0b429;box-shadow:0 0 20px rgba(240,180,41,.08);}
#gs-result.gs-all-wrong{display:block;background:linear-gradient(135deg,rgba(239,68,68,.1),rgba(239,68,68,.05));border:1px solid rgba(239,68,68,.3);color:#ef4444;}

/* ══════════════════════════════════════ JERSEY NUMBER ══ */
#jersey-number-ui{display:none;width:100%;flex-direction:column;align-items:center;gap:14px;margin-top:8px;padding:4px 0;}
.jn-context{
  width:100%;text-align:center;
  background:linear-gradient(135deg,rgba(108,99,255,.1),rgba(255,107,157,.06));
  border:1px solid rgba(108,99,255,.2);border-radius:12px;padding:10px 16px;
}
.jn-context-team{font-size:16px;font-weight:900;color:white;letter-spacing:.5px;}
.jn-context-season{font-size:12px;color:var(--text-dim);margin-top:3px;}
.jn-jersey-wrap{position:relative;width:170px;height:190px;cursor:default;}
.jn-jersey-svg{width:100%;height:100%;filter:drop-shadow(0 12px 28px rgba(0,0,0,.55));}
.jn-number-area{
  position:absolute;top:42%;left:50%;transform:translate(-50%,-50%);
  font-family:'Cairo',sans-serif;font-size:54px;font-weight:900;
  color:rgba(255,255,255,.15);
  transition:all .5s cubic-bezier(.34,1.56,.64,1);
  text-shadow:none;pointer-events:none;
  letter-spacing:-2px;
}
.jn-number-area.revealed{
  color:white;
  text-shadow:0 2px 0 rgba(0,0,0,.35),0 0 20px rgba(255,255,255,.3);
  animation:jn-num-pop .65s cubic-bezier(.34,1.56,.64,1);
}
@keyframes jn-num-pop{
  0%{transform:translate(-50%,-50%) scale(0) rotate(-15deg);opacity:0}
  55%{transform:translate(-50%,-50%) scale(1.25) rotate(3deg);opacity:1}
  78%{transform:translate(-50%,-50%) scale(.92) rotate(-1deg)}
  100%{transform:translate(-50%,-50%) scale(1) rotate(0deg)}
}
.jn-name-bar{
  position:absolute;bottom:10%;left:50%;transform:translateX(-50%);
  font-family:'Cairo',sans-serif;font-size:11px;font-weight:800;
  color:rgba(255,255,255,.8);letter-spacing:2px;text-transform:uppercase;
  white-space:nowrap;max-width:130px;overflow:hidden;text-overflow:ellipsis;text-align:center;
}
.jn-question-mark{
  font-family:'Cairo',sans-serif;font-size:54px;font-weight:900;
  color:rgba(255,255,255,.2);
  transition:opacity .3s,transform .3s;
}
.jn-question-mark.hidden{opacity:0;transform:scale(.5);}
.jn-hint{font-size:12px;color:var(--text-dim);text-align:center;}



/* ========== LEADERBOARD PAGE ========== */
#leaderboard-page { min-height:100vh; padding:40px 20px; max-width:900px; margin:0 auto; }
#leaderboard-page.active { display:block !important; }
.lb-header { text-align:center; margin-bottom:32px; }
.lb-header h2 { font-size:32px; font-weight:900; background:linear-gradient(135deg,var(--gold),#ffaa00); -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text; }
.lb-header p { color:var(--text-dim); font-size:14px; margin-top:6px; }
.lb-list { display:flex; flex-direction:column; gap:12px; margin-bottom:32px; }
.lb-card {
  background:var(--surface); border:1px solid var(--border); border-radius:18px;
  padding:18px 20px; cursor:pointer; transition:all .25s; position:relative; overflow:hidden;
  display:grid; grid-template-columns:auto 1fr auto; align-items:center; gap:16px;
}
.lb-card:hover { border-color:var(--gold); transform:translateY(-2px); box-shadow:0 8px 28px rgba(255,215,0,.15); }
.lb-card::before { content:''; position:absolute; top:0; left:0; right:0; height:2px; background:linear-gradient(90deg,var(--gold),#ffaa00); opacity:0; transition:opacity .25s; }
.lb-card:hover::before { opacity:1; }
.lb-rank { font-size:28px; font-weight:900; font-family:'Tajawal',sans-serif; color:var(--text-dim); min-width:36px; text-align:center; }
.lb-rank.gold   { color:var(--gold); text-shadow:0 0 10px rgba(255,215,0,.4); }
.lb-rank.silver { color:#c0c0c0; }
.lb-rank.bronze { color:#cd7f32; }
.lb-info { display:flex; flex-direction:column; gap:4px; }
.lb-teams { font-size:15px; font-weight:700; color:var(--text); }
.lb-teams span.t1c { color:var(--team1); } .lb-teams span.t2c { color:var(--team2); }
.lb-meta { font-size:12px; color:var(--text-dim); display:flex; gap:10px; flex-wrap:wrap; }
.lb-cats { font-size:11px; color:var(--text-dim); margin-top:2px; }
.lb-score-col { text-align:center; }
.lb-top-score { font-size:30px; font-weight:900; font-family:'Tajawal',sans-serif; color:var(--gold); line-height:1; }
.lb-score-lbl { font-size:10px; color:var(--text-dim); margin-top:2px; }
.lb-winner-badge { display:inline-flex; align-items:center; gap:4px; background:rgba(255,215,0,.1); border:1px solid rgba(255,215,0,.3); border-radius:20px; padding:2px 10px; font-size:11px; font-weight:700; color:var(--gold); }
.lb-empty { text-align:center; padding:60px 20px; color:var(--text-dim); font-size:15px; }

/* Match Detail Overlay */
#match-detail-overlay {
  display:none; position:fixed; inset:0; z-index:1400;
  background:rgba(0,0,0,.85); backdrop-filter:blur(10px);
  overflow-y:auto; padding:20px;
}
#match-detail-overlay.open { display:flex; align-items:flex-start; justify-content:center; }
.md-box {
  background:var(--surface); border-radius:24px; padding:28px; width:100%; max-width:700px;
  border:1px solid var(--border); box-shadow:0 20px 60px rgba(0,0,0,.5);
  animation:modal-in .35s cubic-bezier(.34,1.56,.64,1); margin:auto;
}
.md-close { float:left; background:transparent; border:1px solid var(--border); color:var(--text-dim); border-radius:8px; padding:5px 12px; cursor:pointer; font-size:13px; font-family:'Cairo'; transition:all .2s; }
.md-close:hover { border-color:var(--accent2); color:var(--accent2); }
.md-score-banner { display:flex; align-items:center; justify-content:center; gap:16px; margin:20px 0; padding:20px; background:var(--surface2); border-radius:16px; }
.md-team-score { text-align:center; }
.md-team-name-s { font-size:13px; font-weight:700; margin-bottom:4px; }
.md-score-big { font-size:52px; font-weight:900; font-family:'Tajawal',sans-serif; line-height:1; }
.md-vs { font-size:20px; color:var(--border); font-weight:300; }
.md-section { margin-bottom:20px; }
.md-section h4 { font-size:12px; color:var(--text-dim); letter-spacing:2px; text-transform:uppercase; margin-bottom:12px; padding-right:10px; border-right:3px solid var(--accent); }
.md-mvp-card { background:linear-gradient(135deg,rgba(255,215,0,.1),rgba(255,170,0,.05)); border:1px solid rgba(255,215,0,.25); border-radius:14px; padding:16px; text-align:center; }
.md-players-grid { display:grid; grid-template-columns:1fr 1fr; gap:10px; }
.md-team-col { background:var(--surface2); border-radius:12px; padding:14px; }
.md-team-col.t1 { border-top:2px solid var(--team1); }
.md-team-col.t2 { border-top:2px solid var(--team2); }
.md-team-col-name { font-size:11px; font-weight:700; margin-bottom:8px; }
.t1 .md-team-col-name { color:var(--team1); } .t2 .md-team-col-name { color:var(--team2); }
.md-player-row { display:flex; justify-content:space-between; align-items:center; padding:5px 0; border-bottom:1px solid rgba(255,255,255,.04); font-size:13px; }
.md-player-row:last-child { border-bottom:none; }
.md-cats-row { display:flex; flex-wrap:wrap; gap:7px; }
.md-cat-chip { background:var(--surface2); border:1px solid var(--border); border-radius:20px; padding:4px 12px; font-size:12px; color:var(--text-dim); }
.md-date { font-size:12px; color:var(--text-dim); text-align:center; margin-bottom:16px; }

/* ═══════════════════════════════════════════
   TIKI-TAKA-TOE OVERLAY
   ═══════════════════════════════════════════ */
#tiki-overlay {
  display:none; position:fixed; inset:0; z-index:1400;
  background:#04040e; flex-direction:column; overflow:hidden;
}
#tiki-overlay.tiki-open { display:flex; }
.tiki-header {
  display:grid; grid-template-columns:1fr auto 1fr; align-items:center;
  padding:10px 14px; background:rgba(10,10,15,.97);
  border-bottom:1px solid var(--border); flex-shrink:0;
}
.tiki-team { text-align:center; }
.tiki-team-name { font-size:11px; font-weight:700; letter-spacing:2px; text-transform:uppercase; }
.tiki-team-score { font-family:'Tajawal',sans-serif; font-size:36px; font-weight:900; line-height:1; transition:transform .3s; }
.tiki-ht1 .tiki-team-name  { color:var(--team1); }
.tiki-ht1 .tiki-team-score { color:var(--team1); text-shadow:0 0 16px rgba(79,142,247,.4); }
.tiki-ht2 .tiki-team-name  { color:var(--team2); }
.tiki-ht2 .tiki-team-score { color:var(--team2); text-shadow:0 0 16px rgba(247,97,79,.4); }
.tiki-center-col { text-align:center; }
.tiki-logo-txt {
  font-family:'Tajawal',sans-serif; font-size:13px; font-weight:900;
  background:linear-gradient(135deg,var(--accent),var(--accent2));
  -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;
}
.tiki-turn-pill {
  font-size:10px; font-weight:700; padding:3px 12px; border-radius:20px;
  display:inline-block; margin-top:3px; transition:all .3s; white-space:nowrap;
}
.tiki-turn-pill.tt1 { background:rgba(79,142,247,.15); color:var(--team1); border:1px solid rgba(79,142,247,.4); }
.tiki-turn-pill.tt2 { background:rgba(247,97,79,.15);  color:var(--team2); border:1px solid rgba(247,97,79,.4); }
.tiki-loading {
  flex:1; display:flex; flex-direction:column; align-items:center;
  justify-content:center; gap:14px; color:var(--text-dim);
}
.tiki-loading-spin {
  width:44px; height:44px; border:3px solid rgba(108,99,255,.2);
  border-top-color:var(--accent); border-radius:50%;
  animation:tiki-spin .8s linear infinite;
}
@keyframes tiki-spin { to { transform:rotate(360deg); } }
.tiki-game-area {
  flex:1; display:none; flex-direction:column; position:relative; overflow:hidden;
}
.tiki-grid-wrap {
  flex:1; display:flex; align-items:center; justify-content:center;
  padding:8px 8px 4px; overflow:auto;
}
.tiki-grid {
  display:grid;
  grid-template-columns: 64px repeat(3,1fr);
  grid-template-rows:    64px repeat(3,1fr);
  gap:5px; width:100%; max-width:560px;
}
.tiki-corner {
  display:flex; align-items:center; justify-content:center;
  font-size:22px; opacity:.25;
}
.tiki-cat-hdr {
  background:var(--surface); border:1px solid var(--border); border-radius:10px;
  display:flex; flex-direction:column; align-items:center;
  justify-content:center; padding:4px 2px; gap:1px; position:relative; overflow:hidden;
}
.tiki-cat-hdr::before {
  content:''; position:absolute; top:0; left:0; right:0; height:2px; border-radius:10px 10px 0 0;
}
.tiki-cat-hdr.ttype-club::before         { background:linear-gradient(90deg,var(--accent),#8b83ff); }
.tiki-cat-hdr.ttype-nation::before       { background:linear-gradient(90deg,var(--accent3),#00b894); }
.tiki-cat-hdr.ttype-manager::before      { background:linear-gradient(90deg,var(--accent2),#e84393); }
.tiki-cat-hdr.ttype-domestic_league::before { background:linear-gradient(90deg,var(--gold),#f59e0b); }
.tiki-cat-hdr.ttype-continental::before  { background:linear-gradient(90deg,#a78bfa,#7c3aed); }
.tiki-cat-hdr.ttype-international::before{ background:linear-gradient(90deg,#34d399,#059669); }
.tiki-cat-hdr.ttype-individual::before   { background:linear-gradient(90deg,var(--gold),#ef4444); }
.tiki-cat-emoji { font-size:15px; line-height:1; }
.tiki-cat-label { font-size:8px; font-weight:700; text-align:center; line-height:1.3; color:var(--text); }

/* ── TOOLTIP for category headers ── */
.tiki-cat-hdr { position:relative; cursor:help; }
.tiki-tooltip {
  position:fixed; z-index:9999; pointer-events:none;
  background:rgba(18,18,26,.97); border:1px solid rgba(108,99,255,.5);
  border-radius:10px; padding:8px 12px; max-width:220px;
  font-size:11px; color:var(--text); line-height:1.5;
  box-shadow:0 8px 24px rgba(0,0,0,.6); backdrop-filter:blur(8px);
  opacity:0; transition:opacity .15s; white-space:normal; text-align:center;
}
.tiki-tooltip.tt-show { opacity:1; }
.tiki-tooltip-title { font-weight:800; font-size:12px; margin-bottom:4px; color:var(--accent); display:block; }
.tiki-tooltip-badge {
  display:inline-block; margin-top:4px; font-size:9px; font-weight:700;
  padding:2px 6px; border-radius:6px; background:rgba(108,99,255,.25); color:var(--accent);
}
/* question mark icon on cat headers */
.tiki-cat-q { 
  position:absolute; top:2px; left:2px; width:14px; height:14px; border-radius:50%;
  background:rgba(108,99,255,.25); color:var(--accent); font-size:8px; font-weight:900;
  display:flex; align-items:center; justify-content:center; line-height:1;
}
/* tooltip for taken cells */
.tiki-cell-taken-info {
  position:absolute; top:2px; right:2px; font-size:8px; 
  color:rgba(255,255,255,.3); pointer-events:none;
}
.tiki-cell {
  background:rgba(255,255,255,.02); border:1.5px dashed rgba(255,255,255,.1);
  border-radius:10px; display:flex; flex-direction:column; align-items:center;
  justify-content:center; padding:3px; gap:2px; cursor:pointer;
  transition:all .2s; position:relative; overflow:hidden; min-height:66px;
}
.tiki-cell:hover:not(.tiki-taken) {
  border-color:rgba(108,99,255,.55); background:rgba(108,99,255,.07); transform:scale(1.04);
}
.tiki-cell.tiki-taken { cursor:default; }
.tiki-cell.tiki-tk1   { background:rgba(79,142,247,.12); border:1.5px solid rgba(79,142,247,.4); }
.tiki-cell.tiki-tk2   { background:rgba(247,97,79,.12);  border:1.5px solid rgba(247,97,79,.4); }
.tiki-cell-mark { font-family:'Tajawal',sans-serif; font-size:28px; font-weight:900; line-height:1; }
.tiki-tk1 .tiki-cell-mark { color:var(--team1); }
.tiki-tk2 .tiki-cell-mark { color:var(--team2); }
.tiki-cell-player { font-size:7.5px; font-weight:700; text-align:center; line-height:1.3; color:var(--text-dim); max-width:92%; }
.tiki-cell.tiki-win-cell { animation:tiki-win-p 1s ease-in-out infinite; }
.tiki-tk1.tiki-win-cell { border-color:var(--team1)!important; background:rgba(79,142,247,.22)!important; }
.tiki-tk2.tiki-win-cell { border-color:var(--team2)!important; background:rgba(247,97,79,.22)!important; }
@keyframes tiki-win-p {
  0%,100%{box-shadow:none} 50%{box-shadow:0 0 18px rgba(255,215,0,.65),inset 0 0 10px rgba(255,215,0,.1);}
}
/* input bottom sheet */
.tiki-input-sheet {
  position:absolute; bottom:0; left:0; right:0;
  background:var(--surface); border-top:1px solid var(--border);
  border-radius:18px 18px 0 0; padding:16px 14px 24px; z-index:10;
  transform:translateY(100%); transition:transform .35s cubic-bezier(.34,1.56,.64,1);
}
.tiki-input-sheet.tiki-sheet-open { transform:translateY(0); }
.tiki-sheet-cats {
  display:grid; grid-template-columns:1fr 20px 1fr; gap:8px;
  align-items:center; margin-bottom:12px;
}
.tiki-sheet-cat {
  background:var(--surface2); border:1px solid var(--border); border-radius:10px;
  padding:7px 5px; text-align:center;
}
.tiki-sheet-cat .tse { font-size:17px; display:block; }
.tiki-sheet-cat .tsn { font-size:9.5px; font-weight:700; color:var(--text); line-height:1.3; }
.tiki-sheet-x { font-size:16px; font-weight:900; color:var(--text-dim); text-align:center; }
.tiki-sheet-prompt { font-size:12px; color:var(--text-dim); text-align:center; margin-bottom:10px; line-height:1.6; }
.tiki-sheet-prompt strong { color:var(--text); }
.tiki-player-inp {
  width:100%; background:var(--surface2); border:2px solid var(--border); border-radius:12px;
  padding:11px 14px; color:var(--text); font-family:'Cairo',sans-serif; font-size:16px; font-weight:700;
  outline:none; transition:border-color .3s; text-align:center; direction:rtl; margin-bottom:10px;
}
.tiki-player-inp:focus { border-color:var(--accent); }
.tiki-sheet-btns { display:grid; grid-template-columns:1fr 2fr; gap:9px; }
.tiki-btn-cancel {
  background:var(--surface2); border:1px solid var(--border); color:var(--text-dim);
  border-radius:10px; padding:11px; font-family:'Cairo',sans-serif; font-size:14px;
  font-weight:700; cursor:pointer; transition:all .2s;
}
.tiki-btn-cancel:hover { border-color:var(--accent2); color:var(--accent2); }
.tiki-btn-judge {
  background:linear-gradient(135deg,var(--accent),#8b83ff); border:none; color:#fff;
  border-radius:10px; padding:11px; font-family:'Cairo',sans-serif; font-size:15px; font-weight:700;
  cursor:pointer; transition:all .2s; box-shadow:0 4px 12px rgba(108,99,255,.4);
  display:flex; align-items:center; justify-content:center; gap:8px;
}
.tiki-btn-judge:disabled { opacity:.5; cursor:not-allowed; }
.tiki-j-spin {
  width:14px; height:14px; border:2px solid rgba(255,255,255,.3);
  border-top-color:#fff; border-radius:50%; animation:tiki-spin .7s linear infinite; display:none;
}
/* result overlay inside game-area */
.tiki-result-ov {
  position:absolute; inset:0; background:rgba(4,4,14,.92);
  display:none; flex-direction:column; align-items:center; justify-content:center;
  z-index:20; padding:24px; backdrop-filter:blur(6px);
}
.tiki-result-ov.tiki-res-show { display:flex; animation:tiki-fade-in .4s ease; }
@keyframes tiki-fade-in { from{opacity:0} to{opacity:1} }
.tiki-res-trophy { font-size:60px; margin-bottom:8px; animation:icon-bounce .6s cubic-bezier(.34,1.56,.64,1); }
.tiki-res-title { font-family:'Tajawal',sans-serif; font-size:26px; font-weight:900; margin-bottom:4px; text-align:center; }
.tiki-res-sub   { color:var(--text-dim); font-size:12px; margin-bottom:18px; text-align:center; }
.tiki-res-scores { display:grid; grid-template-columns:1fr 1fr; gap:12px; width:100%; max-width:300px; margin-bottom:18px; }
.tiki-res-box { border-radius:12px; padding:12px 10px; text-align:center; }
.tiki-res-box.tiki-winner { border:2px solid var(--gold); background:rgba(255,215,0,.08); }
.tiki-res-box:not(.tiki-winner) { border:1px solid var(--border); background:var(--surface2); }
.tiki-res-name { font-size:10px; font-weight:700; margin-bottom:4px; }
.tiki-res-pts  { font-family:'Tajawal',sans-serif; font-size:38px; font-weight:900; line-height:1; }
.tiki-rbox1 .tiki-res-name { color:var(--team1); }
.tiki-rbox1 .tiki-res-pts  { color:var(--team1); }
.tiki-rbox2 .tiki-res-name { color:var(--team2); }
.tiki-rbox2 .tiki-res-pts  { color:var(--team2); }
.tiki-btn-close-res {
  background:linear-gradient(135deg,var(--accent3),#00b894); border:none; color:#0a0a0f;
  border-radius:12px; padding:13px 36px; font-family:'Cairo',sans-serif; font-size:15px; font-weight:900;
  cursor:pointer; box-shadow:0 4px 16px rgba(0,212,170,.4); transition:all .2s;
}
.tiki-btn-close-res:hover { transform:translateY(-2px); box-shadow:0 8px 24px rgba(0,212,170,.5); }
.tiki-confetti-p {
  position:absolute; top:-20px; width:8px; height:8px; border-radius:2px;
  animation:tiki-cffall linear forwards; pointer-events:none; z-index:25;
}
@keyframes tiki-cffall { to { transform:translateY(110vh) rotate(720deg); opacity:0; } }
/* ── TIKI SURRENDER CELLS ── */
.tiki-surrender-loading {
  display:flex; align-items:center; justify-content:center;
  background:rgba(122,122,154,.06); border:1px dashed rgba(122,122,154,.3);
}
.tiki-surrender-reveal {
  display:flex; flex-direction:column; align-items:center; justify-content:center; gap:3px;
  background:rgba(122,122,154,.08); border:1px dashed rgba(122,122,154,.35);
  animation:tiki-fade-in .4s ease;
}
/* ── TIKI TIMER BAR ── */
.tiki-timer-bar-wrap {
  display:flex; align-items:center; gap:10px; padding:8px 14px;
  background:var(--surface2); border-bottom:1px solid var(--border);
  flex-shrink:0;
}
.tiki-timer-bar-label { font-size:12px; color:var(--text-dim); font-weight:700; white-space:nowrap; }
.tiki-timer-bar-track {
  flex:1; height:8px; background:rgba(255,255,255,.07); border-radius:99px; overflow:hidden;
}
.tiki-timer-bar-fill {
  height:100%; border-radius:99px; transition:width 1s linear, background .5s;
  background:var(--accent3);
}
.tiki-timer-bar-fill.warn  { background:var(--gold); }
.tiki-timer-bar-fill.danger { background:var(--accent2); }
.tiki-timer-num {
  font-family:'Tajawal',sans-serif; font-size:18px; font-weight:900; min-width:28px; text-align:center;
  color:var(--accent3); transition:color .3s;
}
.tiki-timer-num.warn   { color:var(--gold); }
.tiki-timer-num.danger { color:var(--accent2); }
/* ── TIKI SURRENDER BUTTON ── */
.tiki-btn-surrender {
  background:rgba(239,68,68,.12); border:1px solid rgba(239,68,68,.35);
  color:var(--card-red); border-radius:10px; padding:8px 16px;
  font-family:'Cairo',sans-serif; font-size:13px; font-weight:700;
  cursor:pointer; transition:all .2s; white-space:nowrap;
}
.tiki-btn-surrender:hover { background:rgba(239,68,68,.22); }
/* ── TIKI STRIKES ── */
.tiki-strikes-wrap {
  display:flex; gap:4px; align-items:center; justify-content:center;
  margin-top:4px;
}
.tiki-strike-dot {
  width:9px; height:9px; border-radius:50%; transition:all .25s;
  border:1.5px solid rgba(255,255,255,.25);
  background:transparent;
}
.tiki-strike-dot.used { background:var(--card-red); border-color:var(--card-red);
  box-shadow:0 0 5px rgba(239,68,68,.5); }
.tiki-strike-dot.warn { border-color:var(--gold); }
.tiki-t1-strike .tiki-strike-dot.used { background:var(--team1); border-color:var(--team1);
  box-shadow:0 0 5px rgba(79,142,247,.5); }
.tiki-t2-strike .tiki-strike-dot.used { background:var(--team2); border-color:var(--team2);
  box-shadow:0 0 5px rgba(247,97,79,.5); }
/* ── TIKI AUTOCOMPLETE ── */
.tiki-ac-wrap { position:relative; margin-bottom:8px; }
.tiki-ac-list {
  position:absolute; bottom:calc(100% + 4px); left:0; right:0; z-index:50;
  background:var(--surface); border:1px solid var(--accent);
  border-radius:12px; max-height:180px; overflow-y:auto;
  box-shadow:0 -8px 24px rgba(0,0,0,.5); display:none;
}
.tiki-ac-list.open { display:block; }
.tiki-ac-item {
  padding:10px 14px; font-family:'Cairo',sans-serif; font-size:14px;
  font-weight:600; cursor:pointer; transition:background .15s;
  border-bottom:1px solid var(--border); direction:ltr; text-align:left;
}
.tiki-ac-item:last-child { border-bottom:none; }
.tiki-ac-item:hover, .tiki-ac-item.active { background:rgba(108,99,255,.18); color:var(--accent); }
.tiki-ac-item { display:flex; align-items:center; justify-content:space-between; gap:8px; }
.tiki-ac-empty { padding:12px 14px; font-size:12px; color:var(--text-dim); text-align:center; }
.tiki-ac-badge {
  font-size:10px; font-weight:700; padding:2px 7px; border-radius:8px;
  background:rgba(255,215,0,.15); color:var(--gold); white-space:nowrap; flex-shrink:0;
}
.tiki-ac-badge.tiki-ac-pos { background:rgba(0,212,170,.12); color:var(--accent3); }

/* board button for tiki category */
.q-btn-tiki {
  height:52px; width:100%; font-size:15px; font-weight:900;
  background:linear-gradient(135deg,rgba(108,99,255,.15),rgba(255,107,157,.1));
  border:1.5px solid rgba(108,99,255,.45); color:#e8e8f0; border-radius:9px;
  font-family:'Cairo',sans-serif; cursor:pointer; transition:all .22s; position:relative; overflow:hidden;
  display:flex; align-items:center; justify-content:center;
}
.q-btn-tiki::after {
  content:''; position:absolute; inset:0;
  background:linear-gradient(110deg,transparent 30%,rgba(255,255,255,.1) 50%,transparent 70%);
  transform:translateX(-100%); transition:transform .4s ease; pointer-events:none;
}
.q-btn-tiki:hover:not(.done)::after { transform:translateX(100%); }
.q-btn-tiki:hover:not(.done) { transform:scale(1.04) translateY(-1px); border-color:rgba(108,99,255,.8); filter:brightness(1.2); }
.q-btn-tiki.done { opacity:.45; cursor:not-allowed; }
</style>
</head>
<body>

<canvas id="bg-canvas"></canvas>
<div class="toast" id="toast"></div>
<button id="mute-btn" onclick="SFX.toggle()" title="صوت">🔊</button>

<!-- COUNTDOWN OVERLAY -->
<div id="countdown-overlay">
  <div class="cd-teams-row">
    <div class="cd-team-badge t1" id="cd-t1-badge">الفريق الأول</div>
    <div class="cd-vs-txt">VS</div>
    <div class="cd-team-badge t2" id="cd-t2-badge">الفريق الثاني</div>
  </div>
  <div class="cd-number" id="cd-number">3</div>
  <div class="cd-label" id="cd-label">استعدوا…</div>
  <div class="cd-go" id="cd-go">ابدأ! 🚀</div>
</div>

<div id="auth-page" class="page active">
  <div class="logo">
    <h1>Hamdy Quiz</h1>
    <p>لعبة المعلومات العامة</p>
  </div>
  <div class="auth-card">
    <h3 id="auth-title" style="margin-bottom: 20px;">تسجيل الدخول</h3>
    <input type="text" id="auth-username" class="input-field" placeholder="اسم المستخدم">
    <input type="password" id="auth-password" class="input-field" placeholder="كلمة المرور">
    <button class="btn-primary" id="btn-auth" style="margin: 0;" onclick="handleAuth()">دخول</button>
    <div class="auth-switch" id="auth-switch" onclick="toggleAuthMode()">ليس لديك حساب؟ سجل الآن</div>
  </div>
</div>

<div id="setup-page" class="page">
  <div class="user-header-controls">
    <span id="logged-in-user"></span>
    <button onclick="logout()">خروج</button>
  </div>
  <div class="logo">
    <h1>Hamdy Quiz</h1>
    <p>لعبة المعلومات العامة</p>
  </div>
  <div class="teams-setup">
    <div class="team-card team1">
      <h3><span class="team-dot"></span> الفريق الأول</h3>
      <input type="text" class="input-field" id="team1-name" placeholder="اسم الفريق الأول" value="الفريق الأول">
      <div class="players-section">
        <label>أسماء اللاعبين</label>
        <div id="players1">
          <div class="player-input-row">
            <span class="player-num">١</span>
            <input type="text" class="input-field player-input" placeholder="اسم اللاعب">
            <button class="btn-remove-player" onclick="removePlayer(this)">×</button>
          </div>
          <div class="player-input-row">
            <span class="player-num">٢</span>
            <input type="text" class="input-field player-input" placeholder="اسم اللاعب">
            <button class="btn-remove-player" onclick="removePlayer(this)">×</button>
          </div>
        </div>
        <button class="btn-add-player" onclick="addPlayer(1)"><span>+</span> إضافة لاعب</button>
      </div>
    </div>
    <div class="team-card team2">
      <h3><span class="team-dot"></span> الفريق الثاني</h3>
      <input type="text" class="input-field" id="team2-name" placeholder="اسم الفريق الثاني" value="الفريق الثاني">
      <div class="players-section">
        <label>أسماء اللاعبين</label>
        <div id="players2">
          <div class="player-input-row">
            <span class="player-num">١</span>
            <input type="text" class="input-field player-input" placeholder="اسم اللاعب">
            <button class="btn-remove-player" onclick="removePlayer(this)">×</button>
          </div>
          <div class="player-input-row">
            <span class="player-num">٢</span>
            <input type="text" class="input-field player-input" placeholder="اسم اللاعب">
            <button class="btn-remove-player" onclick="removePlayer(this)">×</button>
          </div>
        </div>
        <button class="btn-add-player" onclick="addPlayer(2)"><span>+</span> إضافة لاعب</button>
      </div>
    </div>
  </div>
  <button class="btn-primary" onclick="goToCategories()">التالي →</button>
    <button onclick="openLeaderboard()" style="background:transparent;border:1px solid rgba(255,215,0,.35);color:var(--gold);border-radius:10px;padding:10px 22px;font-family:'Cairo',sans-serif;font-size:14px;cursor:pointer;transition:all .2s;margin-top:10px;display:flex;align-items:center;gap:6px;margin-left:auto;margin-right:auto;" onmouseover="this.style.background='rgba(255,215,0,.08)'" onmouseout="this.style.background='transparent'">🏆 سجل الماتشات</button>
</div>

<div id="categories-page" class="page">
  <!-- Sticky floating counter — only visible when scrolled on this page -->
  <div id="cat-sticky-bar" style="
    display:none; position:fixed; bottom:22px; left:50%; transform:translateX(-50%);
    z-index:900; background:var(--surface); border:1px solid var(--border);
    border-radius:40px; padding:10px 24px; box-shadow:0 8px 32px rgba(0,0,0,.55);
    backdrop-filter:blur(10px); align-items:center; gap:14px;
    font-family:'Cairo',sans-serif; white-space:nowrap;">
    <span style="color:var(--text-dim);font-size:13px;">تم اختيار</span>
    <span id="sel-count-sticky" style="font-size:22px;font-weight:900;color:var(--accent);line-height:1;">0</span>
    <span style="color:var(--text-dim);font-size:13px;">/ 6</span>
    <div id="cat-sticky-pips" style="display:flex;gap:5px;margin-right:4px;">
      <span class="sticky-pip"></span><span class="sticky-pip"></span><span class="sticky-pip"></span>
      <span class="sticky-pip"></span><span class="sticky-pip"></span><span class="sticky-pip"></span>
    </div>
    <button onclick="startGame()" id="btn-start-sticky" disabled style="
      background:linear-gradient(135deg,var(--accent),#8b83ff);color:white;border:none;
      border-radius:20px;padding:7px 18px;font-family:'Cairo',sans-serif;font-size:13px;
      font-weight:700;cursor:pointer;opacity:0.4;transition:all .3s;">ابدأ 🎮</button>
  </div>

  <div style="max-width:1100px;margin:0 auto;padding:40px 20px;">
    <button class="btn-back" onclick="goBack('setup')">← رجوع</button>
    <div class="page-header">
      <h2>اختر الكاتيجوريز</h2>
      <p>اختر ٦ كاتيجوريز للعبة</p>
      <div class="selected-count">تم اختيار <span id="sel-count">0</span> / 6</div>
    </div>
    <div id="categories-container"><p style="text-align:center;color:var(--text-dim)">جاري تحميل الكاتيجوريز...</p></div>
    <div style="margin-top:32px;text-align:center;display:flex;flex-direction:column;align-items:center;gap:12px;">
      <button class="btn-primary" id="btn-start-game" onclick="startGame()" disabled>ابدأ اللعبة 🎮</button>
      <button onclick="openGuide()" style="background:transparent;border:1px solid var(--border);color:var(--text-dim);border-radius:10px;padding:9px 22px;font-family:'Cairo',sans-serif;font-size:13px;cursor:pointer;transition:all .2s;" onmouseover="this.style.borderColor='var(--accent)';this.style.color='var(--text)'" onmouseout="this.style.borderColor='var(--border)';this.style.color='var(--text-dim)'">📖 دليل الخواص</button>
    </div>
  </div>
</div>

<div id="game-page" class="page">
  <div style="max-width:1100px; margin:0 auto; display: flex; justify-content: space-between; align-items:center;">
    <button onclick="forceEndGame()" class="btn-end-game">إنهاء اللعبة مبكراً 🛑</button>
    <button onclick="openGuide()" style="background:transparent;border:1px solid var(--border);color:var(--text-dim);border-radius:10px;padding:7px 16px;font-family:'Cairo',sans-serif;font-size:12px;cursor:pointer;transition:all .2s;margin-bottom:12px;" onmouseover="this.style.borderColor='var(--accent)';this.style.color='var(--text)'" onmouseout="this.style.borderColor='var(--border)';this.style.color='var(--text-dim)'">📖 الخواص</button>
  </div>
  
  <div class="game-header turn-t1" id="game-header-el">
    <!-- Team 1 -->
    <div class="gh-team t1 active-turn" id="gh-t1">
      <div class="gh-team-name" id="header-team1-name">الفريق الأول</div>
      <div class="gh-score-row">
        <div class="gh-adj">
          <button class="gh-adj-btn plus"  onclick="adjustScore(1,100)">+</button>
          <button class="gh-adj-btn minus" onclick="adjustScore(1,-100)">−</button>
        </div>
        <div class="gh-score" id="score-team1">0</div>
      </div>
    </div>
    <!-- Center -->
    <div class="gh-center">
      <div class="gh-logo">Hamdy Quiz</div>
      <div class="gh-vs-dot"></div>
      <span class="gh-turn-pill t1" id="turn-indicator">دور الفريق الأول</span>
    </div>
    <!-- Team 2 -->
    <div class="gh-team t2" id="gh-t2">
      <div class="gh-team-name" id="header-team2-name">الفريق الثاني</div>
      <div class="gh-score-row">
        <div class="gh-score" id="score-team2">0</div>
        <div class="gh-adj">
          <button class="gh-adj-btn plus"  onclick="adjustScore(2,100)">+</button>
          <button class="gh-adj-btn minus" onclick="adjustScore(2,-100)">−</button>
        </div>
      </div>
    </div>
  </div>

  <!-- REDESIGNED POWERS SECTION - DYNAMIC -->
  <div id="board-powers-section">
    <div class="powers-container" id="dynamic-powers-container">
      <!-- dynamically filled by JS -->
    </div>
    <div class="active-power-banner" id="board-active-banner" style="margin-top:14px; width:100%; max-width:560px; margin-left:auto; margin-right:auto;"></div>
  </div>

  <div class="game-board-wrap">
    <div class="game-board-row" id="game-board-row1"></div>
    <div class="game-board-row" id="game-board-row2"></div>
  </div>
</div>

<div id="end-page" class="page">
  <div class="winner-banner">
    <div class="winner-trophy">🏆</div>
    <div class="winner-title" id="end-winner-title">الفائز</div>
    <div class="winner-name" id="end-winner-name"></div>
  </div>
  <div class="stats-grid">
    <div class="stats-card mvp-card">
      <h3>⭐ أفضل لاعب</h3>
      <div class="mvp-icon">🥇</div>
      <div class="mvp-name" id="mvp-name">-</div>
      <div class="mvp-team" id="mvp-team">-</div>
      <div class="mvp-stat" id="mvp-stat">-</div>
    </div>
    <div class="stats-card">
      <h3>📊 نتيجة المباراة</h3>
      <div style="display:flex;justify-content:space-around;align-items:center;padding:16px 0;">
        <div style="text-align:center;">
          <div class="team1-color" id="end-t1-name" style="font-weight:700;font-size:16px;">-</div>
          <div class="team1-color" id="end-t1-score" style="font-size:42px;font-weight:900;">0</div>
        </div>
        <div style="font-size:24px;color:var(--text-dim);">VS</div>
        <div style="text-align:center;">
          <div class="team2-color" id="end-t2-name" style="font-weight:700;font-size:16px;">-</div>
          <div class="team2-color" id="end-t2-score" style="font-size:42px;font-weight:900;">0</div>
        </div>
      </div>
    </div>
    <div class="stats-card">
      <h3>👥 <span class="team1-color" id="end-t1-name2">الفريق ١</span></h3>
      <div id="stats-team1-players"></div>
    </div>
    <div class="stats-card">
      <h3>👥 <span class="team2-color" id="end-t2-name2">الفريق ٢</span></h3>
      <div id="stats-team2-players"></div>
    </div>
  </div>
  <button class="btn-primary" onclick="newGame()">لعبة جديدة 🎮</button>
</div>

<!-- WHEEL MODAL -->
<div class="power-modal" id="wheel-modal">
  <div class="power-modal-box" style="border-color:#f59e0b; box-shadow:0 0 40px rgba(245,158,11,.3);">
    <div class="power-modal-icon">🎡</div>
    <div class="power-modal-title" style="color:#f59e0b">عجلة المصير</div>
    <div class="power-modal-desc">تُفعَّل بعد انتهاء البورد للفريق الخاسر<br>لفّ العجلة واكسب ميزة ضخمة — بشرط تجيب السؤال صح!</div>
    <div class="power-modal-btns">
      <button class="btn-confirm-power" style="background:#f59e0b;color:#000;" onclick="confirmModalPower('wheel')">تفعيل</button>
      <button class="btn-cancel-power" onclick="cancelModalPower()">إلغاء</button>
    </div>
  </div>
</div>

<!-- WHEEL OF DESTINY OVERLAY -->
<div id="wheel-overlay">
  <div class="wheel-title">🎡 عجلة المصير 🎡</div>
  <div class="wheel-subtitle" id="wheel-subtitle">الفريق الخاسر يلف العجلة</div>

  <!-- Phase 1: Prize wheel -->
  <div id="wheel-phase-prize">
    <div class="wheel-wrap">
      <div class="wheel-pointer"></div>
      <canvas class="wheel-canvas" id="wheel-canvas" width="320" height="320"></canvas>
    </div>
    <div class="wheel-prize-reveal" id="wheel-prize-reveal">
      <span class="wheel-prize-icon" id="wheel-prize-icon">🎁</span>
      <div class="wheel-prize-name" id="wheel-prize-name">الجائزة</div>
      <div class="wheel-prize-desc" id="wheel-prize-desc">الوصف</div>
    </div>
    <div class="wheel-actions" id="wheel-actions-spin">
      <button class="wheel-btn wheel-btn-spin" onclick="spinWheel()">🎡 لف العجلة!</button>
    </div>
    <div class="wheel-actions" id="wheel-actions-cat" style="display:none;">
      <button class="wheel-btn wheel-btn-spin" onclick="spinCatWheel()" style="background:linear-gradient(135deg,#6c63ff,#ff6b9d);">🎯 لف عجلة الكاتيجوري!</button>
    </div>
  </div>

  <!-- Phase 2: Category wheel -->
  <div id="wheel-phase-cat" style="display:none;flex-direction:column;align-items:center;gap:14px;width:100%;">
    <div style="font-family:'Tajawal',sans-serif;font-size:22px;font-weight:900;color:#6c63ff;text-align:center;">🎯 عجلة الكاتيجوري</div>
    <div style="color:var(--text-dim);font-size:13px;text-align:center;">السؤال هيجي من أي كاتيجوري؟</div>
    <div class="wheel-wrap">
      <div class="wheel-pointer"></div>
      <canvas class="wheel-canvas" id="cat-wheel-canvas" width="320" height="320"></canvas>
    </div>
    <div id="cat-wheel-result" style="display:none;text-align:center;padding:14px 22px;background:var(--surface);border:2px solid #6c63ff;border-radius:16px;max-width:360px;width:100%;animation:modal-in .4s cubic-bezier(.34,1.56,.64,1);">
      <div style="font-size:13px;color:var(--text-dim);margin-bottom:4px;">الكاتيجوري المختارة</div>
      <div id="cat-wheel-name" style="font-size:20px;font-weight:900;color:#6c63ff;">-</div>
    </div>
  </div>

  <!-- Phase 3: Question -->
  <div class="wheel-player-pick" id="wheel-player-pick">
    <div class="wheel-player-pick-title">🕵️ اختار اللاعب اللي هتسرق نقاطه</div>
    <div id="wheel-player-list"></div>
  </div>

  <div class="wheel-question-box" id="wheel-question-box">
    <div style="font-size:11px;color:#f59e0b;letter-spacing:2px;margin-bottom:6px;">❓ السؤال الحاسم</div>
    <div style="font-size:11px;color:var(--text-dim);margin-bottom:8px;" id="wheel-q-cat-label"></div>
    <div class="wheel-q-text" id="wheel-q-text">السؤال</div>
    <img id="wheel-q-image" src="" alt="" style="display:none;max-width:100%;max-height:220px;border-radius:12px;margin-bottom:10px;border:1px solid var(--border);object-fit:contain;">
    <div id="wheel-q-board" style="display:none;width:100%;max-width:300px;aspect-ratio:1/1;margin:0 auto 10px;direction:ltr!important;"></div>
    <div id="wheel-fut-card" style="display:none;"></div>
    <div id="wheel-fpl-card" style="display:none;"></div>
    <!-- TIMER -->
    <div class="timer-row" id="wheel-timer-row" style="margin-bottom:12px;">
      <div class="timer-ring-wrap">
        <svg viewBox="0 0 68 68">
          <circle class="timer-circle-bg" cx="34" cy="34" r="30"/>
          <circle class="timer-circle-fg" id="wheel-timer-ring" cx="34" cy="34" r="30"/>
        </svg>
        <div class="timer-num" id="wheel-timer-num">60</div>
      </div>
      <div class="timer-info">
        <div class="timer-label" id="wheel-timer-label">اضغط "بدأ الوقت" للبدء</div>
        <div class="timer-team-indicator" id="wheel-timer-team"></div>
      </div>
    </div>
    <div class="wheel-actions" style="margin-bottom:8px;">
      <button class="wheel-btn wheel-btn-spin" id="wheel-start-timer-btn" onclick="wheelStartTimer()">⏱ بدأ الوقت</button>
    </div>
    <div class="wheel-answer-box" id="wheel-answer-box">
      <div style="font-size:11px;color:var(--accent3);letter-spacing:2px;margin-bottom:4px;">الإجابة الصحيحة</div>
      <div style="font-size:16px;font-weight:700;color:var(--accent3);" id="wheel-answer-text">-</div>
      <img id="wheel-answer-image" src="" alt="" style="display:none;max-width:100%;max-height:200px;border-radius:10px;margin-top:8px;object-fit:contain;">
    </div>
    <div class="wheel-actions">
      <button class="wheel-btn wheel-btn-reveal" onclick="wheelRevealAnswer()">إظهار الإجابة</button>
    </div>
    <div class="wheel-judge-row" id="wheel-judge-row" style="display:none;margin-top:10px;">
      <button class="wheel-judge-btn" style="border-color:var(--accent3);color:var(--accent3);" onclick="wheelJudge(true)">✅ أجاب صح — نفّذ الجائزة!</button>
      <button class="wheel-judge-btn" style="border-color:var(--card-red);color:var(--card-red);" onclick="wheelJudge(false)">❌ أجاب غلط — الجائزة تنلغي</button>
    </div>
  </div>
</div>

<!-- FINAL WAGER CHOICE OVERLAY -->
<div id="fw-choice-overlay">
  <div class="fw-choice-title">💸 الرهان الأخير</div>
  <div class="fw-choice-subtitle">انتهت الأسئلة! عندك خاصية الرهان الأخير — هتستخدمها؟</div>
  <div class="fw-choice-teams" id="fw-choice-teams"></div>
  <div class="fw-choice-btns">
    <button class="fw-choice-btn fw-choice-yes" onclick="fwChoiceYes()">نعم، نلعب الرهان! 💸</button>
    <button class="fw-choice-btn fw-choice-no" onclick="fwChoiceNo()">لا، روح للنتيجة ⬅</button>
  </div>
</div>

<!-- GUIDE PAGE -->
<div id="guide-page" class="page">
  <div style="max-width:900px;margin:0 auto;padding:20px 16px 40px;">
    <button class="btn-back" onclick="closeGuide()">← رجوع</button>

    <div class="guide-header">
      <h2>📖 دليل اللاعب</h2>
      <p style="color:var(--text-dim);margin-top:8px;font-size:14px;">كل اللي محتاج تعرفه عشان تلعب وتكسب</p>
    </div>

    <!-- ══════════════════════════════════════════
         SECTION 1 — طريقة اللعب
    ══════════════════════════════════════════ -->
    <div style="margin-bottom:28px;">
      <div style="display:flex;align-items:center;gap:10px;margin-bottom:16px;">
        <div style="width:4px;height:24px;background:linear-gradient(180deg,var(--accent),var(--accent2));border-radius:4px;"></div>
        <h3 style="font-size:18px;font-weight:900;color:var(--text);">🎮 طريقة اللعب من الأول للآخر</h3>
      </div>

      <div style="display:flex;flex-direction:column;gap:10px;">

        <!-- Step 1 -->
        <div style="background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:16px;display:flex;gap:14px;align-items:flex-start;">
          <div style="background:linear-gradient(135deg,var(--accent),#8b83ff);color:white;border-radius:50%;width:32px;height:32px;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:14px;flex-shrink:0;">1</div>
          <div>
            <div style="font-weight:800;font-size:15px;margin-bottom:4px;">إنشاء الفريقين وتسجيل اللاعبين</div>
            <div style="color:var(--text-dim);font-size:13px;line-height:1.7;">كل فريق بيسجل اسمه وأسماء لاعبيه. لازم فريق واحد على الأقل يكون فيه لاعب. أسماء اللاعبين بتظهر وقت تسجيل الإجابات عشان تعرف مين أجاب صح.</div>
          </div>
        </div>

        <!-- Step 2 -->
        <div style="background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:16px;display:flex;gap:14px;align-items:flex-start;">
          <div style="background:linear-gradient(135deg,var(--accent),#8b83ff);color:white;border-radius:50%;width:32px;height:32px;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:14px;flex-shrink:0;">2</div>
          <div>
            <div style="font-weight:800;font-size:15px;margin-bottom:4px;">اختيار الكاتيجوريز</div>
            <div style="color:var(--text-dim);font-size:13px;line-height:1.7;">بتختار <strong style="color:var(--accent);">٦ كاتيجوريز بالظبط</strong> من القائمة المتاحة. كل كاتيجوري فيها ٣ أسئلة: <span style="color:#4f8ef7;">٢٠٠</span> | <span style="color:#00d4aa;">٤٠٠</span> | <span style="color:#ffd700;">٦٠٠</span> نقطة. الكاتيجوريز اللي مكتوب جنبها <span style="color:#ef4444;">لا يوجد أسئلة</span> مش متاحة.</div>
          </div>
        </div>

        <!-- Step 3 -->
        <div style="background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:16px;display:flex;gap:14px;align-items:flex-start;">
          <div style="background:linear-gradient(135deg,var(--accent),#8b83ff);color:white;border-radius:50%;width:32px;height:32px;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:14px;flex-shrink:0;">3</div>
          <div>
            <div style="font-weight:800;font-size:15px;margin-bottom:4px;">توزيع الخواص</div>
            <div style="color:var(--text-dim);font-size:13px;line-height:1.7;">بعد اختيار الكاتيجوريز، كل فريق بياخد <strong style="color:var(--accent);">٤ خواص عشوائية</strong> — مضمون خاصية هجوم واحدة على الأقل وخاصية دفاع/هجوم ذاتي واحدة. في احتمال ٥٠٪ يجي فيها خاصية نهاية جيم (رهان أو عجلة). الخواص بتتكشف للفريقين مع بعض في البداية.</div>
          </div>
        </div>

        <!-- Step 4 -->
        <div style="background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:16px;display:flex;gap:14px;align-items:flex-start;">
          <div style="background:linear-gradient(135deg,var(--accent),#8b83ff);color:white;border-radius:50%;width:32px;height:32px;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:14px;flex-shrink:0;">4</div>
          <div>
            <div style="font-weight:800;font-size:15px;margin-bottom:4px;">سير اللعبة — البورد</div>
            <div style="color:var(--text-dim);font-size:13px;line-height:1.7;">الفريقان بيتبادلان الأدوار. صاحب الدور بيختار كاتيجوري ونقطة، بعدين <strong style="color:var(--text);">بيضغط ابدأ الوقت</strong> وعنده <strong style="color:#ef4444;">٦٠ ثانية</strong> يجاوب. بعد الإجابة، المدير بيضغط صح أو غلط ويختار اللاعب اللي أجاب — أو ما حدش أجاب. الدور بيعدّي للفريق التاني.</div>
          </div>
        </div>

        <!-- Step 5 -->
        <div style="background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:16px;display:flex;gap:14px;align-items:flex-start;">
          <div style="background:linear-gradient(135deg,var(--accent),#8b83ff);color:white;border-radius:50%;width:32px;height:32px;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:14px;flex-shrink:0;">5</div>
          <div>
            <div style="font-weight:800;font-size:15px;margin-bottom:4px;">السؤال المضاعف ⚡</div>
            <div style="color:var(--text-dim);font-size:13px;line-height:1.7;">سؤال واحد عشوائي في البورد بيكون <strong style="color:#ffd700;">مضاعف النقاط</strong> — مش هتعرف أيه السؤال ده غير لما تفتحه. نقاطه بتتضاعف تلقائياً سواء فزت أو الخاصية أثّرت عليه.</div>
          </div>
        </div>

        <!-- Step 6 -->
        <div style="background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:16px;display:flex;gap:14px;align-items:flex-start;">
          <div style="background:linear-gradient(135deg,var(--accent),#8b83ff);color:white;border-radius:50%;width:32px;height:32px;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:14px;flex-shrink:0;">6</div>
          <div>
            <div style="font-weight:800;font-size:15px;margin-bottom:4px;">فرصة الفريق التاني</div>
            <div style="color:var(--text-dim);font-size:13px;line-height:1.7;">لو صاحب الدور ما أجابش أو أجاب غلط، بيظهر زرار <strong style="color:var(--text);">فرصة الفريق الثاني</strong> — الفريق التاني عنده <strong style="color:#ef4444;">١٠ ثواني فقط</strong> يجاوب. لو صح، ياخد النقاط. لو غلط أو الوقت خلص، ما حدش ياخد.</div>
          </div>
        </div>

        <!-- Step 7 -->
        <div style="background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:16px;display:flex;gap:14px;align-items:flex-start;">
          <div style="background:linear-gradient(135deg,var(--accent),#8b83ff);color:white;border-radius:50%;width:32px;height:32px;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:14px;flex-shrink:0;">7</div>
          <div>
            <div style="font-weight:800;font-size:15px;margin-bottom:4px;">نهاية البورد — الخواص الأخيرة</div>
            <div style="color:var(--text-dim);font-size:13px;line-height:1.7;">لما كل الأسئلة تتجاوب أو الوقت يخلص، اللعبة بتنتهي ويظهر الفائز. لو أي فريق عنده <strong style="color:#ec4899;">رهان أخير 💸</strong> أو <strong style="color:#f59e0b;">عجلة المصير 🎡</strong>، بتتفعّل في آخر اللعبة قبل النتيجة النهائية.</div>
          </div>
        </div>

      </div>
    </div>

    <!-- ══════════════════════════════════════════
         SECTION 2 — أنواع الأسئلة
    ══════════════════════════════════════════ -->
    <div style="margin-bottom:28px;">
      <div style="display:flex;align-items:center;gap:10px;margin-bottom:16px;">
        <div style="width:4px;height:24px;background:linear-gradient(180deg,var(--accent2),var(--accent));border-radius:4px;"></div>
        <h3 style="font-size:18px;font-weight:900;color:var(--text);">❓ أنواع الأسئلة</h3>
      </div>
      <div class="guide-grid" style="grid-template-columns:repeat(auto-fill,minmax(240px,1fr));">

        <div class="guide-card" style="border-top-color:#6c63ff;">
          <div class="guide-card-header"><span class="guide-card-icon">📝</span><span class="guide-card-name" style="color:#6c63ff;">سؤال عادي</span></div>
          <div class="guide-card-desc">سؤال نصي أو بصوري — بتقرأه وتجاوب شفهياً. المدير بيضغط صح أو غلط بعد الإجابة.</div>
        </div>

        <div class="guide-card" style="border-top-color:#00d4aa;">
          <div class="guide-card-header"><span class="guide-card-icon">🌍</span><span class="guide-card-name" style="color:#00d4aa;">خريطة الجلوب</span></div>
          <div class="guide-card-desc">بتحط بينك على خريطة العالم المكان الصح — كل ما كنت أقرب، كل ما أخدت نقاط أكتر. النقاط بتتحسب حسب المسافة.</div>
        </div>

        <div class="guide-card" style="border-top-color:#f97316;">
          <div class="guide-card-header"><span class="guide-card-icon">⚽</span><span class="guide-card-name" style="color:#f97316;">خريطة الأهداف</span></div>
          <div class="guide-card-desc">بتحدد مكان الهدف على الملعب — في أي زاوية أو موضع من المرمى دخل الهدف.</div>
        </div>

        <div class="guide-card" style="border-top-color:#ffd700;">
          <div class="guide-card-header"><span class="guide-card-icon">🏆</span><span class="guide-card-name" style="color:#ffd700;">التشكيلات</span></div>
          <div class="guide-card-desc">الفريقان بيتبادلان تخمين لاعبي تشكيلة مباراة تاريخية. كل إجابة صح = ١٠٠ نقطة. الغلط بيخصم سترايك (❤️). ٥ سترايكات = خروج. لا تعمل معها خواص.</div>
        </div>

        <div class="guide-card" style="border-top-color:#a855f7;">
          <div class="guide-card-header"><span class="guide-card-icon">🔢</span><span class="guide-card-name" style="color:#a855f7;">رقم القميص</span></div>
          <div class="guide-card-desc">بتتخمن رقم القميص بتاع لاعب معين في فريق ومرحلة محددة — هتختار الرقم من ١ لـ ٩٩.</div>
        </div>

        <div class="guide-card" style="border-top-color:#22d3ee;">
          <div class="guide-card-header"><span class="guide-card-icon">📊</span><span class="guide-card-name" style="color:#22d3ee;">ترتيب الأحداث</span></div>
          <div class="guide-card-desc">بترتب أحداث أو لاعبين أو مباريات من الأقدم للأحدث أو حسب معيار معين. لا تعمل معها القنبلة والدور الإضافي.</div>
        </div>

        <div class="guide-card" style="border-top-color:#dc2626;">
          <div class="guide-card-header"><span class="guide-card-icon">🩺</span><span class="guide-card-name" style="color:#dc2626;">الكلو</span></div>
          <div class="guide-card-desc">سؤال بيتكشف فيه clue بعد clue — كل ما تأخرت في الإجابة، كل ما قلّت النقاط. اجب بسرعة للحصول على الحد الأقصى.</div>
        </div>

      </div>
    </div>

    <!-- ══════════════════════════════════════════
         SECTION 3 — الخواص
    ══════════════════════════════════════════ -->
    <div style="margin-bottom:28px;">
      <div style="display:flex;align-items:center;gap:10px;margin-bottom:6px;">
        <div style="width:4px;height:24px;background:linear-gradient(180deg,#ffd700,#f97316);border-radius:4px;"></div>
        <h3 style="font-size:18px;font-weight:900;color:var(--text);">⚡ الخواص</h3>
      </div>
      <p style="color:var(--text-dim);font-size:13px;margin-bottom:16px;padding-right:14px;">كل فريق بياخد ٤ خواص عشوائية. كل خاصية بتستخدم مرة واحدة بس طول الجيم. مينفعش تشغّل خاصيتين في نفس الوقت.</p>
      <div class="guide-grid" id="guide-cards-container"></div>
    </div>

    <!-- ══════════════════════════════════════════
         SECTION 4 — نصايح
    ══════════════════════════════════════════ -->
    <div style="background:var(--surface);border:1px solid var(--border);border-radius:16px;padding:20px;margin-bottom:24px;">
      <h3 style="color:var(--gold);margin-bottom:14px;font-size:16px;font-weight:900;">💡 نصايح للعب أحسن</h3>
      <div style="display:flex;flex-direction:column;gap:10px;font-size:13px;color:var(--text-dim);line-height:1.7;">
        <div style="display:flex;gap:10px;"><span style="color:var(--accent3);font-size:16px;flex-shrink:0;">→</span><span>اختار أسئلة النقاط العالية (٦٠٠) في الكاتيجوريز اللي فريقك قوي فيها.</span></div>
        <div style="display:flex;gap:10px;"><span style="color:var(--accent3);font-size:16px;flex-shrink:0;">→</span><span>الكارت الأحمر 🟥 بيتستخدم <strong style="color:var(--text);">بعد</strong> ما الخصم يجاوب صح — امسك نفسك لحد ما يقول الإجابة الصح.</span></div>
        <div style="display:flex;gap:10px;"><span style="color:var(--accent3);font-size:16px;flex-shrink:0;">→</span><span>الكارت الأصفر 🟨 بيتستخدم <strong style="color:var(--text);">قبل</strong> ما الخصم يبدأ وقته — استخدمه في الأسئلة اللي متأكد إنهم عارفينها.</span></div>
        <div style="display:flex;gap:10px;"><span style="color:var(--accent3);font-size:16px;flex-shrink:0;">→</span><span>الدرع 🛡️ بيتفعّل تلقائياً لما الخصم يهاجمك — هتجيلك رسالة، ردّ بسرعة في الـ١٠ ثواني.</span></div>
        <div style="display:flex;gap:10px;"><span style="color:var(--accent3);font-size:16px;flex-shrink:0;">→</span><span>القنبلة 💣 ريسك عالي — استخدمها بس لما تكون متأكد ١٠٠٪ من الإجابة.</span></div>
        <div style="display:flex;gap:10px;"><span style="color:var(--accent3);font-size:16px;flex-shrink:0;">→</span><span>عجلة المصير 🎡 للفريق الخاسر — حتى لو متأخر في النقاط، ممكن تقلب اللعبة آخر لحظة.</span></div>
        <div style="display:flex;gap:10px;"><span style="color:var(--accent3);font-size:16px;flex-shrink:0;">→</span><span>في التشكيلات، الغلط بيخصم سترايك — إجابة ناقصة ولا غلطانة. خلي بالك.</span></div>
      </div>
    </div>

    <button class="btn-primary" onclick="closeGuide()">فهمت! 👍</button>
  </div>
</div>

<!-- POWER REVEAL OVERLAY -->
<div id="power-reveal-overlay">
  <div class="pr-title">🎴 خواصك السرية 🎴</div>
  <div class="pr-teams-row">
    <div class="pr-team-col">
      <div class="pr-team-label t1" id="pr-t1-label">الفريق الأول</div>
      <div class="pr-cards-row" id="pr-cards-t1"></div>
    </div>
    <div class="pr-team-col">
      <div class="pr-team-label t2" id="pr-t2-label">الفريق الثاني</div>
      <div class="pr-cards-row" id="pr-cards-t2"></div>
    </div>
  </div>
  <button class="pr-continue-btn" onclick="hidePowerReveal()">ابدأ اللعبة! 🎮</button>
</div>

<!-- MUTE PLAYER MODAL -->
<div class="power-modal" id="mute-modal">
  <div class="power-modal-box" style="border-color:#a855f7; box-shadow:0 0 40px rgba(168,85,247,.3);">
    <div class="power-modal-icon">🤐</div>
    <div class="power-modal-title" style="color:#a855f7">الكاتم</div>
    <div class="power-modal-desc">اختار اللاعب اللي هتكتمه من الفريق الخصم</div>
    <div class="mute-players-list" id="mute-players-list"></div>
    <div class="power-modal-btns">
      <button class="btn-cancel-power" onclick="cancelModalPower()">إلغاء</button>
    </div>
  </div>
</div>

<!-- DICTATOR MODAL -->
<div class="power-modal" id="dictator-modal">
  <div class="power-modal-box" style="border-color:#f97316; box-shadow:0 0 40px rgba(249,115,22,.3);">
    <div class="power-modal-icon">👉</div>
    <div class="power-modal-title" style="color:#f97316">الديكتاتور</div>
    <div class="power-modal-desc">في الدور الجاي للخصم، أنت اللي ستختار السؤال بدلاً منهم!</div>
    <div class="power-modal-btns">
      <button class="btn-confirm-power" style="background:#f97316;color:white;" onclick="confirmModalPower('dictator')">تفعيل</button>
      <button class="btn-cancel-power" onclick="cancelModalPower()">إلغاء</button>
    </div>
  </div>
</div>

<!-- SHIELD MODAL -->
<div class="power-modal" id="shield-modal">
  <div class="power-modal-box" style="border-color:#22d3ee; box-shadow:0 0 40px rgba(34,211,238,.3);">
    <div class="power-modal-icon">🛡️</div>
    <div class="power-modal-title" style="color:#22d3ee">الدرع</div>
    <div class="power-modal-desc">يحمي سؤالك التالي من أي خاصية من الخصم تماماً</div>
    <div class="power-modal-btns">
      <button class="btn-confirm-power" style="background:#22d3ee;color:#000;" onclick="confirmModalPower('shield')">تفعيل</button>
      <button class="btn-cancel-power" onclick="cancelModalPower()">إلغاء</button>
    </div>
  </div>
</div>

<!-- BOMB MODAL -->
<div class="power-modal" id="bomb-modal">
  <div class="power-modal-box" style="border-color:#ef4444; box-shadow:0 0 40px rgba(239,68,68,.3);">
    <div class="power-modal-icon">💣</div>
    <div class="power-modal-title" style="color:#ef4444">القنبلة</div>
    <div class="power-modal-desc">صح ✅ — فريقك فقط ياخد ضعف النقاط<br>غلط ❌ — يُخصم ضعف النقاط من فريقك حتى لو النتيجة نزلت تحت الصفر<br><small style="color:var(--accent2)">⚠️ لا تعمل مع الدياجنوز أو أسئلة الخرائط المعتمدة على القرب</small></div>
    <div class="power-modal-btns">
      <button class="btn-confirm-power" style="background:#ef4444;color:white;" onclick="confirmModalPower('bomb')">تفعيل</button>
      <button class="btn-cancel-power" onclick="cancelModalPower()">إلغاء</button>
    </div>
  </div>
</div>

<!-- EXTRA TURN MODAL -->
<div class="power-modal" id="extraTurn-modal">
  <div class="power-modal-box" style="border-color:#fbbf24; box-shadow:0 0 40px rgba(251,191,36,.3);">
    <div class="power-modal-icon">⚡</div>
    <div class="power-modal-title" style="color:#fbbf24">الدور الإضافي</div>
    <div class="power-modal-desc">صح ✅ — تاخد النقاط وتلعب دور إضافي مجاناً<br>غلط ❌ — يروح الدور للخصم عادي</div>
    <div class="power-modal-btns">
      <button class="btn-confirm-power" style="background:#fbbf24;color:#000;" onclick="confirmModalPower('extraTurn')">تفعيل</button>
      <button class="btn-cancel-power" onclick="cancelModalPower()">إلغاء</button>
    </div>
  </div>
</div>

<!-- DEADLY COUNTDOWN MODAL -->
<div class="power-modal" id="deadly-modal">
  <div class="power-modal-box" style="border-color:#dc2626; box-shadow:0 0 40px rgba(220,38,38,.3);">
    <div class="power-modal-icon">⏳</div>
    <div class="power-modal-title" style="color:#dc2626">العد التنازلي القاتل</div>
    <div class="power-modal-desc">كل ثانية تعدّي على الخصم = ١.٦٦٪ أقل من النقاط<br>لو جاوب في الثانية الأخيرة = ٠ نقطة!</div>
    <div class="power-modal-btns">
      <button class="btn-confirm-power" style="background:#dc2626;color:white;" onclick="confirmModalPower('deadly')">تفعيل</button>
      <button class="btn-cancel-power" onclick="cancelModalPower()">إلغاء</button>
    </div>
  </div>
</div>

<!-- FOG MODAL -->
<div class="power-modal" id="fog-modal">
  <div class="power-modal-box" style="border-color:#64748b; box-shadow:0 0 40px rgba(100,116,139,.3);">
    <div class="power-modal-icon">🌫️</div>
    <div class="power-modal-title" style="color:#94a3b8">ضبابية السؤال</div>
    <div class="power-modal-desc">تخفّي قيمة النقاط على البورد وتخلط ترتيب الأسئلة — الخصم مش هيعرف بيختار سؤال ٢٠٠ ولا ٦٠٠!</div>
    <div class="power-modal-btns">
      <button class="btn-confirm-power" style="background:#475569;color:white;" onclick="confirmModalPower('fog')">تفعيل</button>
      <button class="btn-cancel-power" onclick="cancelModalPower()">إلغاء</button>
    </div>
  </div>
</div>

<!-- FINAL WAGER MODAL -->
<div class="power-modal" id="finalWager-modal">
  <div class="power-modal-box" style="border-color:#ec4899; box-shadow:0 0 40px rgba(236,72,153,.3);">
    <div class="power-modal-icon">💸</div>
    <div class="power-modal-title" style="color:#ec4899">الرهان الأخير</div>
    <div class="power-modal-desc">بعد انتهاء كل الأسئلة، تتفتح جولة الرهان الأخير!<br>كل فريق يراهن بنقاط على سؤال ٦٠٠ صعب 🔥</div>
    <div class="power-modal-btns">
      <button class="btn-confirm-power" style="background:#ec4899;color:white;" onclick="confirmModalPower('finalWager')">تفعيل</button>
      <button class="btn-cancel-power" onclick="cancelModalPower()">إلغاء</button>
    </div>
  </div>
</div>

<!-- FINAL WAGER OVERLAY -->
<div id="final-wager-overlay">
  <div class="fw-header">
    <div class="fw-title">💸 الرهان الأخير 💸</div>
    <div class="fw-subtitle">كل فريق يراهن على سؤال ٦٠٠ نقطة</div>
  </div>
  <div class="fw-cat-reveal" id="fw-cat-name">الكاتيجوري</div>
  <div id="fw-wager-links"></div>
  <div id="fw-wager-status" style="display:flex;gap:16px;justify-content:center;margin-bottom:10px;font-size:13px;font-weight:700;"></div>
  <div class="fw-teams-row">
    <div class="fw-team-col t1">
      <div class="fw-team-name" id="fw-t1-name">الفريق الأول</div>
      <div class="fw-team-score" id="fw-t1-score">0</div>
      <div class="fw-wager-label">رهانك (الحد الأقصى ١٠٠٠)</div>
      <input class="fw-wager-input" id="fw-wager-1" type="number" min="0" max="1000" placeholder="0">
      <div class="fw-wager-max" id="fw-max-1">الحد الأقصى: ١٠٠٠</div>
    </div>
    <div class="fw-team-col t2">
      <div class="fw-team-name" id="fw-t2-name">الفريق الثاني</div>
      <div class="fw-team-score" id="fw-t2-score">0</div>
      <div class="fw-wager-label">رهانك (الحد الأقصى ١٠٠٠)</div>
      <input class="fw-wager-input" id="fw-wager-2" type="number" min="0" max="1000" placeholder="0">
      <div class="fw-wager-max" id="fw-max-2">الحد الأقصى: ١٠٠٠</div>
    </div>
  </div>
  <div class="fw-actions" id="fw-phase-bet">
    <button class="fw-btn fw-btn-primary" onclick="fwStartQuestion()">عرض السؤال ▶</button>
  </div>
  <div class="fw-question-box" id="fw-question-box">
    <div class="fw-q-text" id="fw-q-text">السؤال</div>
    <img id="fw-q-image" src="" alt="" style="display:none;max-width:100%;max-height:220px;border-radius:12px;margin-bottom:10px;border:1px solid var(--border);object-fit:contain;">
    <div id="fw-q-board" style="display:none;width:100%;max-width:300px;aspect-ratio:1/1;margin:0 auto 10px;direction:ltr!important;"></div>
    <div id="fw-fut-card" style="display:none;"></div>
    <div id="fw-fpl-card" style="display:none;"></div>
    <div class="fw-timer-section" id="fw-timer-section">
      <div class="timer-ring-wrap" style="width:56px;height:56px;">
        <svg viewBox="0 0 68 68" style="transform:rotate(-90deg);width:100%;height:100%;">
          <circle class="timer-circle-bg" cx="34" cy="34" r="30"/>
          <circle class="timer-circle-fg" id="fw-timer-ring" cx="34" cy="34" r="30"/>
        </svg>
        <div class="timer-num" id="fw-timer-num" style="font-size:16px;">30</div>
      </div>
      <div style="flex:1;">
        <div class="timer-label" id="fw-timer-label">اضغط لبدأ الوقت</div>
        <div class="timer-team-indicator" id="fw-timer-team"></div>
      </div>
    </div>
    <div class="fw-actions" id="fw-phase-timers">
      <button class="fw-btn fw-btn-primary" id="fw-btn-t1-timer" onclick="fwStartTimer(1)">⏱ وقت الفريق الأول</button>
      <button class="fw-btn fw-btn-primary" id="fw-btn-t2-timer" onclick="fwStartTimer(2)" disabled>⏱ وقت الفريق الثاني</button>
      <button class="fw-btn" style="background:var(--surface2);border:1px solid var(--border);color:var(--text);" onclick="fwRevealAnswer()">إظهار الإجابة</button>
    </div>
    <div class="fw-answer-box" id="fw-answer-box">
      <div class="fw-answer-label">الإجابة الصحيحة</div>
      <div class="fw-answer-text" id="fw-answer-text">-</div>
      <img id="fw-answer-image" src="" alt="" style="display:none;max-width:100%;max-height:200px;border-radius:10px;margin-top:8px;object-fit:contain;">
    </div>
    <!-- إجابات الفريقين (من الموبايل) -->
    <div id="fw-team-answers" style="display:none;margin-top:10px;border-radius:12px;overflow:hidden;border:1px solid var(--border);">
      <div style="background:rgba(236,72,153,.1);padding:8px 14px;font-size:12px;font-weight:700;color:#ec4899;letter-spacing:1px;">📱 إجابات الفريقين</div>
      <div style="padding:12px 14px;display:flex;flex-direction:column;gap:8px;">
        <div>
          <div id="fw-ans-t1-label" style="font-size:11px;color:var(--team1);font-weight:700;margin-bottom:3px;">الفريق الأول</div>
          <div id="fw-ans-t1-text" style="background:var(--surface2);border-radius:8px;padding:8px 12px;font-size:15px;font-weight:700;color:var(--text);text-align:right;">—</div>
        </div>
        <div>
          <div id="fw-ans-t2-label" style="font-size:11px;color:var(--team2);font-weight:700;margin-bottom:3px;">الفريق الثاني</div>
          <div id="fw-ans-t2-text" style="background:var(--surface2);border-radius:8px;padding:8px 12px;font-size:15px;font-weight:700;color:var(--text);text-align:right;">—</div>
        </div>
      </div>
    </div>
  </div>
  <div class="fw-judge-grid" id="fw-judge-section" style="display:none;">
    <button class="fw-judge-btn" style="border-color:var(--accent3);color:var(--accent3);" onclick="fwJudge('both')">الفريقين صح ✅</button>
    <button class="fw-judge-btn" style="border-color:var(--card-red);color:var(--card-red);" onclick="fwJudge('none')">الفريقين غلط ❌</button>
    <button class="fw-judge-btn" id="fw-judge-t1" style="border-color:var(--team1);color:var(--team1);" onclick="fwJudge('t1')">صح الفريق 1 فقط ✅</button>
    <button class="fw-judge-btn" id="fw-judge-t2" style="border-color:var(--team2);color:var(--team2);" onclick="fwJudge('t2')">صح الفريق 2 فقط ✅</button>
  </div>
</div>

<!-- DOUBLE DRAMA OVERLAY -->
<div id="double-drama-overlay">
  <div class="drama-lightning"></div>
  <div class="drama-pts-label">⚡ سؤال مميز ⚡</div>
  <div class="drama-main-text">DOUBLE<br>POINTS</div>
  <div class="drama-sub-text">النقاط مضاعفة 🔥</div>
</div>

<div class="modal-overlay" id="q-modal">
  <div class="modal-box">
    <div class="modal-top">
      <div class="modal-cat-label" id="modal-cat-label">كاتيجوري</div>
      <div class="modal-top-row">
        <div style="flex:1;">
          <div class="modal-question-text" id="modal-q-text">السؤال</div>
          <img id="modal-q-image" src="" alt="صورة السؤال" style="display:none; max-width: 100%; max-height: 250px; border-radius: 12px; margin-top: 15px; border: 1px solid var(--border); object-fit: contain;">
          <div id="interactive-board" style="display:none; width: 100%; max-width: 350px; aspect-ratio: 1 / 1; margin: 15px auto 0; direction: ltr !important;"></div>
          <div id="fpl-card-container" style="display:none;"></div>
          <div id="goal-map-ui" style="display:none; width:100%; flex-direction:column; align-items:center; gap:8px; margin-top:14px; margin-bottom:10px;">
              <div class="gm-dots-row">
                <span class="gm-dots-lbl">آخر 6 خطوات قبل الهدف</span>
                <div class="gm-dots" id="gm-dots">
                  <div class="gm-dot"></div><div class="gm-dot"></div><div class="gm-dot"></div>
                  <div class="gm-dot"></div><div class="gm-dot"></div><div class="gm-dot"></div>
                </div>
              </div>
              <div class="goal-pitch-container" id="pitch-container">
                  <canvas class="gm-trail-canvas" id="gm-trail-canvas"></canvas>
                  <svg class="goal-svg" id="pitch-svg"></svg>
                  <div class="goal-ball" id="match-ball" style="display:none;"></div>
                  <canvas class="gm-conf-canvas" id="gm-conf-canvas"></canvas>
                  <div class="gm-goal-overlay" id="gm-goal-overlay">
                    <div class="gm-goal-word">GOAL!</div>
                    <div class="gm-goal-name" id="gm-goal-name">-</div>
                    <div class="gm-goal-sub" id="gm-goal-sub">سجّل الهدف ⚽</div>
                  </div>
              </div>
              <div class="gm-legend">
                <div class="gm-legend-item"><span class="gm-ld"></span>تمريرة</div>
                <div class="gm-legend-item"><span class="gm-lc"></span>انطلاق بالكرة</div>
                <div class="gm-legend-item"><span class="gm-ls"></span>تسديدة</div>
              </div>
              <div style="display:flex; gap:10px; margin-top:2px;">
                  <button id="btn-play-goal" onclick="playGoalAnimation()" style="padding:8px 25px;font-size:15px;background:#f59e0b;color:#000;border:none;border-radius:8px;font-weight:700;cursor:pointer;font-family:'Cairo',sans-serif;">▶ شاهد الهجمة</button>
                  <button id="btn-replay-goal" onclick="gmReset();playGoalAnimation()" style="display:none;padding:8px 20px;font-size:15px;background:#4f8ef7;color:white;border:none;border-radius:8px;font-weight:700;cursor:pointer;font-family:'Cairo',sans-serif;">↺ إعادة</button>
              </div>
          </div>

          <!-- GOAL SORT UI -->
          <div id="goal-sort-ui" style="display:none; width:100%; flex-direction:column; align-items:center; gap:10px; margin-top:10px; margin-bottom:8px;">
            <div class="gs-match-header">
              <div class="gs-match-title" id="gs-title">-</div>
              <div class="gs-match-meta">
                <span id="gs-competition">-</span>
                <span class="gs-score-badge" id="gs-score">-</span>
              </div>
            </div>
            <div class="gs-hint">اسحب الكارتات وعيد ترتيبها من الأقدم للأحدث</div>
            <div id="gs-list"></div>
            <div id="gs-result"></div>
          </div>

          <!-- JERSEY NUMBER UI -->
          <div id="jersey-number-ui" style="display:none; width:100%; flex-direction:column; align-items:center; gap:14px; margin-top:8px;">
            <div class="jn-context">
              <div class="jn-context-team" id="jn-team-name">-</div>
              <div class="jn-context-season" id="jn-season">-</div>
            </div>
            <div class="jn-jersey-wrap" id="jn-jersey-wrap">
              <!-- SVG filled by JS -->
            </div>
            <div class="jn-hint">ما هو رقم القميص؟ 👕</div>
          </div>
        </div>
        <div class="double-reveal-badge" id="double-badge">⚡ Double Points ⚡</div>
      </div>
      <div class="modal-pts-badge" id="modal-pts-badge">200 نقطة</div>
    </div>

    <!-- MINI SCOREBOARD -->
    <div class="modal-mini-score">
      <div class="mms-team">
        <div>
          <div class="mms-name team1-color" id="mms-t1-name">-</div>
          <div class="mms-score team1-color" id="mms-t1-score">0</div>
        </div>
      </div>
      <div class="mms-vs">VS</div>
      <div class="mms-team">
        <div>
          <div class="mms-name team2-color" id="mms-t2-name">-</div>
          <div class="mms-score team2-color" id="mms-t2-score">0</div>
        </div>
      </div>
    </div>

    <div class="modal-body">
      <div class="active-power-banner" id="active-power-banner"></div>

      <div class="timer-row" id="timer-row">
        <div class="timer-ring-wrap">
          <svg viewBox="0 0 68 68">
            <circle class="timer-circle-bg" cx="34" cy="34" r="30"/>
            <circle class="timer-circle-fg" id="timer-ring" cx="34" cy="34" r="30"/>
          </svg>
          <div class="timer-num" id="timer-num">-</div>
        </div>
        <div class="timer-info">
          <div class="timer-label" id="timer-label">اضغط "بدأ الوقت" للبدء</div>
          <div class="timer-team-indicator" id="timer-team-indicator"></div>
        </div>
      </div>

      <div id="phase-pre">
        <div class="phase-controls">
          <button class="btn-modal btn-start-timer" onclick="startMainTimer()">⏱ بدأ الوقت</button>
          <button class="btn-modal btn-reveal" onclick="skipToReveal()">إظهار الإجابة</button>
        </div>
      </div>

      <div id="phase-main" style="display:none;">
        <div class="phase-controls">
          <button class="btn-modal btn-pass" id="btn-pass" onclick="passToTeam2()">🔄 فرصة الفريق الثاني (١٠ ث)</button>
          <button class="btn-modal btn-reveal" onclick="skipToReveal()">إظهار الإجابة</button>
        </div>
      </div>

      <div id="phase-pass" style="display:none;">
        <div class="phase-controls">
          <button class="btn-modal btn-reveal" onclick="skipToReveal()">إظهار الإجابة</button>
        </div>
      </div>



      <div id="diagnosis-ui">
        <div class="diagnosis-team-pill" id="diagnosis-team-pill">دور الفريق</div>
        <div class="diagnosis-case-card">
          <div class="diagnosis-case-title">CASE PRESENTATION</div>
          <div class="diagnosis-progress">
            <span id="diagnosis-progress-text">Clue 1 / 3</span>
            <span class="diagnosis-current-points" id="diagnosis-current-points">200 نقطة</span>
          </div>
        </div>
        <div class="diagnosis-clues" id="diagnosis-clues"></div>

        <!-- تايمر مرئي -->
        <div id="diagnosis-timer-row" style="display:none; align-items:center; gap:14px; background:var(--surface2); border-radius:14px; padding:10px 16px; margin-bottom:10px; border:1px solid var(--border);">
          <div style="position:relative; width:60px; height:60px; flex-shrink:0;">
            <svg viewBox="0 0 60 60" style="width:60px;height:60px;transform:rotate(-90deg);">
              <circle cx="30" cy="30" r="26" fill="none" stroke="rgba(255,255,255,.07)" stroke-width="5"/>
              <circle id="diagnosis-timer-ring" cx="30" cy="30" r="26" fill="none" stroke="#6c63ff" stroke-width="5"
                stroke-linecap="round" stroke-dasharray="163" stroke-dashoffset="0"
                style="transition:stroke-dashoffset 1s linear, stroke .4s;"/>
            </svg>
            <div id="diagnosis-timer-num" style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:18px;font-weight:900;color:var(--text);transition:color .3s;">30</div>
          </div>
          <div style="flex:1;">
            <div style="font-size:11px;color:var(--text-dim);margin-bottom:3px;">⏳ الوقت المتبقي</div>
            <div id="diagnosis-timer-label" style="font-size:14px;font-weight:700;color:var(--text);">اضغط بدأ الوقت</div>
          </div>
        </div>

        <div class="diagnosis-answer-row">
          <input type="text" id="diagnosis-guess-input" class="input-field" placeholder="اكتب التشخيص هنا..." autocomplete="off">
          <button class="btn-primary" id="diagnosis-guess-btn" style="max-width:170px;margin:0;" onclick="submitDiagnosisGuess()">تأكيد</button>
        </div>
        <div class="diagnosis-actions">
          <button class="btn-modal btn-start-timer" id="diagnosis-start-btn" onclick="startDiagnosisClueTimer()">⏱ بدأ الوقت</button>
          <button class="btn-modal btn-reveal" onclick="finishDiagnosisRound(false, true)">إنهاء السؤال</button>
        </div>
        <div class="diagnosis-hint" id="diagnosis-hint">كل محاولة خاطئة تكشف clue جديدة وتقلل النقاط.</div>
        <div class="diagnosis-result" id="diagnosis-result"></div>
      </div>

      <div class="answer-section" id="answer-section">
        <div class="answer-label">الإجابة الصحيحة</div>
        <div class="answer-text" id="answer-text">-</div>
        <img id="answer-original-image" src="" alt="الصورة الأصلية" style="display:none; max-width: 100%; max-height: 250px; border-radius: 12px; margin-top: 15px; border: 1px solid rgba(0,212,170,.3); object-fit: contain; box-shadow: 0 4px 15px rgba(0,0,0,0.2);">
      </div>

      <div class="scoring-section" id="scoring-section">
        <div class="modal-powers shown" id="powers-red" style="margin-bottom:10px;">
          <span class="modal-powers-label" id="red-powers-label">🟥 كارت أحمر (الفريق الآخر):</span>
          <button class="modal-power-btn red-p" id="mred-other" onclick="useModalPower('other','red')">🟥 كارت أحمر</button>
        </div>

        <div class="scoring-teams">
          <div class="scoring-team-col t1">
            <div class="scoring-team-name" id="score-t1-name">الفريق الأول</div>
            <div id="score-players-t1"></div>
          </div>
          <div class="scoring-team-col t2">
            <div class="scoring-team-name" id="score-t2-name">الفريق الثاني</div>
            <div id="score-players-t2"></div>
          </div>
        </div>
        <button class="btn-nobody" onclick="awardNobody()">لا أحد 🚫</button>
        <button class="btn-confirm-score" id="btn-confirm" onclick="confirmScore()" disabled>تأكيد وإضافة النقاط ✓</button>
      </div>
    </div>
  </div>
</div>

<div class="power-modal" id="hole-modal">
  <div class="power-modal-box hole-modal">
    <div class="power-modal-icon">🕳️</div>
    <div class="power-modal-title" style="color:var(--hole)">الحفرة</div>
    <div class="power-modal-desc" id="hole-modal-desc">لو أجاب صح ✅ — يأخذ النقاط وتُخصم من الفريق الآخر<br>لو أجاب غلط ❌ — لا شيء يحدث<br><small style="color:var(--accent2)">⚠️ تشتغل فقط لو الفريق اللي فعّلها هو اللي أجاب</small></div>
    <div class="power-modal-btns">
      <button class="btn-confirm-power" style="background:var(--hole);color:white;" onclick="confirmModalPower('hole')">تفعيل</button>
      <button class="btn-cancel-power" onclick="cancelModalPower()">إلغاء</button>
    </div>
  </div>
</div>

<div class="power-modal" id="yellow-modal">
  <div class="power-modal-box yellow-modal">
    <div class="power-modal-icon">🟨</div>
    <div class="power-modal-title" style="color:var(--card-yellow)">الكارت الأصفر</div>
    <div class="power-modal-desc" id="yellow-modal-desc">يُستخدم من الفريق الآخر قبل الإجابة<br>لو أجاب صح ✅ — نص النقاط بس<br>لو أجاب غلط ❌ — ينقص نص نقاط السؤال</div>
    <div class="power-modal-btns">
      <button class="btn-confirm-power" style="background:var(--card-yellow);color:#000;" onclick="confirmModalPower('yellow')">تفعيل</button>
      <button class="btn-cancel-power" onclick="cancelModalPower()">إلغاء</button>
    </div>
  </div>
</div>

<div class="power-modal" id="red-modal">
  <div class="power-modal-box red-modal">
    <div class="power-modal-icon">🟥</div>
    <div class="power-modal-title" style="color:var(--card-red)">الكارت الأحمر</div>
    <div class="power-modal-desc" id="red-modal-desc">يُستخدم من الفريق الآخر بعد ما يجاوب صح ✅<br>يلغي نقاط السؤال — الفريق ما ياخدش حاجة</div>
    <div class="power-modal-btns">
      <button class="btn-confirm-power" style="background:var(--card-red);color:white;" onclick="confirmModalPower('red')">تفعيل</button>
      <button class="btn-cancel-power" onclick="cancelModalPower()">إلغاء</button>
    </div>
  </div>
</div>

<div class="power-modal" id="doubleAns-modal">
  <div class="power-modal-box" style="border-color:#00d4aa; box-shadow: 0 0 40px rgba(0,212,170,.25);">
    <div class="power-modal-icon">💬</div>
    <div class="power-modal-title" style="color:#00d4aa;">الإجابة مرتين</div>
    <div class="power-modal-desc">لصاحب السؤال — يحق له إجابة ثانية لو الأولى غلط<br>لو الثانية صح ✅ — ياخد النقاط عادي<br>لو الثانية غلط ❌ — لا شيء</div>
    <div class="power-modal-btns">
      <button class="btn-confirm-power" style="background:#00d4aa;color:#000;" onclick="confirmModalPower('doubleAns')">تفعيل</button>
      <button class="btn-cancel-power" onclick="cancelModalPower()">إلغاء</button>
    </div>
  </div>
</div>

{% raw %}<script>
// ============================================================
// SOUND ENGINE (Web Audio API)
// ============================================================
const SFX = {
  ctx: null,
  muted: false,

  _ctx() {
    if (!this.ctx) this.ctx = new (window.AudioContext || window.webkitAudioContext)();
    if (this.ctx.state === 'suspended') this.ctx.resume();
    return this.ctx;
  },

  toggle() {
    this.muted = !this.muted;
    document.getElementById('mute-btn').textContent = this.muted ? '🔇' : '🔊';
  },

  _tone(freq, type, start, end, vol = 0.25, freqEnd = null) {
    try {
      const ctx = this._ctx();
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.type = type;
      osc.frequency.setValueAtTime(freq, start);
      if (freqEnd !== null) osc.frequency.linearRampToValueAtTime(freqEnd, end);
      gain.gain.setValueAtTime(vol, start);
      gain.gain.exponentialRampToValueAtTime(0.001, end);
      osc.start(start);
      osc.stop(end + 0.01);
    } catch(e) {}
  },

  play(type) {
    if (this.muted) return;
    try {
      const ctx = this._ctx();
      const t = ctx.currentTime;
      ({
        open:     () => { this._tone(180,'sine',t,t+0.08,0.18,380); this._tone(380,'sine',t+0.06,t+0.22,0.14,560); },
        start:    () => { this._tone(440,'sine',t,t+0.12,0.22); this._tone(660,'sine',t+0.1,t+0.28,0.18); },
        tick:     () => this._tone(1000,'square',t,t+0.055,0.07),
        timeout:  () => { [0,.18,.36].forEach(d => this._tone(280,'sawtooth',t+d,t+d+0.14,0.2)); },
        pass:     () => { this._tone(320,'sine',t,t+0.1,0.2,520); this._tone(520,'sine',t+0.09,t+0.28,0.15,380); },
        hole:     () => { this._tone(70,'sawtooth',t,t+0.45,0.3,45); this._tone(140,'sawtooth',t+0.08,t+0.55,0.18,90); this._tone(280,'sine',t,t+0.12,0.12,120); },
        yellow:   () => { this._tone(900,'sine',t,t+0.07,0.2,1100); this._tone(700,'sine',t+0.08,t+0.22,0.14); },
        red:      () => { this._tone(180,'sawtooth',t,t+0.18,0.3); this._tone(130,'sawtooth',t+0.12,t+0.4,0.22,80); },
        double:   () => [523,659,784,1047].forEach((f,i) => this._tone(f,'sine',t+i*0.09,t+i*0.09+0.22,0.18)),
        score:    () => { this._tone(523,'sine',t,t+0.12,0.22); this._tone(659,'sine',t+0.09,t+0.2,0.2); this._tone(784,'sine',t+0.18,t+0.32,0.22); },
        nobody:   () => { this._tone(380,'sine',t,t+0.22,0.2,290); this._tone(290,'sine',t+0.2,t+0.5,0.15,220); },
        // Double drama: epic ascending + reverb feel
        doubledrama: () => {
          // Low rumble build-up
          this._tone(60,'sawtooth',t,t+0.6,0.18,80);
          this._tone(80,'sawtooth',t+0.1,t+0.7,0.14,110);
          // Ascending fanfare hits
          [[440,t+0.3],[554,t+0.5],[659,t+0.65],[880,t+0.8],[1109,t+0.95],[1318,t+1.05]].forEach(([f,st]) => {
            this._tone(f,'sine',st,st+0.22,0.24);
            this._tone(f*1.5,'sine',st+0.04,st+0.18,0.1);
          });
          // Final big chord
          [523,659,784,1047].forEach((f,i) => this._tone(f,'sine',t+1.1+i*0.04,t+1.8,0.2));
        },
        fanfare:  () => [523,523,784,784,880,880,1047,784,1047].forEach((f,i) => this._tone(f,'sine',t+i*0.1,t+i*0.1+0.16,0.22)),
      })[type]?.();
    } catch(e) {}
  }
};

// ============================================================
// VISUAL FX
// ============================================================
function spawnParticles(x, y, color, count = 22) {
  for (let i = 0; i < count; i++) {
    const p = document.createElement('div');
    const size = 5 + Math.random() * 9;
    const isSquare = Math.random() > 0.6;
    p.style.cssText = `
      position:fixed;left:${x}px;top:${y}px;
      width:${size}px;height:${size}px;
      background:${color};
      border-radius:${isSquare ? '2px' : '50%'};
      pointer-events:none;z-index:9998;
      transform:translate(-50%,-50%);
      box-shadow:0 0 ${size}px ${color};
    `;
    document.body.appendChild(p);
    const angle = (i / count) * Math.PI * 2 + (Math.random() - 0.5) * 0.5;
    const dist = 50 + Math.random() * 130;
    const tx = Math.cos(angle) * dist;
    const ty = Math.sin(angle) * dist;
    const rot = (Math.random() - 0.5) * 900;
    const anim = p.animate([
      { transform: `translate(-50%,-50%) scale(1) rotate(0deg)`, opacity: 1 },
      { transform: `translate(calc(-50% + ${tx}px), calc(-50% + ${ty}px)) scale(0) rotate(${rot}deg)`, opacity: 0 }
    ], { duration: 550 + Math.random() * 500, easing: 'cubic-bezier(0,.2,.8,1)', fill: 'forwards' });
    anim.onfinish = () => p.remove();
  }
}

function flashScreen(color) {
  const flash = document.createElement('div');
  flash.style.cssText = `
    position:fixed;inset:0;pointer-events:none;z-index:9997;
    background:radial-gradient(ellipse at center,${color}55 0%,transparent 70%);
  `;
  document.body.appendChild(flash);
  flash.animate([{ opacity: 1 },{ opacity: 0 }], { duration: 550, fill: 'forwards' })
    .onfinish = () => flash.remove();
}

function animateScoreEl(teamNum) {
  const el = document.getElementById(`score-team${teamNum}`);
  if (!el) return;
  el.classList.remove('score-bump-anim');
  void el.offsetWidth;
  el.classList.add('score-bump-anim');
  el.addEventListener('animationend', () => el.classList.remove('score-bump-anim'), { once: true });
}

function spawnEndFireworks() {
  const colors = ['var(--gold)','var(--accent)','var(--accent2)','var(--accent3)','#ff9500'];
  let shots = 0;
  const iv = setInterval(() => {
    const x = 100 + Math.random() * (window.innerWidth - 200);
    const y = 80 + Math.random() * (window.innerHeight * 0.5);
    spawnParticles(x, y, colors[Math.floor(Math.random() * colors.length)], 28);
    shots++;
    if (shots >= 6) clearInterval(iv);
  }, 300);
}

// ============================================================
// STATE & AUTH VARIABLES
// ============================================================
let authData = { token: null, username: null };
let isRegisterMode = false;

let state = {
  teams: { 1:{name:'الفريق الأول',players:[]}, 2:{name:'الفريق الثاني',players:[]} },
  scores: { 1:0, 2:0 },
  playerScores: {}, playerAnswers: {},
  questionAnswers: {},
  selectedCategories: [],
  gameData: null,
  doubleInfo: null,
  powers: {
    1:{hole:false,yellow:false,red:false,doubleAns:false,mute:false,dictator:false,shield:false,bomb:false,extraTurn:false,finalWager:false,deadly:false,fog:false,wheel:false},
    2:{hole:false,yellow:false,red:false,doubleAns:false,mute:false,dictator:false,shield:false,bomb:false,extraTurn:false,finalWager:false,deadly:false,fog:false,wheel:false}
  },
  teamPowerPool: { 1:[], 2:[] },
  activePower: null,
  pendingModalPower: null,
  mutedPlayer: null,
  dictatorPending: null,
  shieldActive: {1:0, 2:0},
  fogActive: null,
  deadlyCountdownActive: false,
  deadlyTimeLeft: 60,
  finalWagerDone: false,
  wheelDone: false,
  currentQ: null,
  timerInterval: null,
  timerPhase: null,
  selectedWinner: null,
  currentTurn: 1,
};



let diagnosisState = {
  active: false,
  q: null,
  cat: null,
  isDouble: false,
  currentClueIndex: 0,
  currentValue: 0,
  timeLeft: 0,
  interval: null,
  isJudging: false,
};

// ============================================================
// ANIMATED BACKGROUND CANVAS
// ============================================================
(function initBgCanvas() {
  const canvas = document.getElementById('bg-canvas');
  const ctx = canvas.getContext('2d');
  const COLORS = ['rgba(108,99,255,', 'rgba(255,107,157,', 'rgba(0,212,170,', 'rgba(255,215,0,'];

  let W, H, particles, lines;

  function resize() {
    W = canvas.width  = window.innerWidth;
    H = canvas.height = window.innerHeight;
  }

  function mkParticle() {
    const c = COLORS[Math.floor(Math.random()*COLORS.length)];
    return {
      x: Math.random()*W, y: Math.random()*H,
      vx: (Math.random()-.5)*.35, vy: (Math.random()-.5)*.35,
      r: 1.2 + Math.random()*2.2,
      alpha: .12 + Math.random()*.18,
      color: c,
      pulse: Math.random()*Math.PI*2,
      pulseSpeed: .008 + Math.random()*.014,
    };
  }

  function init() {
    resize();
    const count = Math.min(90, Math.floor(W*H/14000));
    particles = Array.from({length:count}, mkParticle);
  }

  function drawFrame() {
    ctx.clearRect(0,0,W,H);

    // soft gradient wash
    const grd = ctx.createRadialGradient(W*.2,H*.2,0, W*.2,H*.2, W*.7);
    grd.addColorStop(0,'rgba(108,99,255,.055)');
    grd.addColorStop(1,'transparent');
    ctx.fillStyle = grd; ctx.fillRect(0,0,W,H);
    const grd2 = ctx.createRadialGradient(W*.82,H*.8,0, W*.82,H*.8, W*.55);
    grd2.addColorStop(0,'rgba(255,107,157,.04)');
    grd2.addColorStop(1,'transparent');
    ctx.fillStyle = grd2; ctx.fillRect(0,0,W,H);

    // connection lines between nearby particles
    for (let i=0;i<particles.length;i++) {
      for (let j=i+1;j<particles.length;j++) {
        const a=particles[i], b=particles[j];
        const d=Math.hypot(a.x-b.x,a.y-b.y);
        if (d<120) {
          ctx.beginPath();
          ctx.moveTo(a.x,a.y); ctx.lineTo(b.x,b.y);
          ctx.strokeStyle = `rgba(108,99,255,${.04*(1-d/120)})`;
          ctx.lineWidth = .6;
          ctx.stroke();
        }
      }
    }

    // particles
    particles.forEach(p => {
      p.pulse += p.pulseSpeed;
      const pulse = Math.sin(p.pulse)*.5+.5;
      const r = p.r + pulse*1.2;
      const a = p.alpha * (.6 + pulse*.4);
      ctx.beginPath();
      ctx.arc(p.x, p.y, r, 0, Math.PI*2);
      ctx.fillStyle = p.color + a + ')';
      ctx.fill();

      p.x += p.vx; p.y += p.vy;
      if (p.x<-10) p.x=W+10; if (p.x>W+10) p.x=-10;
      if (p.y<-10) p.y=H+10; if (p.y>H+10) p.y=-10;
    });

    requestAnimationFrame(drawFrame);
  }

  window.addEventListener('resize', () => { resize(); particles.forEach(p=>{ p.x=Math.min(p.x,W); p.y=Math.min(p.y,H); }); });
  init();
  drawFrame();
})();

// ============================================================
// SYSTEM INIT & PERSISTENCE
// ============================================================
window.onload = () => {
  const savedAuth = localStorage.getItem('hq_auth');
  if (savedAuth) {
    authData = JSON.parse(savedAuth);
    document.getElementById('logged-in-user').textContent = authData.username;
    if (!loadGameState()) {
      showPage('setup');
    }
  }
};

function saveGameState() {
  if (state.gameData) {
    const stateToSave = { ...state, currentQ: null }; 
    localStorage.setItem('hq_state', JSON.stringify(stateToSave));
  }
}

function loadGameState() {
  const saved = localStorage.getItem('hq_state');
  if (saved) {
    const parsedState = JSON.parse(saved);
    if (parsedState.gameData) {
      state = parsedState;
      // Ensure new fields exist if loading old save
      state.teamPowerPool = state.teamPowerPool || {1:[],2:[]};
      state.mutedPlayer = state.mutedPlayer || null;
      state.dictatorPending = state.dictatorPending || null;
      state.shieldActive = state.shieldActive || {1:0,2:0};
      state.fogActive = state.fogActive || null;
      state.deadlyCountdownActive = state.deadlyCountdownActive || false;
      state.deadlyTimeLeft = state.deadlyTimeLeft || 60;
      state.finalWagerDone = state.finalWagerDone || false;
      state.wheelDone = state.wheelDone || false;
      buildGameBoard(!!state.fogActive);
      updateGameHeader();
      updatePowerBanners();
      refreshBoardPowers();
      if (state.fogActive) applyFogToBoard();
      state.gameData.forEach((cat, ci) => {
        cat.questions.forEach((q, qi) => {
          if (q.isDone) {
            const btn = document.getElementById(`qbtn-${ci}-${qi}`);
            if (btn) {
              const key = `${ci}-${qi}`;
              const qa = state.questionAnswers[key];
              if (qa && qa.team > 0 && qa.playerName) {
                markBtnAnswered(btn, qa.team, qa.playerName);
              } else {
                markBtnNobody(btn);
              }
            }
          }
        });
      });
      showPage('game');
      return true;
    }
  }
  return false;
}

function clearGameState() {
  localStorage.removeItem('hq_state');
}

function showToast(msg, color) {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.style.borderColor = color || 'var(--border)';
  t.style.color = color || 'var(--text)';
  t.classList.add('show');
  setTimeout(() => t.classList.remove('show'), 2500);
}

// ============================================================
// AUTHENTICATION
// ============================================================
function toggleAuthMode() {
  isRegisterMode = !isRegisterMode;
  document.getElementById('auth-title').textContent = isRegisterMode ? 'إنشاء حساب جديد' : 'تسجيل الدخول';
  document.getElementById('btn-auth').textContent = isRegisterMode ? 'سجل' : 'دخول';
  document.getElementById('auth-switch').textContent = isRegisterMode ? 'لديك حساب بالفعل؟ سجل دخول' : 'ليس لديك حساب؟ سجل الآن';
}

async function handleAuth() {
  const username = document.getElementById('auth-username').value.trim();
  const password = document.getElementById('auth-password').value;
  if(!username || !password) return showToast('ادخل البيانات كاملة','var(--accent2)');

  const endpoint = isRegisterMode ? '/api/register' : '/api/login';
  try {
    const res = await fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password })
    });
    const data = await res.json();
    if (data.error) throw new Error(data.error);
    
    authData = { token: data.token, username: data.username };
    localStorage.setItem('hq_auth', JSON.stringify(authData));
    document.getElementById('logged-in-user').textContent = authData.username;
    showPage('setup');
    showToast('تم بنجاح!','var(--accent3)');
  } catch(e) {
    showToast(e.message, 'var(--accent2)');
  }
}

function logout() {
  localStorage.removeItem('hq_auth');
  clearGameState();
  authData = { token: null, username: null };
  document.getElementById('auth-username').value = '';
  document.getElementById('auth-password').value = '';
  showPage('auth');
}

// ============================================================
// SETUP
// ============================================================
function addPlayer(team) {
  const container = document.getElementById(`players${team}`);
  const count = container.querySelectorAll('.player-input-row').length + 1;
  const arabicNums = ['١','٢','٣','٤','٥','٦','٧','٨','٩','١٠'];
  const row = document.createElement('div');
  row.className = 'player-input-row';
  row.innerHTML = `<span class="player-num">${arabicNums[count-1]||count}</span>
    <input type="text" class="input-field player-input" placeholder="اسم اللاعب">
    <button class="btn-remove-player" onclick="removePlayer(this)">×</button>`;
  container.appendChild(row);
}
function removePlayer(btn) {
  const row = btn.closest('.player-input-row');
  const container = row.parentElement;
  if (container.querySelectorAll('.player-input-row').length > 1) { row.remove(); renumberPlayers(container); }
}
function renumberPlayers(container) {
  const arabicNums = ['١','٢','٣','٤','٥','٦','٧','٨','٩','١٠'];
  container.querySelectorAll('.player-input-row').forEach((row,i) => { row.querySelector('.player-num').textContent = arabicNums[i]||(i+1); });
}
function getTeamPlayers(team) {
  return Array.from(document.querySelectorAll(`#players${team} .player-input`)).map(i=>i.value.trim()).filter(v=>v);
}
function goToCategories() {
  const t1name = document.getElementById('team1-name').value.trim()||'الفريق الأول';
  const t2name = document.getElementById('team2-name').value.trim()||'الفريق الثاني';
  const p1 = getTeamPlayers(1), p2 = getTeamPlayers(2);
  if (!p1.length||!p2.length) { alert('أضف لاعباً واحداً على الأقل لكل فريق'); return; }
  state.teams[1]={name:t1name,players:p1}; state.teams[2]={name:t2name,players:p2};
  state.selectedCategories = [];
  loadCategories(); showPage('categories');
}

// ============================================================
// CATEGORIES
// ============================================================
async function loadCategories() {
  try {
    const res = await fetch('/api/categories', {
        headers: { 'Authorization': authData.token }
    });
    if(res.status === 401) return logout();
    const data = await res.json();

    // --- تصحيح حساب الألعاب لكاتيجوري التشكيلات (كل ماتشين = لعبة واحدة) ---
    for (const cats of Object.values(data)) {
      for (const cat of cats) {
        if (cat.name === 'تشكيلات المباريات الكبرى') {
          try {
            const countRes = await fetch(
              `/api/lineup-count?file=${encodeURIComponent(cat.file)}`,
              { headers: { 'Authorization': authData.token } }
            );
            if (countRes.ok) {
              const countData = await countRes.json();
              cat.possible_games = countData.games;
            }
          } catch(e) {
            if (cat.possible_games === 0) cat.possible_games = 1;
          }
        }
      }
    }

    renderCategories(data);
  } catch(e) { document.getElementById('categories-container').innerHTML='<p style="color:var(--accent2);text-align:center;">خطأ في تحميل الكاتيجوريز</p>'; }
}
function renderCategories(data) {
  const container = document.getElementById('categories-container');
  container.innerHTML = '';
  for (const [group, cats] of Object.entries(data)) {
    const sec = document.createElement('div');
    sec.className = 'group-section';
    sec.innerHTML = `<div class="group-title">${group}</div><div class="categories-grid" id="grp-${group}"></div>`;
    container.appendChild(sec);
    const grid = sec.querySelector('.categories-grid');
    cats.forEach(cat => {
      const card = document.createElement('div');
      card.className = 'cat-card'+(cat.possible_games===0?' no-games':'');
      card.dataset.file = cat.file; card.dataset.name = cat.name;
      let gl='',gc='good';
      const isTikiCat = cat.questions && cat.questions.length > 0 && cat.questions[0]?.type === 'tiki';
      if (isTikiCat) {
        // تيكي تاكا تو: ما نبيّنش عدد الأسئلة المتبقية — البورد عشوائي دايماً
        gl = 'بورد عشوائي كل لعبة 🎲'; gc = 'good';
      } else if (cat.possible_games===0){gl='انتهت الأسئلة';gc='bad';}
      else if (cat.possible_games===1){gl='لعبة واحدة متبقية';gc='warn';}
      else gl=`${cat.possible_games} لعبة متبقية`;
      card.innerHTML = `<div class="cat-name">${cat.name}</div><div class="cat-games-left ${gc}">${gl}</div>`;
      if (cat.possible_games > 0) card.onclick = () => toggleCategory(card);
      grid.appendChild(card);
    });
  }
}
function toggleCategory(card) {
  const file=card.dataset.file, name=card.dataset.name;
  const idx = state.selectedCategories.findIndex(c=>c.file===file);
  if (idx>=0) { state.selectedCategories.splice(idx,1); card.classList.remove('selected'); }
  else {
    if (state.selectedCategories.length>=6) { alert('لا يمكن اختيار أكثر من ٦ كاتيجوريز'); return; }
    state.selectedCategories.push({file,name}); card.classList.add('selected');
  }
  const count = state.selectedCategories.length;
  document.getElementById('sel-count').textContent = count;
  document.getElementById('btn-start-game').disabled = count!==6;
  // sync sticky bar
  const stickyCount = document.getElementById('sel-count-sticky');
  if (stickyCount) stickyCount.textContent = count;
  const btnSticky = document.getElementById('btn-start-sticky');
  if (btnSticky) { btnSticky.disabled = count!==6; btnSticky.style.opacity = count===6?'1':'0.4'; btnSticky.style.cursor = count===6?'pointer':'not-allowed'; }
  const pips = document.querySelectorAll('#cat-sticky-pips .sticky-pip');
  pips.forEach((p,i) => { if(i<count) p.classList.add('filled'); else p.classList.remove('filled'); });
}

// ============================================================
// COUNTDOWN BEFORE GAME
// ============================================================
function showCountdown(callback) {
  const overlay  = document.getElementById('countdown-overlay');
  const numEl    = document.getElementById('cd-number');
  const labelEl  = document.getElementById('cd-label');
  const goEl     = document.getElementById('cd-go');
  document.getElementById('cd-t1-badge').textContent = state.teams[1].name;
  document.getElementById('cd-t2-badge').textContent = state.teams[2].name;

  overlay.classList.add('active');
  goEl.classList.remove('show');
  numEl.style.display = 'block';
  labelEl.style.display = 'block';

  const labels = ['استعدوا…','استعدوا…','ابدأ الأسئلة!'];
  const colors = ['var(--accent)','var(--accent2)','var(--gold)'];
  let count = 3;

  function spawnRing(color) {
    const r = document.createElement('div');
    r.className = 'cd-ring';
    r.style.cssText = `width:180px;height:180px;border-color:${color};left:50%;top:50%;transform:translate(-50%,-50%)`;
    overlay.appendChild(r);
    setTimeout(()=>r.remove(), 1050);
  }

  function tick() {
    numEl.classList.remove('pop','exit');
    void numEl.offsetWidth;
    numEl.textContent = count;
    numEl.style.background = `linear-gradient(135deg,${colors[3-count]},${colors[Math.min(3-count+1,2)]})`;
    numEl.style.webkitBackgroundClip = 'text';
    numEl.style.backgroundClip = 'text';
    numEl.classList.add('pop');
    labelEl.textContent = labels[3-count];
    spawnRing(colors[3-count]);
    SFX.play('tick');

    setTimeout(() => {
      numEl.classList.add('exit');
      setTimeout(() => {
        count--;
        if (count > 0) { tick(); }
        else {
          numEl.style.display = 'none';
          labelEl.style.display = 'none';
          goEl.classList.add('show');
          SFX.play('start');
          spawnParticles(window.innerWidth/2, window.innerHeight/2, 'var(--accent3)', 35);
          setTimeout(() => {
            overlay.classList.remove('active');
            goEl.classList.remove('show');
            callback();
          }, 900);
        }
      }, 280);
    }, 720);
  }
  tick();
}

async function startGame() {
  const files = state.selectedCategories.map(c=>c.file);
  try {
    const res = await fetch('/api/start-game',{
      method:'POST',
      headers:{'Content-Type':'application/json', 'Authorization': authData.token},
      body:JSON.stringify({selected_files:files})
    });
    const data = await res.json();
    if (data.error){alert(data.error);return;}
    
    state.gameData = data.categories;
    state.doubleInfo = data.double_points;
    state.scores = {1:0,2:0};
    state.currentTurn = 1;
    state.playerScores={}; state.playerAnswers={}; state.questionAnswers={};
    [...state.teams[1].players,...state.teams[2].players].forEach(p=>{state.playerScores[p]=0;state.playerAnswers[p]=0;});
    state.powers = {
      1:{hole:false,yellow:false,red:false,doubleAns:false,mute:false,dictator:false,shield:false,bomb:false,extraTurn:false,finalWager:false,deadly:false,fog:false,wheel:false},
      2:{hole:false,yellow:false,red:false,doubleAns:false,mute:false,dictator:false,shield:false,bomb:false,extraTurn:false,finalWager:false,deadly:false,fog:false,wheel:false}
    };
    state.activePower = null;
    state.mutedPlayer = null;
    state.dictatorPending = null;
    state.shieldActive = {1:0,2:0};
    state.fogActive = null;
    state.deadlyCountdownActive = false;
    state.deadlyTimeLeft = 60;
    state.finalWagerDone = false;
    state.wheelDone = false;
    assignRandomPowers();
    
    buildGameBoard(); 
    updateGameHeader(); 
    updatePowerBanners();
    refreshBoardPowers();

    showPage('game');
    showCountdown(() => { showPowerReveal(() => { saveGameState(); }); });
  } catch(e){alert('خطأ في بدء اللعبة');}
}

// ============================================================
// GAME BOARD & POWERS
// ============================================================
function buildGameBoard(fogMode) {
  document.getElementById('game-board-row1').innerHTML = '';
  document.getElementById('game-board-row2').innerHTML = '';

  const palettes = [
    ['#6c63ff','#ff6b9d'], ['#00d4aa','#6c63ff'], ['#ffd700','#ff6b9d'],
    ['#ff6b9d','#ff9500'], ['#4f8ef7','#00d4aa'], ['#8b5cf6','#ffd700'],
  ];

  state.gameData.forEach((cat, ci) => {
    const node = document.createElement('div');
    node.className = 'category-node';
    const [ca, cb] = palettes[ci % palettes.length];
    const pill = `<div class="cat-glass" style="--cat-color-a:${ca};--cat-color-b:${cb}"><div class="cat-glass-name">${cat.category}</div></div>`;

    let armsHTML = '<div class="q-arms">';

    if (fogMode) {
      // FOG MODE: single neutral button per category — picks random undone question
      const available = cat.questions.map((q,qi)=>({q,qi})).filter(({q})=>!q.isDone);
      const disabled = available.length === 0 ? 'disabled' : '';
      armsHTML += `<div class="q-pair" style="width:100%">
        <button class="q-btn-fog" ${disabled} onclick="openFogQuestion(${ci})">
          <span class="fog-icon">🌫️</span>
          <span>${cat.category}</span>
          <span class="fog-label">${available.length > 0 ? available.length + ' سؤال متبقي' : 'لا يوجد أسئلة'}</span>
        </button>
      </div>`;
    } else if (cat.questions.length > 0 && cat.questions[0].type === 'lineup') {
      // LINEUP MODE: اختيار ماتشين عشوائيين غير مكررين عند أول بناء
      // نخزن الـ indices بدل الـ object references عشان يفضل شغال بعد serialize/deserialize
      if (!cat._lineupIndices) {
        const allQ = cat.questions;
        let i1 = Math.floor(Math.random() * allQ.length);
        let i2 = Math.floor(Math.random() * allQ.length);
        let tries = 0;
        // التأكد إن i1 مش بيساوي i2 عشان نمنع تكرار الـ ID، وتكرار نفس المباراة
        while ((i1 === i2 || (allQ[i1].match_info && allQ[i2].match_info && allQ[i1].match_info.title === allQ[i2].match_info.title)) && allQ.length > 1 && tries < 30) {
          i2 = Math.floor(Math.random() * allQ.length);
          tries++;
        }
        // لو مفيش غير مباراة واحدة متاحة، هنعرض زرار واحد بس
        cat._lineupIndices = (i1 === i2) ? [i1] : [i1, i2];
      }
      cat._lineupIndices.forEach((idx, li) => {
        const lq = cat.questions[idx];
        if (!lq) return;
        if (lq) lq._matchNumber = li; // 0 = first game (team1 starts), 1 = second (team2 starts)
        const doneClass = lq.isDone ? ' done done-nobody' : '';
        armsHTML += `<div class="q-pair" style="width:100%; margin-bottom:6px;">
          <button class="q-btn pts-600${doneClass}" id="qbtn-${ci}-${idx}" onclick="openQuestion(${ci},${idx})" style="height:52px; width:100%; font-size:14px;">
            <span class="q-btn-inner"><span class="q-btn-pts">⚽ مباراة ${li + 1}</span></span>
          </button>
        </div>`;
      });
    } else if (cat.questions.length > 0 && cat.questions[0].type === 'tiki') {
      // TIKI MODE: 3 أزرار — 3 جولات تيكي تاكا تو
      cat.questions.forEach((tikiQ, qi) => {
        const tikiBtnId = `qbtn-${ci}-${qi}`;
        const doneClass = tikiQ && tikiQ.isDone ? ' done' : '';
        armsHTML += `<div class="q-pair" style="width:100%;">
          <button class="q-btn-tiki${doneClass}" id="${tikiBtnId}" onclick="openQuestion(${ci},${qi})">
            ✗ ○ &nbsp; XO-Football ${qi === 0 ? '①' : qi === 1 ? '②' : '③'}
          </button>
        </div>`;
      });
    } else if (cat.questions.length > 0 && cat.questions[0].type === 'diagnosis_clues') {
      const q200 = cat.questions.filter(q=>q.points===200);
      const q400 = cat.questions.filter(q=>q.points===400);
      const q600 = cat.questions.filter(q=>q.points===600);
      const pairs = [[q200[0],q200[1]],[q400[0],q400[1]],[q600[0],q600[1]]];
      pairs.forEach(([qa,qb]) => {
        if(!qa || !qb) return;
        const pts = qa.points;
        const idxA = cat.questions.findIndex(x=>x.index===qa.index);
        const idxB = cat.questions.findIndex(x=>x.index===qb.index);
        const doneClassA = qa.isDone ? ' done done-nobody' : '';
        const doneClassB = qb.isDone ? ' done done-nobody' : '';
        armsHTML += `<div class="q-pair">
          <button class="q-btn pts-${pts}${doneClassA}" id="qbtn-${ci}-${idxA}" onclick="openQuestion(${ci},${idxA})"><span class="q-btn-inner"><span class="q-btn-pts">${pts}</span></span></button>
          <button class="q-btn pts-${pts}${doneClassB}" id="qbtn-${ci}-${idxB}" onclick="openQuestion(${ci},${idxB})"><span class="q-btn-inner"><span class="q-btn-pts">${pts}</span></span></button>
        </div>`;
      });
    } else {
      // NORMAL MODE: 6 buttons
      const q200 = cat.questions.filter(q=>q.points===200);
      const q400 = cat.questions.filter(q=>q.points===400);
      const q600 = cat.questions.filter(q=>q.points===600);
      const pairs = [[q200[0],q200[1]],[q400[0],q400[1]],[q600[0],q600[1]]];
      pairs.forEach(([qa,qb]) => {
        if(!qa || !qb) return;
        const pts = qa.points;
        const idxA = cat.questions.findIndex(x=>x.index===qa.index);
        const idxB = cat.questions.findIndex(x=>x.index===qb.index);
        armsHTML += `<div class="q-pair">
          <button class="q-btn pts-${pts}" id="qbtn-${ci}-${idxA}" onclick="openQuestion(${ci},${idxA})"><span class="q-btn-inner"><span class="q-btn-pts">${pts}</span></span></button>
          <button class="q-btn pts-${pts}" id="qbtn-${ci}-${idxB}" onclick="openQuestion(${ci},${idxB})"><span class="q-btn-inner"><span class="q-btn-pts">${pts}</span></span></button>
        </div>`;
      });
    }

    armsHTML += '</div>';
    node.innerHTML = pill + armsHTML;
    document.getElementById(ci < 3 ? 'game-board-row1' : 'game-board-row2').appendChild(node);
  });
}

function openFogQuestion(catIndex) {
  const cat = state.gameData[catIndex];
  // Shuffle available questions explicitly to ensure true randomness
  const available = cat.questions
    .map((q, qi) => ({ q, qi }))
    .filter(({ q }) => !q.isDone)
    .sort(() => Math.random() - 0.5);  // shuffle
  if (available.length === 0) return;
  // Pick from shuffled list — equally random across 200/400/600
  const { q, qi } = available[Math.floor(Math.random() * available.length)];
  const isDouble = state.doubleInfo && state.doubleInfo.cat_index===catIndex && state.doubleInfo.q_index===qi;

  // Clear dictator if pending
  if (state.dictatorPending) {
    state.dictatorPending = null;
    updatePowerBanners();
  }

  // Use a dummy btn object since fog board has no qbtn elements
  const dummyBtn = { classList: { contains: ()=>false, add: ()=>{}, remove: ()=>{} }, innerHTML: '' };
  state.currentQ = { catIndex, qIndex: qi, q, cat, isDouble, btnEl: dummyBtn, isFog: true };
  state.selectedWinner = null;

  if (q.type === 'globe') {
    const realBtn = { classList: { contains: ()=>false, add: ()=>{}, remove: ()=>{} }, innerHTML: '' };
    if (isDouble) {
      showDoubleDrama(() => openGlobeRound(q, catIndex, qi, realBtn));
    } else {
      SFX.play('open');
      openGlobeRound(q, catIndex, qi, realBtn);
    }
  } else if (q.type === 'diagnosis_clues') {
    if (isDouble) showDoubleDrama(() => openDiagnosisRound(isDouble, q, cat));
    else { SFX.play('open'); openDiagnosisRound(isDouble, q, cat); }
  } else if (isDouble) {
    showDoubleDrama(() => _openQuestionModal(isDouble, q, cat));
  } else {
    SFX.play('open');
    _openQuestionModal(isDouble, q, cat);
  }
}

function updateGameHeader() {
  document.getElementById('header-team1-name').textContent = state.teams[1].name;
  document.getElementById('header-team2-name').textContent = state.teams[2].name;
  document.getElementById('score-team1').textContent = state.scores[1];
  document.getElementById('score-team2').textContent = state.scores[2];
  updateTurnIndicator();
}

function updateTurnIndicator() {
  const t = state.currentTurn;
  const other = t===1?2:1;
  // pill inside center
  const pill = document.getElementById('turn-indicator');
  pill.textContent = `دور ${state.teams[t].name}`;
  pill.className = `gh-turn-pill t${t}`;
  // header border glow
  const header = document.getElementById('game-header-el');
  if (header) { header.className = `game-header turn-t${t}`; }
  // team side highlight
  const gt1 = document.getElementById('gh-t1'), gt2 = document.getElementById('gh-t2');
  if (gt1 && gt2) {
    gt1.classList.toggle('active-turn', t===1);
    gt2.classList.toggle('active-turn', t===2);
  }
  refreshBoardPowers();
}

function adjustScore(team, delta) {
  state.scores[team] += delta;
  document.getElementById(`score-team${team}`).textContent = state.scores[team];
  animateScoreEl(team);
  showToast(`${state.teams[team].name}: ${delta > 0 ? '+' : ''}${delta} نقطة`, team===1?'var(--team1)':'var(--team2)');
  saveGameState();
}

function refreshBoardPowers() {
  const cur = state.currentTurn;
  const other = cur === 1 ? 2 : 1;
  const container = document.getElementById('dynamic-powers-container');
  container.innerHTML = '';

  // Config for all powers
  // teamRole:'current' = usable ONLY in YOUR turn
  // teamRole:'other'   = usable ONLY in OPPONENT's turn
  const POWER_CFG = {
    hole:       { icon:'🕳️', name:'الحفرة',       cls:'hole-p',       teamRole:'current' },
    doubleAns:  { icon:'💬', name:'إجابة ×٢',     cls:'double-ans-p', teamRole:'current' },
    shield:     { icon:'🛡️', name:'الدرع',        cls:'shield-p',     teamRole:'current' },
    bomb:       { icon:'💣', name:'القنبلة',      cls:'bomb-p',       teamRole:'current' },
    extraTurn:  { icon:'⚡', name:'دور إضافي',    cls:'extraTurn-p',  teamRole:'current' },
    finalWager: { icon:'💸', name:'الرهان',       cls:'finalWager-p', teamRole:'current' },
    yellow:     { icon:'🟨', name:'كارت أصفر',   cls:'yellow-p',     teamRole:'other'   },
    red:        { icon:'🟥', name:'كارت أحمر',   cls:'red-p',        teamRole:'other'   },
    mute:       { icon:'🤐', name:'الكاتم',       cls:'mute-p',       teamRole:'other'   },
    dictator:   { icon:'👉', name:'الديكتاتور',  cls:'dictator-p',   teamRole:'other'   },
    deadly:     { icon:'⏳', name:'عد تنازلي',    cls:'deadly-p',     teamRole:'other'   },
    fog:        { icon:'🌫️', name:'ضبابية',       cls:'fog-p',        teamRole:'other'   },
    finalWager: { icon:'💸', name:'الرهان',       cls:'finalWager-p', teamRole:'current' },
    wheel:      { icon:'🎡', name:'عجلة المصير',  cls:'wheel-p',      teamRole:'current' },
  };

  // Build each team's power group
  [1, 2].forEach(teamNum => {
    const pool = state.teamPowerPool[teamNum];
    if (!pool || pool.length === 0) return;

    const wrap = document.createElement('div');
    wrap.className = 'power-group-wrap';
    const isActive = teamNum === cur;
    const label = document.createElement('div');
    label.className = 'power-group-title';
    label.textContent = isActive ? `⚡ خواص ${state.teams[teamNum].name}` : `🎴 ${state.teams[teamNum].name}`;
    const row = document.createElement('div');
    row.className = 'power-cards-row';

    pool.forEach(pType => {
      const cfg = POWER_CFG[pType];
      if (!cfg) return;
      const isUsed = state.powers[teamNum][pType];
      const btn = document.createElement('button');
      btn.className = `power-card ${cfg.cls}`;
      btn.id = `b-${teamNum}-${pType}`;
      btn.innerHTML = `<span class="pc-icon">${cfg.icon}</span><span class="pc-name">${cfg.name}</span>`;

      const isMyTurn = teamNum === cur;
      const hasActivePower = !!state.activePower;
      const hasDictatorPending = !!state.dictatorPending;

      let disabled = isUsed || hasActivePower || hasDictatorPending;

      // 'current' powers (hole, bomb, etc.) → only usable on YOUR turn
      if (cfg.teamRole === 'current' && !isMyTurn) disabled = true;
      // 'other' attack powers → only usable DURING OPPONENT's turn
      if (cfg.teamRole === 'other' && isMyTurn) disabled = true;
      // Shield active on current team → lock ALL attack powers for the other team completely
      if (cfg.teamRole === 'other' && !isMyTurn && state.shieldActive[cur] > 0) disabled = true;
      // Shield is now reactive only — cannot be manually activated
      if (pType === 'shield') disabled = true;
      // Endgame powers shown only — triggered automatically at game end
      if (pType === 'finalWager' || pType === 'wheel') disabled = true;
      // red card → only in modal scoring phase
      if (pType === 'red') disabled = true;

      if (isUsed) btn.classList.add('used');
      btn.disabled = disabled;

      if (state.activePower && state.activePower.type === pType && state.activePower.team === teamNum) {
        btn.classList.add('active-glow');
      }

      btn.onclick = () => useModalPower(cfg.teamRole, pType, teamNum);
      row.appendChild(btn);
    });

    wrap.appendChild(label);
    wrap.appendChild(row);
    container.appendChild(wrap);

    if (teamNum === 1) {
      const divider = document.createElement('div');
      divider.className = 'power-divider';
      container.appendChild(divider);
    }
  });

  // Dictator pending banner
  if (state.dictatorPending) {
    const forcingTeam = state.dictatorPending.forcingTeam;
    const banner = document.getElementById('board-active-banner');
    banner.textContent = `👉 الديكتاتور — ${state.teams[forcingTeam].name} يختار السؤال للخصم!`;
    banner.className = 'active-power-banner shown';
    banner.style.background = 'rgba(249,115,22,.15)';
    banner.style.borderColor = '#f97316';
    banner.style.color = '#f97316';
  }
}

function updatePowerBanners() {
  const boardBanner = document.getElementById('board-active-banner');
  const modalBanner = document.getElementById('active-power-banner');
  
  if (state.dictatorPending) {
    const forcingTeam = state.dictatorPending.forcingTeam;
    const text = `👉 الديكتاتور — ${state.teams[forcingTeam].name} يختار السؤال للخصم!`;
    [boardBanner, modalBanner].forEach(b => {
      if(!b) return;
      b.textContent = text; b.className = 'active-power-banner shown';
      b.style.background = 'rgba(249,115,22,.15)'; b.style.borderColor = '#f97316'; b.style.color = '#f97316';
    });
    return;
  }

  if (state.activePower) {
    const { team, type } = state.activePower;
    const names = {
      hole:'🕳️ الحفرة مفعّلة', yellow:'🟨 الكارت الأصفر مفعّل', red:'🟥 الكارت الأحمر مفعّل',
      doubleAns:'💬 إجابة مرتين مفعّلة', mute:'🤐 الكاتم مفعّل', dictator:'👉 الديكتاتور مفعّل',
      shield:'🛡️ الدرع مفعّل', bomb:'💣 القنبلة مفعّلة', extraTurn:'⚡ الدور الإضافي مفعّل',
      finalWager:'💸 الرهان الأخير مفعّل', deadly:'⏳ العد التنازلي القاتل مفعّل', fog:'🌫️ الضبابية مفعّلة'
    };
    const colorMap = {
      hole:'var(--hole)', yellow:'var(--card-yellow)', red:'var(--card-red)', doubleAns:'var(--accent3)',
      mute:'#a855f7', dictator:'#f97316', shield:'#22d3ee', bomb:'#ef4444',
      extraTurn:'#fbbf24', finalWager:'#ec4899', deadly:'#dc2626', fog:'#64748b', wheel:'#f59e0b'
    };
    const text = `${names[type] || type} — ${state.teams[team].name}`;
    [boardBanner, modalBanner].forEach(b => {
      if(!b) return;
      b.textContent = text; b.className = 'active-power-banner shown';
      b.style.background = `${colorMap[type]}22`; b.style.borderColor = colorMap[type]; b.style.color = colorMap[type];
    });
  } else {
    if(boardBanner) boardBanner.className = 'active-power-banner';
    if(modalBanner) modalBanner.className = 'active-power-banner';
  }

  // Show muted player banner separately
  if (state.mutedPlayer) {
    const mb = boardBanner;
    if (mb) {
      mb.textContent = `🤐 ${state.mutedPlayer.playerName} مكتوم هذا السؤال`;
      mb.className = 'active-power-banner shown';
      mb.style.background = 'rgba(168,85,247,.15)'; mb.style.borderColor = '#a855f7'; mb.style.color = '#a855f7';
    }
  }
}

function useModalPower(teamRole, type, explicitTeam) {
  const cur = state.currentTurn;
  const other = cur === 1 ? 2 : 1;
  // For 'other' attack powers, the activating team is the waiting team (other),
  // but resolvedTeam tracks WHO owns the power (the activator)
  const activatorTeam = explicitTeam !== undefined ? explicitTeam : (teamRole === 'current' ? cur : other);
  const resolvedTeam = activatorTeam;

  if (state.powers[resolvedTeam][type]) { showToast('هذه الخاصية استُخدمت من قبل!','var(--accent2)'); return; }
  if (state.activePower) { showToast('هناك خاصية مفعّلة بالفعل!','var(--card-yellow)'); return; }
  if (state.dictatorPending && type !== 'dictator') { showToast('الديكتاتور مفعّل — اختر السؤال أولاً!','#f97316'); return; }
  // Red card guard — only usable if team actually has it in their pool
  if (type === 'red' && !(state.teamPowerPool[resolvedTeam] && state.teamPowerPool[resolvedTeam].includes('red'))) {
    showToast('الكارت الأحمر غير موجود في خواصك!','var(--accent2)'); return;
  }

  // Shield blocks opponent attacks (attack powers have teamRole 'other')
  // Mute: show player selection modal
  if (type === 'mute') {
    state.pendingModalPower = { resolvedTeam, type };
    const muteTargetTeam = resolvedTeam === 1 ? 2 : 1;
    const list = document.getElementById('mute-players-list');
    list.innerHTML = '';
    state.teams[muteTargetTeam].players.forEach(p => {
      const btn = document.createElement('button');
      btn.className = 'mute-player-btn';
      btn.textContent = p;
      btn.onclick = () => confirmMute(resolvedTeam, p);
      list.appendChild(btn);
    });
    document.getElementById('mute-modal').classList.add('open');
    return;
  }

  state.pendingModalPower = { resolvedTeam, type };
  document.getElementById(`${type}-modal`).classList.add('open');
}

function confirmModalPower(type, bypassShield = false) {
  document.getElementById(`${type}-modal`).classList.remove('open');
  const { resolvedTeam } = state.pendingModalPower;

  // REACTIVE SHIELD: check if target team has unused shield
  const ATTACK_POWERS = ['yellow', 'red', 'dictator', 'deadly', 'fog', 'mute'];
  const targetTeam = resolvedTeam === 1 ? 2 : 1;
  const hasShield = state.teamPowerPool[targetTeam]?.includes('shield') && !state.powers[targetTeam].shield;

  if (!bypassShield && ATTACK_POWERS.includes(type) && hasShield) {
    triggerShieldPrompt(targetTeam, resolvedTeam, type);
    return;
  }
  state.powers[resolvedTeam][type] = true;
  state.pendingModalPower = null;

  const colorMap = {
    hole:'var(--hole)', yellow:'var(--card-yellow)', red:'var(--card-red)', doubleAns:'var(--accent3)',
    mute:'#a855f7', dictator:'#f97316', shield:'#22d3ee', bomb:'#ef4444', extraTurn:'#fbbf24', finalWager:'#ec4899',
    deadly:'#dc2626', fog:'#64748b', wheel:'#f59e0b'
  };
  const names = {
    hole:'🕳️ الحفرة مفعّلة', yellow:'🟨 الكارت الأصفر مفعّل', red:'🟥 الكارت الأحمر مفعّل', doubleAns:'💬 إجابة مرتين مفعّلة',
    mute:'🤐 الكاتم مفعّل', dictator:'👉 الديكتاتور مفعّل', shield:'🛡️ الدرع مفعّل', bomb:'💣 القنبلة مفعّلة', extraTurn:'⚡ الدور الإضافي مفعّل', finalWager:'💸 الرهان الأخير مفعّل',
    deadly:'⏳ العد التنازلي القاتل مفعّل', fog:'🌫️ الضبابية مفعّلة', wheel:'🎡 عجلة المصير مفعّلة'
  };

  // Dictator: sets pending state instead of activePower
  if (type === 'dictator') {
    state.dictatorPending = { forcingTeam: resolvedTeam };
    SFX.play('yellow');
    flashScreen(colorMap[type]);
    spawnParticles(window.innerWidth/2, window.innerHeight/2, colorMap[type], 25);
    showToast(`${names[type]} — ${state.teams[resolvedTeam].name}`, colorMap[type]);
    refreshBoardPowers();
    updatePowerBanners();
    return;
  }

  if (type === 'fog') {
    state.fogActive = resolvedTeam === 1 ? 2 : 1; // the team whose board is fogged
    applyFogToBoard();
    SFX.play('yellow');
    flashScreen('#64748b');
    spawnParticles(window.innerWidth/2, window.innerHeight/2, '#94a3b8', 20);
    showToast(`🌫️ الضبابية — البورد ضبابي للخصم!`, '#94a3b8');
    refreshBoardPowers();
    updatePowerBanners();
    return;
  }

  // DEADLY: mark active — timer will use it
  if (type === 'deadly') {
    state.activePower = { team: resolvedTeam, type };
    state.deadlyCountdownActive = true;
    state.deadlyTimeLeft = 60;
    updatePowerBanners();
    refreshBoardPowers();
    SFX.play('red');
    flashScreen('#dc2626');
    spawnParticles(window.innerWidth/2, window.innerHeight/2, '#dc2626', 25);
    showToast(`${names[type]} — ${state.teams[resolvedTeam].name}`, '#dc2626');
    return;
  }

  state.activePower = { team: resolvedTeam, type };
  updatePowerBanners();
  refreshBoardPowers();
  if (type === 'red') { refreshModalPowers(); }

  SFX.play(type === 'bomb' || type === 'extraTurn' ? 'double' : type === 'mute' ? 'hole' : type);
  flashScreen(colorMap[type]);
  setTimeout(() => spawnParticles(window.innerWidth/2, window.innerHeight/2, colorMap[type], 30), 80);
  showToast(`${names[type]} — ${state.teams[resolvedTeam].name}`, colorMap[type]);
}

function confirmMute(resolvedTeam, playerName, bypassShield = false) {
  document.getElementById('mute-modal').classList.remove('open');

  // REACTIVE SHIELD check
  const targetTeam = resolvedTeam === 1 ? 2 : 1;
  const hasShield = state.teamPowerPool[targetTeam]?.includes('shield') && !state.powers[targetTeam].shield;

  if (!bypassShield && hasShield) {
    triggerShieldPrompt(targetTeam, resolvedTeam, 'mute', playerName);
    return;
  }

  state.pendingModalPower = null;
  state.powers[resolvedTeam].mute = true;
  state.mutedPlayer = { team: resolvedTeam === 1 ? 2 : 1, playerName };
  SFX.play('hole');
  flashScreen('#a855f7');
  spawnParticles(window.innerWidth/2, window.innerHeight/2, '#a855f7', 25);
  showToast(`🤐 تم كتم ${playerName}!`, '#a855f7');
  refreshBoardPowers();
  updatePowerBanners();
}

function cancelModalPower() {
  ['hole-modal','yellow-modal','red-modal','doubleAns-modal','mute-modal','dictator-modal','shield-modal','bomb-modal','extraTurn-modal','finalWager-modal','deadly-modal','fog-modal','wheel-modal'].forEach(id=>document.getElementById(id)?.classList.remove('open'));
  state.pendingModalPower = null;
}


// ============================================================
// DOUBLE DRAMA
// ============================================================
function spawnDramaParticles() {
  const colors = ['#ffd700','#ffaa00','#fff4a0','#ff9500','#fffbe0'];
  const overlay = document.getElementById('double-drama-overlay');
  for (let i = 0; i < 40; i++) {
    const p = document.createElement('div');
    p.className = 'drama-spark';
    const size = 3 + Math.random() * 7;
    const startX = Math.random() * window.innerWidth;
    const startY = Math.random() * window.innerHeight;
    p.style.cssText = `
      left:${startX}px; top:${startY}px;
      width:${size}px; height:${size}px;
      background:${colors[Math.floor(Math.random()*colors.length)]};
      box-shadow:0 0 ${size+4}px ${colors[0]};
    `;
    overlay.appendChild(p);
    const tx = (Math.random()-0.5)*300;
    const ty = (Math.random()-0.5)*300;
    const anim = p.animate([
      { transform:'translate(0,0) scale(1)', opacity:1 },
      { transform:`translate(${tx}px,${ty}px) scale(0)`, opacity:0 }
    ], { duration: 900+Math.random()*600, delay: Math.random()*400, easing:'ease-out', fill:'forwards' });
    anim.onfinish = () => p.remove();
  }
}

function showDoubleDrama(callback) {
  const overlay = document.getElementById('double-drama-overlay');
  overlay.classList.add('active');
  SFX.play('doubledrama');

  // spark bursts at 0, 300, 700ms
  spawnDramaParticles();
  setTimeout(spawnDramaParticles, 350);
  setTimeout(spawnDramaParticles, 750);

  // Screen flashes gold
  const flashes = [80,220,420];
  flashes.forEach(delay => {
    setTimeout(() => flashScreen('rgba(255,215,0,1)'), delay);
  });

  // Hide after 1.9s then fire callback
  setTimeout(() => {
    overlay.classList.remove('active');
    setTimeout(callback, 60);
  }, 1900);
}

// ============================================================
// MINI SCOREBOARD SYNC
// ============================================================
function updateMiniScore(bumpTeam) {
  document.getElementById('mms-t1-name').textContent = state.teams[1].name;
  document.getElementById('mms-t2-name').textContent = state.teams[2].name;

  const s1 = document.getElementById('mms-t1-score');
  const s2 = document.getElementById('mms-t2-score');
  s1.textContent = state.scores[1];
  s2.textContent = state.scores[2];

  if (bumpTeam === 1) { s1.classList.remove('mms-score-bump'); void s1.offsetWidth; s1.classList.add('mms-score-bump'); }
  if (bumpTeam === 2) { s2.classList.remove('mms-score-bump'); void s2.offsetWidth; s2.classList.add('mms-score-bump'); }
}

// ============================================================
// QUESTION MODAL
// ============================================================
function restoreDefaultQuestionModalUI() {
  const timerRow = document.getElementById('timer-row');
  if (timerRow) timerRow.style.display = '';

  const modalTop = document.querySelector('#q-modal .modal-top');
  if (modalTop) modalTop.style.display = '';

  const miniScore = document.querySelector('#q-modal .modal-mini-score');
  if (miniScore) miniScore.style.display = '';

  const passBtn = document.getElementById('btn-pass');
  if (passBtn) passBtn.style.display = '';

  const ansEl = document.getElementById('answer-section');
  if (ansEl) { ansEl.classList.remove('visible'); ansEl.style.display = ''; }
  const scEl = document.getElementById('scoring-section');
  if (scEl) { scEl.classList.remove('visible'); scEl.style.display = ''; }

  ['phase-pre','phase-main','phase-pass'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.style.display = 'none';
  });
}

function _openQuestionModal(isDouble, q, cat) {
  restoreDefaultQuestionModalUI();
  // سطر التنظيف الشامل: يخفي كل الواجهات المخصصة قبل عرض السؤال الجديد
  ['goal-map-ui','modal-q-image','interactive-board','fpl-card-container','fut-card-container','goal-sort-ui','jersey-number-ui','diagnosis-ui'].forEach(id => { const el = document.getElementById(id); if (el) el.style.display = 'none'; });
  // ── GOAL SORT ──────────────────────────────────────────────────────
  if (q.type === 'goal_sort') {
    if (state.activePower && state.activePower.type === 'bomb') {
      showToast('💣 القنبلة لا تعمل مع رتب الأحداث! هترجع للفريق', '#f59e0b');
      state.powers[state.activePower.team].bomb = false;
      state.activePower = null;
      updatePowerBanners();
      refreshBoardPowers();
    }
    if (state.activePower && state.activePower.type === 'extraTurn') {
      showToast('⚡ الدور الإضافي لا يعمل مع رتب الأحداث! هيرجع للفريق', '#fbbf24');
      state.powers[state.activePower.team].extraTurn = false;
      state.activePower = null;
      updatePowerBanners();
      refreshBoardPowers();
    }
    ['goal-map-ui','modal-q-image','interactive-board','fpl-card-container','fut-card-container','jersey-number-ui','diagnosis-ui']
      .forEach(id => { const el = document.getElementById(id); if (el) el.style.display = 'none'; });
    const gsUi = document.getElementById('goal-sort-ui');
    if (gsUi) gsUi.style.display = 'flex';

    document.getElementById('modal-cat-label').textContent = cat.category;
    document.getElementById('modal-q-text').textContent    = q.q;

    setupGoalSort(q);

    const pts   = isDouble ? q.points * 2 : q.points;
    const badge = document.getElementById('modal-pts-badge');
    badge.textContent      = `${pts} نقطة${isDouble ? ' ⚡' : ''}`;
    badge.style.background = q.points===200?'rgba(79,142,247,.2)':q.points===400?'rgba(0,212,170,.2)':'rgba(255,215,0,.2)';
    badge.style.color      = q.points===200?'#4f8ef7':q.points===400?'#00d4aa':'#ffd700';

    const doubleBadge = document.getElementById('double-badge');
    const modalBox    = document.querySelector('#q-modal .modal-box');
    if (isDouble) { doubleBadge.classList.add('shown'); modalBox.classList.add('is-double'); }
    else          { doubleBadge.classList.remove('shown'); modalBox.classList.remove('is-double'); }

    document.getElementById('answer-section').classList.remove('visible');
    document.getElementById('scoring-section').classList.remove('visible');
    document.getElementById('answer-text').textContent = q.answer || q.a || '';
    document.getElementById('btn-confirm').disabled = true;

    updatePowerBanners(); updateMiniScore();
    document.getElementById('phase-pre').style.display  = 'block';
    document.getElementById('phase-main').style.display = 'none';
    document.getElementById('phase-pass').style.display = 'none';
    document.getElementById('timer-row').style.display = '';
    document.getElementById('btn-pass').style.display = 'none';
    document.getElementById('timer-num').textContent    = '-';
    document.getElementById('timer-num').style.color   = '';
    document.getElementById('timer-label').textContent  = `سؤال ${state.teams[state.currentTurn].name}`;
    document.getElementById('timer-team-indicator').textContent = '';
    setTimerRing(60, 60, 'main');
    refreshModalPowers(); buildScoringPlayers();
    document.getElementById('q-modal').classList.add('open');
    return;
  }

  // تحويل المسار للعبة التشكيلات
  if (q.type === 'lineup') {
    setupLineupGame(q);
    document.getElementById('q-modal').classList.add('open');
    return;
  }

  // ── JERSEY NUMBER ──────────────────────────────────────────────────
  if (q.type === 'jersey_number') {
    ['goal-map-ui','modal-q-image','interactive-board','fpl-card-container','fut-card-container','goal-sort-ui','diagnosis-ui']
      .forEach(id => { const el = document.getElementById(id); if (el) el.style.display = 'none'; });
    // القنبلة والدور الإضافي يعملان مع jersey_number عادي
    const jnUi = document.getElementById('jersey-number-ui');
    if (jnUi) jnUi.style.display = 'flex';

    document.getElementById('modal-cat-label').textContent = cat.category;
    document.getElementById('modal-q-text').textContent    = q.q || 'ما هو رقم قميص هذا اللاعب؟ 👕';

    setupJerseyNumber(q);

    const pts   = isDouble ? q.points * 2 : q.points;
    const badge = document.getElementById('modal-pts-badge');
    badge.textContent      = `${pts} نقطة${isDouble ? ' ⚡' : ''}`;
    badge.style.background = q.points===200?'rgba(79,142,247,.2)':q.points===400?'rgba(0,212,170,.2)':'rgba(255,215,0,.2)';
    badge.style.color      = q.points===200?'#4f8ef7':q.points===400?'#00d4aa':'#ffd700';

    const doubleBadge = document.getElementById('double-badge');
    const modalBox    = document.querySelector('#q-modal .modal-box');
    if (isDouble) { doubleBadge.classList.add('shown'); modalBox.classList.add('is-double'); }
    else          { doubleBadge.classList.remove('shown'); modalBox.classList.remove('is-double'); }

    document.getElementById('answer-section').classList.remove('visible');
    document.getElementById('scoring-section').classList.remove('visible');
    document.getElementById('answer-text').textContent = q.answer || q.a || '';
    document.getElementById('btn-confirm').disabled = true;

    updatePowerBanners(); updateMiniScore();
    document.getElementById('phase-pre').style.display  = 'block';
    document.getElementById('phase-main').style.display = 'none';
    document.getElementById('phase-pass').style.display = 'none';
    document.getElementById('timer-num').textContent    = '-';
    document.getElementById('timer-label').textContent  = `سؤال ${state.teams[state.currentTurn].name}`;
    document.getElementById('timer-team-indicator').textContent = '';
    setTimerRing(60, 60, 'main');
    refreshModalPowers(); buildScoringPlayers();
    document.getElementById('q-modal').classList.add('open');
    return;
  }

  // إخفاء ملعب الأهداف افتراضياً
  const goalMapUi = document.getElementById('goal-map-ui');
  if (goalMapUi) goalMapUi.style.display = 'none';

  // معالجة نوع خريطة الأهداف
  if (q.type === 'goal_map') {
    document.getElementById('modal-cat-label').textContent = cat.category;

    let headerHtml = `
      <div style="background:var(--surface2);padding:10px 16px;border-radius:8px;border-top:3px solid var(--accent);margin-bottom:10px;text-align:center;">
        <div style="font-size:16px;font-weight:700;color:white;margin-bottom:4px;">${q.match_info.title}</div>
        <div style="display:flex;align-items:center;justify-content:center;gap:10px;flex-wrap:wrap;">
          <span style="font-size:12px;color:#aaa;">${q.match_info.competition}</span>
          <span style="color:#00d4aa;font-weight:700;font-size:13px;">النتيجة: ${q.match_info.score}</span>
          ${q.match_info.minute ? `<span style="background:rgba(240,180,41,.12);border:1px solid rgba(240,180,41,.3);color:#f0b429;border-radius:10px;padding:1px 9px;font-size:12px;font-weight:700;">الدقيقة ${q.match_info.minute}'</span>` : ''}
        </div>
      </div>
      <div style="font-size:18px;color:#ffd700;text-align:center;font-weight:700;">${q.q}</div>
    `;
    document.getElementById('modal-q-text').innerHTML = headerHtml;

    const imgEl2 = document.getElementById('modal-q-image');
    if (imgEl2) { imgEl2.style.display = 'none'; imgEl2.src = ''; }
    const boardEl2 = document.getElementById('interactive-board');
    if (boardEl2) boardEl2.style.display = 'none';
    const fplEl2 = document.getElementById('fpl-card-container');
    if (fplEl2) fplEl2.style.display = 'none';
    const futEl2 = document.getElementById('fut-card-container');
    if (futEl2) futEl2.style.display = 'none';

    // إظهار ملعب الأهداف وتصفيره
    if (goalMapUi) { goalMapUi.style.display = 'flex'; setupGoalMapVisuals(); }

    // تجهيز نص الإجابة
    document.getElementById('answer-section').classList.remove('visible');
    document.getElementById('answer-text').textContent = q.answer || q.a || '';
    document.getElementById('scoring-section').classList.remove('visible');

    const doubleBadge = document.getElementById('double-badge');
    const modalBox = document.querySelector('#q-modal .modal-box');
    if (isDouble) { doubleBadge.classList.add('shown'); modalBox.classList.add('is-double'); }
    else { doubleBadge.classList.remove('shown'); modalBox.classList.remove('is-double'); }

    const pts = isDouble ? q.points*2 : q.points;
    const badge = document.getElementById('modal-pts-badge');
    badge.textContent = `${pts} نقطة${isDouble?' ⚡':''}`;
    badge.style.background = q.points===200?'rgba(79,142,247,.2)':q.points===400?'rgba(0,212,170,.2)':'rgba(255,215,0,.2)';
    badge.style.color = q.points===200?'#4f8ef7':q.points===400?'#00d4aa':'#ffd700';

    updatePowerBanners();
    updateMiniScore();
    document.getElementById('phase-pre').style.display = 'block';
    document.getElementById('phase-main').style.display = 'none';
    document.getElementById('phase-pass').style.display = 'none';
    document.getElementById('timer-num').textContent = '-';
    document.getElementById('timer-num').style.color = '';
    document.getElementById('timer-label').textContent = `سؤال ${state.teams[state.currentTurn].name}`;
    document.getElementById('timer-team-indicator').textContent = '';
    setTimerRing(60,60,'main');
    document.getElementById('btn-confirm').disabled = true;
    refreshModalPowers();
    buildScoringPlayers();
    document.getElementById('q-modal').classList.add('open');
    return;
  }

  document.getElementById('modal-q-text').textContent = q.q;
  document.getElementById('modal-cat-label').textContent = cat.category;
  
  const imgEl = document.getElementById('modal-q-image');
  const boardEl = document.getElementById('interactive-board');

  // --- تأمين وبناء حاوية كارت الفانتازي إن لم تكن موجودة ---
  let fplEl = document.getElementById('fpl-card-container');
  if (!fplEl) {
    fplEl = document.createElement('div');
    fplEl.id = 'fpl-card-container';
    // إضافتها بعد نص السؤال مباشرة ليكون ترتيبها سليماً
    document.getElementById('modal-q-text').after(fplEl);
  }
  
  let futEl = document.getElementById('fut-card-container');
  if (!futEl) {
    futEl = document.createElement('div');
    futEl.id = 'fut-card-container';
    document.getElementById('modal-q-text').after(futEl);
  }

  // إخفائها افتراضياً حتى لا تظهر في الأسئلة العادية
  fplEl.style.display = 'none';
  futEl.style.display = 'none';
  
  
  if (cat.category === "ألغاز شطرنج" && q.image && q.image.includes('fen=')) {
    const urlParams = new URLSearchParams(q.image.split('?')[1]);
    const fen = urlParams.get('fen');
    const color = urlParams.get('color') === 'black' ? 'b' : 'w';
    
    renderInteractiveChess(fen, q.a, color);
  } else if (q.fut_stats) {
    // ==========================================
    // كارت الألتيميت تيم (FIFA) - التصميم النظيف والمضبوط
    // ==========================================
    if (boardEl) boardEl.style.display = 'none';
    if (imgEl) { imgEl.style.display = 'none'; imgEl.src = ''; }

    const fs = q.fut_stats;

    // 🌟 تصميم النادي أو التاج للأيقونات
    let clubDisplay = "";
    if (fs.IsIcon || fs.Logo === "ICON") {
      clubDisplay = `
        <div style="font-size: 32px; filter: drop-shadow(0 2px 4px rgba(0,0,0,0.4)); margin-bottom: 4px;">👑</div>
        <div style="font-size: 10px; font-weight: 900; letter-spacing: 2px; color: #fff; background: #222; padding: 2px 5px; border-radius: 4px; box-shadow: 0 2px 5px rgba(0,0,0,0.5);">ICON</div>
      `;
    } else if (fs.Logo && fs.Logo.trim() !== "") {
      clubDisplay = `<img src="${fs.Logo}" alt="${fs.Club}" style="width: 40px; height: 40px; object-fit: contain; filter: drop-shadow(0 2px 3px rgba(0,0,0,0.3));">`;
    } else {
      clubDisplay = `<div style="font-size:11px; font-weight:900; text-align:center; word-wrap:break-word; max-width:60px;">${fs.Club}</div>`;
    }

    // 🌟 الكارت بالكامل (بعد التعديل: إضافة علامة الاستفهام وحذف النجوم)
    futEl.innerHTML = `
      <div class="fut-card" style="width: 260px; height: auto; background: linear-gradient(135deg, #f9d976 0%, #e9b646 30%, #fff2a8 50%, #e9b646 70%, #f9d976 100%); border: 2px solid #fff; border-radius: 12px; padding: 15px 20px; margin: 20px auto 0; color: #3e2804; box-shadow: 0 15px 35px rgba(0,0,0,0.4), inset 0 0 15px rgba(255,255,255,0.6); font-family: Arial, sans-serif; text-transform: uppercase; direction: ltr; display: flex; flex-direction: column;">
        
        <div style="text-align: center; font-size: 18px; font-weight: 900; letter-spacing: 2px; border-bottom: 2px solid rgba(62, 40, 4, 0.2); padding-bottom: 8px; margin-bottom: 15px;">
          ${fs.Version}
        </div>
        
        <div style="display: flex; flex: 1; margin-bottom: 15px; align-items: center;">
          <div style="display: flex; flex-direction: column; align-items: center; width: 60px;">
            <div style="font-size: 44px; font-weight: 900; line-height: 0.9;">${fs.OVR}</div>
            <div style="font-size: 16px; font-weight: 700; margin-top: 4px; margin-bottom: 8px;">${fs.Position}</div>
            ${clubDisplay}
            <div style="margin-top: 8px; font-size: 13px; font-weight: 900; text-align: center; line-height: 1.3;">
              <div title="Skill Moves">${fs.SM || '?'}★ SM</div>
              <div title="Weak Foot">${fs.WF || '?'}★ WF</div>
            </div>
          </div>
          
          <div style="flex: 1; display: flex; justify-content: center; align-items: center; position: relative; height: 120px;">
            <div id="fut-question-mark" style="font-size: 80px; font-weight: 900; opacity: 0.4; color: #3e2804; position: absolute;">?</div>
            <img id="fut-player-face" src="${fs.PlayerFace || ''}" referrerpolicy="no-referrer" style="display: none; max-width: 100%; max-height: 120px; object-fit: contain; filter: drop-shadow(0 4px 6px rgba(0,0,0,0.4)); position: absolute; z-index: 2;">
          </div>
        </div>
        
        <div style="border-top: 2px solid rgba(62, 40, 4, 0.2); padding-top: 12px;">
          <div style="display: flex; justify-content: space-between; padding: 0 10px;">
            <div style="display: flex; flex-direction: column; gap: 5px;">
              ${fs.Position === 'GK' ? `
              <div style="display: flex; gap: 8px; font-size: 18px; font-weight: 800;"><span style="width: 25px; text-align: right;">${fs.DIV??'—'}</span><span style="font-weight: 400; font-size: 15px;">DIV</span></div>
              <div style="display: flex; gap: 8px; font-size: 18px; font-weight: 800;"><span style="width: 25px; text-align: right;">${fs.HAN??'—'}</span><span style="font-weight: 400; font-size: 15px;">HAN</span></div>
              <div style="display: flex; gap: 8px; font-size: 18px; font-weight: 800;"><span style="width: 25px; text-align: right;">${fs.KIC??'—'}</span><span style="font-weight: 400; font-size: 15px;">KIC</span></div>
              ` : `
              <div style="display: flex; gap: 8px; font-size: 18px; font-weight: 800;"><span style="width: 25px; text-align: right;">${fs.PAC}</span><span style="font-weight: 400; font-size: 15px;">PAC</span></div>
              <div style="display: flex; gap: 8px; font-size: 18px; font-weight: 800;"><span style="width: 25px; text-align: right;">${fs.SHO}</span><span style="font-weight: 400; font-size: 15px;">SHO</span></div>
              <div style="display: flex; gap: 8px; font-size: 18px; font-weight: 800;"><span style="width: 25px; text-align: right;">${fs.PAS}</span><span style="font-weight: 400; font-size: 15px;">PAS</span></div>
              `}
            </div>
            <div style="display: flex; flex-direction: column; gap: 5px;">
              ${fs.Position === 'GK' ? `
              <div style="display: flex; gap: 8px; font-size: 18px; font-weight: 800;"><span style="width: 25px; text-align: right;">${fs.REF??'—'}</span><span style="font-weight: 400; font-size: 15px;">REF</span></div>
              <div style="display: flex; gap: 8px; font-size: 18px; font-weight: 800;"><span style="width: 25px; text-align: right;">${fs.SPD??'—'}</span><span style="font-weight: 400; font-size: 15px;">SPD</span></div>
              <div style="display: flex; gap: 8px; font-size: 18px; font-weight: 800;"><span style="width: 25px; text-align: right;">${fs.POS??'—'}</span><span style="font-weight: 400; font-size: 15px;">POS</span></div>
              ` : `
              <div style="display: flex; gap: 8px; font-size: 18px; font-weight: 800;"><span style="width: 25px; text-align: right;">${fs.DRI}</span><span style="font-weight: 400; font-size: 15px;">DRI</span></div>
              <div style="display: flex; gap: 8px; font-size: 18px; font-weight: 800;"><span style="width: 25px; text-align: right;">${fs.DEF}</span><span style="font-weight: 400; font-size: 15px;">DEF</span></div>
              <div style="display: flex; gap: 8px; font-size: 18px; font-weight: 800;"><span style="width: 25px; text-align: right;">${fs.PHY}</span><span style="font-weight: 400; font-size: 15px;">PHY</span></div>
              `}
          </div>
        </div>
      </div>
    `;
    futEl.style.display = 'block';

  } else if (q.stats) {
    // ==========================================
    // كارت الفانتازي
    // ==========================================
    if (boardEl) boardEl.style.display = 'none';
    if (imgEl) { imgEl.style.display = 'none'; imgEl.src = ''; }
    
    let statsHtml = `
      <div class="fpl-card">
        <div class="fpl-header">
          <span class="fpl-season">${q.stats['Season'] || q.stats['الموسم'] || 'Unknown'}</span>
          <span class="fpl-pos">${q.stats['Position'] || q.stats['المركز'] || 'PLY'}</span>
        </div>
        <div class="fpl-total-pts">
          <div class="fpl-pts-val">${q.stats['Total Points'] || q.stats['إجمالي النقاط'] || 0}</div>
          <div class="fpl-pts-lbl">Total Points</div>
        </div>
        <div class="fpl-stats-grid">
    `;

    const excludedKeys = ['Season', 'الموسم', 'Position', 'المركز', 'Total Points', 'إجمالي النقاط', 'Logo'];
    
    for (const [key, value] of Object.entries(q.stats)) {
      if (!excludedKeys.includes(key)) {
        if (value !== "N/A" && value !== "") {
          statsHtml += `
            <div class="fpl-stat-box">
              <div class="fpl-stat-val">${value}</div>
              <div class="fpl-stat-lbl">${key}</div>
            </div>
          `;
        }
      }
    }

    statsHtml += `</div></div>`;
    fplEl.innerHTML = statsHtml;
    fplEl.style.display = 'block';

  } else {
    if(boardEl) boardEl.style.display = 'none';
    
    // --- 1. عرض صورة السؤال (يا إما الزووم لو موجودة، أو العادية) ---
    const questionImgUrl = q.zoomed_image_path || q.image;
    if (questionImgUrl) {
      imgEl.src = questionImgUrl.startsWith('http') ? questionImgUrl : '/' + questionImgUrl;
      imgEl.style.display = 'block';
    } else {
      imgEl.style.display = 'none';
      imgEl.src = '';
    }
  }

  // --- 2. تجهيز صورة الإجابة (الصورة الأصلية اللي مش زوومد) ---
  const ansImgEl = document.getElementById('answer-original-image');
  const originalImgUrl = q.original_image_path || q.original_image;
  
  if (originalImgUrl) {
    ansImgEl.src = originalImgUrl.startsWith('http') ? originalImgUrl : '/' + originalImgUrl;
    // هتفضل مخفية لحد ما تضغط "إظهار الإجابة"
    ansImgEl.style.display = 'block'; 
  } else {
    ansImgEl.style.display = 'none';
    ansImgEl.src = '';
  }

  const doubleBadge = document.getElementById('double-badge');
  const modalBox = document.querySelector('#q-modal .modal-box');

  if (isDouble) {
    doubleBadge.classList.add('shown');
    modalBox.classList.add('is-double');
  } else {
    doubleBadge.classList.remove('shown');
    modalBox.classList.remove('is-double');
  }

  const pts = isDouble ? q.points*2 : q.points;
  const badge = document.getElementById('modal-pts-badge');
  badge.textContent = `${pts} نقطة${isDouble?' ⚡':''}`;
  badge.style.background = q.points===200?'rgba(79,142,247,.2)':q.points===400?'rgba(0,212,170,.2)':'rgba(255,215,0,.2)';
  badge.style.color = q.points===200?'#4f8ef7':q.points===400?'#00d4aa':'#ffd700';

  document.getElementById('answer-section').classList.remove('visible');
  document.getElementById('answer-text').textContent = q.a;
  document.getElementById('scoring-section').classList.remove('visible');

  updatePowerBanners();
  updateMiniScore();

  document.getElementById('phase-pre').style.display = 'block';
  document.getElementById('phase-main').style.display = 'none';
  document.getElementById('phase-pass').style.display = 'none';

  document.getElementById('timer-num').textContent = '-';
  document.getElementById('timer-num').style.color = '';
  document.getElementById('timer-label').textContent = `سؤال ${state.teams[state.currentTurn].name}`;
  document.getElementById('timer-team-indicator').textContent = '';
  setTimerRing(60,60,'main');

  document.getElementById('btn-confirm').disabled = true;

  refreshModalPowers();
  buildScoringPlayers();

  document.getElementById('q-modal').classList.add('open');
}

function refreshModalPowers() {
  const cur = state.currentTurn;
  const other = cur === 1 ? 2 : 1;

  const redSection = document.getElementById('powers-red');
  const redBtn = document.getElementById('mred-other');

  // Red card: only show if the OTHER team has it in their pool
  const otherHasRed = state.teamPowerPool[other] && state.teamPowerPool[other].includes('red');

  if (!otherHasRed) {
    if (redSection) redSection.style.display = 'none';
    return;
  }

  // Show the section
  if (redSection) redSection.style.display = '';
  document.getElementById('red-powers-label').textContent = `🟥 كارت أحمر (${state.teams[other].name}):`;

  const alreadyUsed = state.powers[other].red;
  const otherPowerActive = !!(state.activePower && state.activePower.type !== 'red');

  redBtn.disabled = alreadyUsed || otherPowerActive;
  redBtn.classList.toggle('used', alreadyUsed);
}

// ============================================================
// TIMER
// ============================================================
function setTimerRing(timeLeft, total, phase) {
  const ring = document.getElementById('timer-ring');
  const circumference = 188;
  ring.style.strokeDashoffset = circumference - (timeLeft/total)*circumference;
  ring.style.stroke = phase==='pass'?'#f59e0b':timeLeft<=10?'#ef4444':timeLeft<=20?'#f59e0b':'#6c63ff';
}

function startMainTimer() {
  clearInterval(state.timerInterval);
  state.timerPhase = 'main';
  let timeLeft = 60;
  const teamName = state.teams[state.currentTurn].name;
  const teamColor = state.currentTurn===1?'var(--team1)':'var(--team2)';
  const isDeadly = state.deadlyCountdownActive;

  document.getElementById('timer-label').textContent = isDeadly ? `⏳ العد القاتل — ${teamName}` : `دور ${teamName}`;
  document.getElementById('timer-team-indicator').textContent = teamName;
  document.getElementById('timer-team-indicator').style.color = teamColor;
  document.getElementById('timer-num').textContent = timeLeft;
  document.getElementById('timer-num').style.color = isDeadly ? '#dc2626' : '';
  setTimerRing(timeLeft,60,'main');

  if (isDeadly) {
    const badge = document.getElementById('modal-pts-badge');
    badge.classList.add('deadly-ticking');
  }

  document.getElementById('phase-pre').style.display = 'none';
  document.getElementById('phase-main').style.display = 'block';

  SFX.play('start');

  state.timerInterval = setInterval(() => {
    timeLeft--;
    document.getElementById('timer-num').textContent = timeLeft;
    setTimerRing(timeLeft,60,'main');

    // Deadly: update pts badge live
    if (isDeadly) {
      state.deadlyTimeLeft = timeLeft;
      const origPts = state.currentQ ? (state.currentQ.isDouble ? state.currentQ.q.points*2 : state.currentQ.q.points) : 0;
      const remaining = Math.max(0, Math.round(origPts * (timeLeft / 60)));
      const badge = document.getElementById('modal-pts-badge');
      if (badge) badge.textContent = `${remaining} نقطة ⏳`;
    }

    if (timeLeft <= 10 && timeLeft > 0) {
      SFX.play('tick');
      document.getElementById('timer-num').style.color = '#ef4444';
      const timerRow = document.getElementById('timer-row');
      timerRow.classList.remove('timer-warning-anim');
      void timerRow.offsetWidth;
      timerRow.classList.add('timer-warning-anim');
    }

    if (timeLeft <= 0) {
      clearInterval(state.timerInterval);
      document.getElementById('timer-label').textContent='انتهى الوقت!';
      SFX.play('timeout');
      const badge = document.getElementById('modal-pts-badge');
      if (isDeadly && badge) {
        badge.textContent = '0 نقطة 💀';
        badge.classList.remove('deadly-ticking');
      }
    }
  }, 1000);
}


function bombCanAffectCurrentQuestion() {
  return !!(
    state.activePower &&
    state.activePower.type === 'bomb' &&
    state.currentQ && state.currentQ.q &&
    state.currentQ.q.type !== 'globe' &&
    state.currentQ.q.type !== 'diagnosis_clues'
  );
}

function applyBombPenaltyIfNeeded() {
  if (!bombCanAffectCurrentQuestion()) return false;
  const cq = state.currentQ;
  if (!cq || cq.bombPenaltyApplied) return false;
  const ap = state.activePower;
  if (!ap) return false;

  const originalPts = cq.isDouble ? cq.q.points * 2 : cq.q.points;
  const deduct = originalPts * 2;
  state.scores[ap.team] = (state.scores[ap.team] || 0) - deduct;
  document.getElementById('score-team1').textContent = state.scores[1];
  document.getElementById('score-team2').textContent = state.scores[2];
  animateScoreEl(ap.team);
  SFX.play('red');
  flashScreen('#ef4444');
  spawnParticles(window.innerWidth/2, window.innerHeight/2, '#ef4444', 35);
  showToast(`💣 القنبلة انفجرت! −${deduct} من ${state.teams[ap.team].name}`, '#ef4444');
  updateMiniScore(ap.team);
  cq.bombPenaltyApplied = true;
  return true;
}

function passToTeam2() {
  if (state.currentQ && state.currentQ.q && state.currentQ.q.type === 'goal_sort') {
    clearInterval(state.timerInterval);
    skipToReveal();
    return;
  }
  clearInterval(state.timerInterval);
  state.timerPhase = 'pass';
  let timeLeft = 10;
  const otherTeam = state.currentTurn===1?2:1;
  const teamName = state.teams[otherTeam].name;

  document.getElementById('timer-label').textContent = `فرصة ${teamName}`;
  document.getElementById('timer-team-indicator').textContent = teamName;
  document.getElementById('timer-team-indicator').style.color = otherTeam===1?'var(--team1)':'var(--team2)';
  document.getElementById('timer-num').textContent = timeLeft;
  document.getElementById('timer-num').style.color = '';
  setTimerRing(timeLeft,10,'pass');

  document.getElementById('phase-main').style.display = 'none';
  document.getElementById('phase-pass').style.display = 'block';

  SFX.play('pass');

  state.timerInterval = setInterval(() => {
    timeLeft--;
    document.getElementById('timer-num').textContent = timeLeft;
    setTimerRing(timeLeft,10,'pass');
    if (timeLeft <= 5 && timeLeft > 0) SFX.play('tick');
    if (timeLeft<=0) { clearInterval(state.timerInterval); document.getElementById('timer-label').textContent='انتهى الوقت!'; SFX.play('timeout'); skipToReveal(); }
  }, 1000);
}

function skipToReveal() {
  // ── GOAL SORT hook ─────────────────────────────────────────────────
  if (state.currentQ && state.currentQ.q.type === 'goal_sort') {
    clearInterval(state.timerInterval);
    document.getElementById('phase-pre').style.display  = 'none';
    document.getElementById('phase-main').style.display = 'none';
    document.getElementById('phase-pass').style.display = 'none';
    gsReveal();
    return;
  }

  clearInterval(state.timerInterval);
  document.getElementById('phase-pre').style.display = 'none';
  document.getElementById('phase-main').style.display = 'none';
  document.getElementById('phase-pass').style.display = 'none';

  // إخفاء ملعب الأهداف عند إظهار الإجابة
  const goalMapUi = document.getElementById('goal-map-ui');
  if (goalMapUi) goalMapUi.style.display = 'none';

  // كشف رقم القميص
  if (state.currentQ && state.currentQ.q.type === 'jersey_number') {
    revealJerseyNumber(state.currentQ.q);
  }

  // دعم مفتاح answer (خرائط الأهداف) إلى جانب مفتاح a العادي
  if (state.currentQ) {
    const cq = state.currentQ.q;
    const finalAnswer = cq.answer || cq.a;
    if (finalAnswer) document.getElementById('answer-text').textContent = finalAnswer;
  }

  const answerSection = document.getElementById('answer-section');
  const scoringSection = document.getElementById('scoring-section');
  if (answerSection) {
    answerSection.style.display = '';
    answerSection.classList.add('visible');
  }
  if (scoringSection) {
    scoringSection.style.display = '';
    scoringSection.classList.add('visible');
  }

  // إظهار وجه اللاعب وإخفاء علامة الاستفهام
  const futFace = document.getElementById('fut-player-face');
  const futMark = document.getElementById('fut-question-mark');
  if (futFace && futMark) {
    futFace.style.display = 'block';
    futMark.style.display = 'none';
  }
}

function markBtnAnswered(btn, team, playerName) {
  btn.classList.add('done', `done-t${team}`);
  const shortName = playerName.length > 6 ? playerName.slice(0,6)+'…' : playerName;
  btn.innerHTML = `<span class="q-btn-inner"><span class="q-btn-pts">✓</span><span class="q-btn-who">${shortName}</span></span>`;
}

function markBtnNobody(btn) {
  btn.classList.add('done','done-nobody');
  btn.innerHTML = `<span class="q-btn-inner"><span class="q-btn-pts">—</span></span>`;
}

// ============================================================
// SCORING & GAME OVER
// ============================================================
function buildScoringPlayers() {
  [1,2].forEach(t => {
    const container = document.getElementById(`score-players-t${t}`);
    container.innerHTML = '';
    document.getElementById(`score-t${t}-name`).textContent = state.teams[t].name;
    state.teams[t].players.forEach(p => {
      // Hide muted player from scoring options
      if (state.mutedPlayer && state.mutedPlayer.playerName === p && state.mutedPlayer.team === t) {
        const muted = document.createElement('div');
        muted.className = 'player-score-btn';
        muted.style.cssText = 'opacity:.35;cursor:not-allowed;text-decoration:line-through;';
        muted.textContent = `🤐 ${p}`;
        container.appendChild(muted);
        return;
      }
      const btn = document.createElement('button');
      btn.className = 'player-score-btn';
      btn.textContent = p;
      btn.onclick = () => selectWinner(btn,p,t);
      container.appendChild(btn);
    });
  });
}

function selectWinner(btn, playerName, team) {
  document.querySelectorAll('.player-score-btn').forEach(b=>b.classList.remove('selected-winner'));
  btn.classList.add('selected-winner');
  state.selectedWinner = {playerName,team};
  document.getElementById('btn-confirm').disabled = false;
}

function awardNobody() {
  document.querySelectorAll('.player-score-btn').forEach(b=>b.classList.remove('selected-winner'));
  state.selectedWinner = {playerName:null,team:0};
  document.getElementById('btn-confirm').disabled = false;
  SFX.play('nobody');
}

function confirmScore() {
  const {currentQ} = state;
  if (!currentQ) return;
  const winner = state.selectedWinner;
  const ap = state.activePower;

  let basePts = currentQ.isDouble ? currentQ.q.points*2 : currentQ.q.points;
  let skipTurnSwitch = false;

  // DEADLY: scale pts by remaining time
  if (ap && ap.type === 'deadly') {
    const tLeft = typeof state.deadlyTimeLeft === 'number' ? state.deadlyTimeLeft : 60;
    basePts = Math.max(0, Math.round(basePts * (tLeft / 60)));
    state.deadlyCountdownActive = false;
    document.getElementById('modal-pts-badge')?.classList.remove('deadly-ticking');
  }

  if (ap && ap.type==='red') {
    basePts = 0;
    showToast('🟥 الكارت الأحمر — تم إلغاء النقاط!','var(--card-red)');
    flashScreen('var(--card-red)');
  }

  if (ap && ap.type==='yellow') {
    basePts = Math.floor(basePts/2);
  }

  if (ap && ap.type==='doubleAns') {
    showToast('💬 إجابة مرتين — النقاط عادية','var(--accent3)');
  }

  // BOMB logic — owner only
  if (ap && ap.type==='bomb') {
    const originalPts = currentQ.isDouble ? currentQ.q.points*2 : currentQ.q.points;
    if (winner && winner.team > 0 && winner.team === ap.team) {
      basePts = originalPts * 2;
      currentQ.bombPenaltyApplied = false;
      showToast(`💣 القنبلة — نقاط مضاعفة لفريقك! +${basePts}`, '#ef4444');
      flashScreen('#ef4444');
      spawnParticles(window.innerWidth/2, window.innerHeight/2, '#ef4444', 30);
    } else if (winner && winner.team > 0 && winner.team !== ap.team && !currentQ.bombPenaltyApplied) {
      applyBombPenaltyIfNeeded();
    } else if ((!winner || winner.team === 0) && !currentQ.bombPenaltyApplied) {
      applyBombPenaltyIfNeeded();
    }
  }

  if (winner && winner.team>0 && winner.playerName) {
    state.scores[winner.team] += basePts;

    if (ap && ap.type==='hole' && winner.team === ap.team) {
      const otherTeam = winner.team===1?2:1;
      const deduct = currentQ.isDouble ? currentQ.q.points*2 : currentQ.q.points;
      state.scores[otherTeam] -= deduct;
      flashScreen('var(--hole)');
      spawnParticles(window.innerWidth/2, window.innerHeight/2, 'var(--hole)', 25);
      showToast(`🕳️ الحفرة — خُصم ${deduct} من ${state.teams[otherTeam].name}`,'var(--hole)');
      animateScoreEl(otherTeam);
    }

    if (ap && ap.type==='yellow') showToast(`🟨 كارت أصفر — ${basePts} نقطة فقط`,'var(--card-yellow)');
    if (ap && ap.type==='deadly') showToast(`⏳ العد القاتل — ${basePts} نقطة فقط`, '#dc2626');

    // EXTRA TURN logic — winner gets another turn (not for special question types)
    const _noExtraTurnTypes = ['lineup', 'globe', 'goal_sort', 'diagnosis_clues', 'tiki'];
    if (ap && ap.type==='extraTurn' && winner.team === ap.team && !_noExtraTurnTypes.includes(currentQ.q?.type)) {
      skipTurnSwitch = true;
      showToast(`⚡ دور إضافي لـ ${state.teams[winner.team].name}!`, '#fbbf24');
      flashScreen('#fbbf24');
    }

    state.playerScores[winner.playerName] = (state.playerScores[winner.playerName]||0) + basePts;
    state.playerAnswers[winner.playerName] = (state.playerAnswers[winner.playerName]||0) + 1;
    document.getElementById('score-team1').textContent = state.scores[1];
    document.getElementById('score-team2').textContent = state.scores[2];
    animateScoreEl(winner.team);
    SFX.play('score');
    const winColor = winner.team===1?'var(--team1)':'var(--team2)';
    flashScreen(winColor);
    updateMiniScore(winner.team);
  }

  state.gameData[currentQ.catIndex].questions[currentQ.qIndex].isDone = true;
  
  const key = `${currentQ.catIndex}-${currentQ.qIndex}`;
  if (winner && winner.team > 0 && winner.playerName) {
    state.questionAnswers[key] = { team: winner.team, playerName: winner.playerName };
    if (!currentQ.isFog) markBtnAnswered(currentQ.btnEl, winner.team, winner.playerName);
  } else {
    state.questionAnswers[key] = { team: 0, playerName: null };
    if (!currentQ.isFog) markBtnNobody(currentQ.btnEl);
  }

  if (!skipTurnSwitch) state.currentTurn = state.currentTurn===1?2:1;

  state.mutedPlayer = null;
  state.dictatorPending = null;
  state.deadlyCountdownActive = false;
  state.deadlyTimeLeft = 60;
  state.activePower = null;

  // Clear fog after question — rebuild normal board
  if (state.fogActive !== null) {
    state.fogActive = null;
    clearFogFromBoard();
  } else if (currentQ.isFog) {
    // Fog was active, rebuild fog board to update available count
    buildGameBoard(true);
  }
  saveGameState();
  updateTurnIndicator();
  updatePowerBanners();
  
  document.getElementById('q-modal').classList.remove('open');
  clearInterval(state.timerInterval);
  checkGameOver();
}

function checkGameOver() {
  const allDone = Array.from(document.querySelectorAll('.q-btn')).every(b=>b.classList.contains('done'));
  if (allDone) {
    clearGameState();
    setTimeout(showEndgameSequence, 800);
  }
}

function showEndgameSequence() {
  const losingTeam  = state.scores[1] < state.scores[2] ? 1 : state.scores[2] < state.scores[1] ? 2 : null;
  const winningTeam = losingTeam === 1 ? 2 : losingTeam === 2 ? 1 : null;
  const isDraw      = losingTeam === null;

  // كاتيجوريز مؤهلة للعجلة والرهان (مفيهاش lineup أو globe أو goal_sort)
  const hasEligibleCatsForWheel = state.selectedCategories.some((c, ci) =>
    !state.gameData[ci]?.questions?.some(q => q.type === 'lineup' || q.type === 'globe' || q.type === 'goal_sort' || q.type === 'jersey_number' || q.type === 'diagnosis_clues' || q.type === 'tiki')
  );

  const loserHasWager  = losingTeam  && state.teamPowerPool[losingTeam]?.includes('finalWager')  && !state.finalWagerDone && hasEligibleCatsForWheel;
  const loserHasWheel  = losingTeam  && state.teamPowerPool[losingTeam]?.includes('wheel')        && !state.wheelDone     && hasEligibleCatsForWheel;
  const winnerHasWager = winningTeam && state.teamPowerPool[winningTeam]?.includes('finalWager')  && !state.finalWagerDone && hasEligibleCatsForWheel;
  const winnerHasWheel = winningTeam && state.teamPowerPool[winningTeam]?.includes('wheel')       && !state.wheelDone     && hasEligibleCatsForWheel;

  // If both teams have endgame powers → ask LOSER only (about their power)
  // Losing team's power takes priority
  const bothHaveEndgame = (loserHasWager || loserHasWheel) && (winnerHasWager || winnerHasWheel);

  if (isDraw) {
    // In a draw, if any team has finalWager, ask them (wheel is pointless in draw)
    const t1Wager = state.teamPowerPool[1]?.includes('finalWager') && !state.finalWagerDone && hasEligibleCatsForWheel;
    const t2Wager = state.teamPowerPool[2]?.includes('finalWager') && !state.finalWagerDone && hasEligibleCatsForWheel;
    if (t1Wager || t2Wager) {
      const askTeam = t1Wager ? 1 : 2;
      showEndgameChoice(askTeam, 'finalWager');
    } else {
      showEndGame();
    }
    return;
  }

  // Determine who to ask and about what
  if (loserHasWager || loserHasWheel) {
    // Ask loser about their power (wager preferred over wheel if they have both)
    const power = loserHasWager ? 'finalWager' : 'wheel';
    showEndgameChoice(losingTeam, power);
  } else if (winnerHasWager) {
    // Winner has wager — ask them (could be interesting even for winner)
    showEndgameChoice(winningTeam, 'finalWager');
  } else {
    // Winner only has wheel — don't ask (prizes favor loser, useless for winner)
    showEndGame();
  }
}

function showEndgameChoice(teamNum, power) {
  // Use existing fw-choice-overlay for both wager and wheel prompts
  const ov = document.getElementById('fw-choice-overlay');
  const teamsDiv = document.getElementById('fw-choice-teams');
  teamsDiv.innerHTML = '';

  const badge = document.createElement('div');
  badge.className = 'fw-choice-team-badge';
  badge.style.cssText = `background:${teamNum===1?'rgba(79,142,247,.15)':'rgba(247,97,79,.15)'};border:1px solid ${teamNum===1?'rgba(79,142,247,.4)':'rgba(247,97,79,.4)'};color:${teamNum===1?'var(--team1)':'var(--team2)'};padding:8px 18px;border-radius:20px;font-weight:700;font-size:14px;`;
  const icon = power === 'finalWager' ? '💸' : '🎡';
  const powerName = power === 'finalWager' ? 'الرهان الأخير' : 'عجلة المصير';
  badge.textContent = `${icon} ${state.teams[teamNum].name}`;
  teamsDiv.appendChild(badge);

  // Update button labels
  document.querySelector('.fw-choice-yes').textContent = `نعم، نلعب ${powerName}! ${icon}`;
  document.querySelector('.fw-choice-no').textContent = 'لا، روح للنتيجة ⬅';

  // Store what to do on yes
  ov._pendingTeam = teamNum;
  ov._pendingPower = power;

  ov.classList.add('active');
  SFX.play('fanfare');
  flashScreen(power === 'finalWager' ? '#ec4899' : '#f59e0b');
  spawnParticles(window.innerWidth/2, window.innerHeight/2, power === 'finalWager' ? '#ec4899' : '#f59e0b', 35);

  // Update title
  document.querySelector('.fw-choice-title').textContent = power === 'finalWager' ? '💸 الرهان الأخير' : '🎡 عجلة المصير';
  document.querySelector('.fw-choice-subtitle').textContent = `${state.teams[teamNum].name} — عايز تفعّل خاصيتك؟`;
}

function fwChoiceYes() {
  const ov = document.getElementById('fw-choice-overlay');
  const power = ov._pendingPower;
  const team  = ov._pendingTeam;
  ov.classList.remove('active');
  if (power === 'finalWager') {
    state.finalWagerDone = false; // reset so startFinalWager can run
    setTimeout(startFinalWager, 400);
  } else {
    state.wheelDone = false;
    setTimeout(() => startWheelOfDestiny(team), 400);
  }
}

function fwChoiceNo() {
  document.getElementById('fw-choice-overlay').classList.remove('active');
  setTimeout(showEndGame, 300);
}

function openQuestion(catIndex, qIndex) {
  const btn = document.getElementById(`qbtn-${catIndex}-${qIndex}`);
  if (btn.classList.contains('done')) return;
  const cat = state.gameData[catIndex];
  const q = cat.questions[qIndex];
  const isLineup = q.type === 'lineup';
  const isDiagnosis = q.type === 'diagnosis_clues';
  const isTiki = q.type === 'tiki';

  // ─── TIKI-TAKA-TOE ───
  if (isTiki) {
    if (state.dictatorPending) { state.dictatorPending = null; updatePowerBanners(); }
    if (state.activePower) {
      showToast('⚽ XO-Football لا يدعم الخواص! هترجع للفريق', '#f59e0b');
      const pt = state.activePower.type;
      if (state.powers[state.activePower.team]) state.powers[state.activePower.team][pt] = false;
      state.activePower = null;
      updatePowerBanners(); refreshBoardPowers();
    }
    state.currentQ = {catIndex, qIndex, q, cat, isDouble:false, btnEl:btn, bombPenaltyApplied:false};
    state.selectedWinner = null;
    SFX.play('open');
    openTikiGame(q, catIndex, qIndex, btn);
    return;
  }

  // ─── GLOBE ROUND ───
  if (q.type === 'globe') {
    if (state.activePower && state.activePower.type === 'bomb') {
      showToast('💣 القنبلة لا تعمل مع الجلوب! هترجع للفريق', '#f59e0b');
      state.powers[state.activePower.team].bomb = false;
      state.activePower = null;
      updatePowerBanners();
      refreshBoardPowers();
    }
    if (state.activePower && state.activePower.type === 'extraTurn') {
      showToast('⚡ الدور الإضافي لا يعمل مع الجلوب! هيرجع للفريق', '#fbbf24');
      state.powers[state.activePower.team].extraTurn = false;
      state.activePower = null;
      updatePowerBanners();
      refreshBoardPowers();
    }
    state.currentQ = {catIndex, qIndex, q, cat, isDouble: false, btnEl: btn, bombPenaltyApplied: false};
    openGlobeRound(q, catIndex, qIndex, btn);
    return;
  }

  const isDouble = state.doubleInfo && state.doubleInfo.cat_index===catIndex && state.doubleInfo.q_index===qIndex;

  if (isDiagnosis) {
    if (state.dictatorPending) { state.dictatorPending = null; updatePowerBanners(); }
    if (state.activePower && state.activePower.type === 'bomb') {
      showToast('💣 القنبلة لا تعمل مع الدياجنوز! هترجع للفريق', '#f59e0b');
      state.powers[state.activePower.team].bomb = false;
      state.activePower = null;
      updatePowerBanners();
      refreshBoardPowers();
    }
    if (state.activePower && state.activePower.type === 'extraTurn') {
      showToast('⚡ الدور الإضافي لا يعمل مع الدياجنوز! هيرجع للفريق', '#fbbf24');
      state.powers[state.activePower.team].extraTurn = false;
      state.activePower = null;
      updatePowerBanners();
      refreshBoardPowers();
    }
    state.currentQ = {catIndex, qIndex, q, cat, isDouble, btnEl: btn, bombPenaltyApplied: false};
    state.selectedWinner = null;
    if (isDouble) showDoubleDrama(() => openDiagnosisRound(isDouble, q, cat));
    else { SFX.play('open'); openDiagnosisRound(isDouble, q, cat); }
    return;
  }

  // كاتيجوري التشكيلات: مفيش خواص، مفيش double، مفيش dictator
  if (isLineup) {
    if (state.dictatorPending) { state.dictatorPending = null; updatePowerBanners(); }
    if (state.activePower && state.activePower.type === 'bomb') {
      showToast('💣 القنبلة لا تعمل مع التشكيلات! هترجع للفريق', '#f59e0b');
      state.powers[state.activePower.team].bomb = false;
      state.activePower = null;
      updatePowerBanners();
      refreshBoardPowers();
    } else if (state.activePower && state.activePower.type === 'extraTurn') {
      showToast('⚡ الدور الإضافي لا يعمل مع التشكيلات! هيرجع للفريق', '#fbbf24');
      state.powers[state.activePower.team].extraTurn = false;
      state.activePower = null;
      updatePowerBanners();
      refreshBoardPowers();
    } else if (state.activePower) {
      state.activePower = null;
      updatePowerBanners();
      refreshBoardPowers();
    }
    state.currentQ = {catIndex, qIndex, q, cat, isDouble: false, btnEl: btn, bombPenaltyApplied: false};
    state.selectedWinner = null;
    SFX.play('open');
    _openQuestionModal(false, q, cat);
    return;
  }

  // Handle dictator: if pending, only the forcing team can click (they choose for opponent)
  if (state.dictatorPending) {
    const forcingTeam = state.dictatorPending.forcingTeam;
    // Clear dictator flag now that choice was made
    state.dictatorPending = null;
    updatePowerBanners();
  }

  state.currentQ = {catIndex,qIndex,q,cat,isDouble,btnEl:btn, bombPenaltyApplied: false};
  state.selectedWinner = null;

  if (isDouble) {
    showDoubleDrama(() => _openQuestionModal(isDouble, q, cat));
  } else {
    SFX.play('open');
    _openQuestionModal(isDouble, q, cat);
  }
}

async function refundUnusedQuestions() {
  if (!state.gameData || !authData.token) return;
  const unused = [];
  state.gameData.forEach(cat => {
    cat.questions.forEach(q => {
      if (!q.isDone) {
        unused.push({ file: cat.file, index: q.index });
      }
    });
  });
  
  if (unused.length > 0) {
    try {
      await fetch('/api/refund-questions', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Authorization': authData.token },
        body: JSON.stringify({ refund_data: unused })
      });
    } catch(e) { console.error("Error refunding questions:", e); }
  }
}

async function forceEndGame() {
  if (confirm("هل أنت متأكد أنك تريد إنهاء اللعبة الآن وإعلان النتيجة؟ سيتم حفظ الأسئلة التي لم تُفتح للمرات القادمة.")) {
    await refundUnusedQuestions();
    clearGameState();
    showEndGame();
  }
}

// ============================================================
// END GAME
// ============================================================
function showEndGame() {
  const winner = state.scores[1]>state.scores[2]?1:state.scores[2]>state.scores[1]?2:0;
  document.getElementById('end-t1-name').textContent = state.teams[1].name;
  document.getElementById('end-t1-name2').textContent = state.teams[1].name;
  document.getElementById('end-t2-name').textContent = state.teams[2].name;
  document.getElementById('end-t2-name2').textContent = state.teams[2].name;
  document.getElementById('end-t1-score').textContent = state.scores[1];
  document.getElementById('end-t2-score').textContent = state.scores[2];
  if (winner===0) { document.getElementById('end-winner-title').textContent='تعادل! 🤝'; document.getElementById('end-winner-name').textContent=''; }
  else { document.getElementById('end-winner-title').textContent='🏆 الفائز'; document.getElementById('end-winner-name').textContent=state.teams[winner].name; document.getElementById('end-winner-name').style.color=winner===1?'var(--team1)':'var(--team2)'; }
  let mvp=null,maxPts=-1;
  for (const [p,pts] of Object.entries(state.playerScores)) { if (pts>maxPts){maxPts=pts;mvp=p;} }
  if (mvp) {
    document.getElementById('mvp-name').textContent=mvp;
    const mvpTeam=state.teams[1].players.includes(mvp)?state.teams[1].name:state.teams[2].name;
    document.getElementById('mvp-team').textContent=mvpTeam;
    document.getElementById('mvp-stat').textContent=`${maxPts} نقطة • ${state.playerAnswers[mvp]} إجابة صحيحة`;
  }
  [1,2].forEach(t=>{
    const container=document.getElementById(`stats-team${t}-players`);
    container.innerHTML='';
    state.teams[t].players.forEach(p=>{
      const row=document.createElement('div'); row.className='player-stat-row';
      row.innerHTML=`<span class="player-stat-name">${p}</span><span class="player-stat-pts" style="color:${t===1?'var(--team1)':'var(--team2)'}">${state.playerScores[p]||0} نقطة</span>`;
      container.appendChild(row);
    });
  });
  showPage('end');

  // Fanfare + fireworks
  SFX.play('fanfare');
  setTimeout(spawnEndFireworks, 300);

  // حفظ الماتش في السجل
  _saveMatchToHistory(winner, mvp, maxPts);
}

async function _saveMatchToHistory(winner, mvp, mvpPts) {
  try {
    const winnerKey = winner===1?'team1':winner===2?'team2':'draw';
    const winnerName = winner>0 ? state.teams[winner].name : '';
    const mvpTeam = mvp ? (state.teams[1].players.includes(mvp) ? state.teams[1].name : state.teams[2].name) : '';
    const players = [];
    [1,2].forEach(t => {
      state.teams[t].players.forEach(p => {
        players.push({
          name: p, team: t,
          team_name: state.teams[t].name,
          points: state.playerScores[p]||0,
          answers: state.playerAnswers[p]||0
        });
      });
    });
    const categories = state.selectedCategories.map(c => c.name || c.file || '');
    await fetch('/api/match/save', {
      method:'POST',
      headers:{'Content-Type':'application/json','Authorization':authData.token},
      body: JSON.stringify({
        team1_name:  state.teams[1].name,
        team2_name:  state.teams[2].name,
        team1_score: state.scores[1],
        team2_score: state.scores[2],
        winner:      winnerKey,
        winner_name: winnerName,
        mvp_name:    mvp||'',
        mvp_team:    mvpTeam,
        mvp_points:  mvpPts||0,
        players,
        categories
      })
    });
  } catch(e) { console.warn('Save match error:', e); }
}

function newGame() {
  state.scores={1:0,2:0}; state.playerScores={}; state.playerAnswers={}; state.questionAnswers={};
  state.selectedCategories=[]; state.activePower=null; state.currentTurn=1;
  state.powers={1:{hole:false,yellow:false,red:false,doubleAns:false,mute:false,dictator:false,shield:false,bomb:false,extraTurn:false,finalWager:false,deadly:false,fog:false,wheel:false},2:{hole:false,yellow:false,red:false,doubleAns:false,mute:false,dictator:false,shield:false,bomb:false,extraTurn:false,finalWager:false,deadly:false,fog:false,wheel:false}};
  state.teamPowerPool={1:[],2:[]};
  state.mutedPlayer=null; state.dictatorPending=null; state.shieldActive={1:0,2:0};
  state.fogActive=null; state.deadlyCountdownActive=false; state.deadlyTimeLeft=60; state.finalWagerDone=false; state.wheelDone=false;
  showPage('setup');
}


// ============================================================
// LEADERBOARD
// ============================================================
async function openLeaderboard() {
  showPage('leaderboard');
  const listEl = document.getElementById('lb-list');
  listEl.innerHTML = '<div class="lb-empty">⏳ جاري التحميل…</div>';
  try {
    const res  = await fetch('/api/match/history', {
      headers: {'Authorization': authData.token}
    });
    if (res.status === 401) { logout(); return; }
    const matches = await res.json();
    if (!matches.length) {
      listEl.innerHTML = '<div class="lb-empty">🎮 لا توجد ماتشات محفوظة بعد — العب أول ماتش!</div>';
      document.getElementById('lb-subtitle').textContent = 'لا توجد بيانات بعد';
      return;
    }
    document.getElementById('lb-subtitle').textContent = `${matches.length} ماتش محفوظ`;
    listEl.innerHTML = '';
    matches.forEach((m, i) => {
      const rankClass = i===0?'gold':i===1?'silver':i===2?'bronze':'';
      const rankIcon  = i===0?'🥇':i===1?'🥈':i===2?'🥉':`${i+1}`;
      const date = new Date(m.played_at * 1000).toLocaleDateString('ar-EG', {day:'numeric',month:'short',year:'numeric'});
      const cats = (m.categories||[]).slice(0,3).join(' · ') + ((m.categories||[]).length>3?'…':'');
      const winnerTxt = m.winner==='draw' ? '🤝 تعادل' : m.winner_name ? `🏆 ${m.winner_name}` : '';
      const card = document.createElement('div');
      card.className = 'lb-card';
      card.onclick   = () => openMatchDetail(m._id);
      card.innerHTML = `
        <div class="lb-rank ${rankClass}">${rankIcon}</div>
        <div class="lb-info">
          <div class="lb-teams">
            <span class="t1c">${m.team1_name}</span>
            <span style="color:var(--border);margin:0 6px;">vs</span>
            <span class="t2c">${m.team2_name}</span>
          </div>
          <div class="lb-meta">
            ${winnerTxt ? `<span class="lb-winner-badge">${winnerTxt}</span>` : ''}
            ${m.mvp_name ? `<span>⭐ MVP: ${m.mvp_name}</span>` : ''}
            <span>📅 ${date}</span>
          </div>
          ${cats ? `<div class="lb-cats">📂 ${cats}</div>` : ''}
        </div>
        <div class="lb-score-col">
          <div class="lb-top-score">${m.top_score}</div>
          <div class="lb-score-lbl">أعلى نقطة</div>
          <div style="font-size:12px;color:var(--text-dim);margin-top:3px;">${m.team1_score} — ${m.team2_score}</div>
        </div>`;
      listEl.appendChild(card);
    });
  } catch(e) {
    listEl.innerHTML = '<div class="lb-empty" style="color:var(--accent2);">خطأ في التحميل</div>';
  }
}

async function openMatchDetail(matchId) {
  const overlay = document.getElementById('match-detail-overlay');
  const content = document.getElementById('md-content');
  content.innerHTML = '<div style="text-align:center;padding:40px;color:var(--text-dim);">⏳ جاري التحميل…</div>';
  overlay.classList.add('open');
  document.body.style.overflow = 'hidden';
  try {
    const res   = await fetch(`/api/match/${matchId}`, {
      headers: {'Authorization': authData.token}
    });
    const match = await res.json();
    if (match.error) throw new Error(match.error);

    const date = new Date(match.played_at * 1000).toLocaleDateString('ar-EG', {
      weekday:'long', day:'numeric', month:'long', year:'numeric'
    });
    const t1Color = 'var(--team1)', t2Color = 'var(--team2)';
    const t1Players = (match.players||[]).filter(p=>p.team===1);
    const t2Players = (match.players||[]).filter(p=>p.team===2);

    const playersHtml = (players, tColor) => players.map(p =>
      `<div class="md-player-row">
        <span>${p.name}</span>
        <span style="color:${tColor};font-weight:700;">${p.points} نقطة <span style="color:var(--text-dim);font-weight:400;font-size:11px;">(${p.answers} إجابة)</span></span>
      </div>`
    ).join('');

    const catsHtml = (match.categories||[]).map(c =>
      `<span class="md-cat-chip">📂 ${c}</span>`
    ).join('');

    const winnerBadge = match.winner==='draw'
      ? `<div style="text-align:center;font-size:18px;font-weight:700;color:var(--text-dim);">🤝 تعادل</div>`
      : `<div style="text-align:center;margin-bottom:10px;"><span class="lb-winner-badge" style="font-size:14px;padding:5px 18px;">🏆 الفائز: ${match.winner_name}</span></div>`;

    content.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:4px;">
        <h3 style="font-size:20px;font-weight:900;color:var(--text);">تفاصيل الماتش</h3>
      </div>
      <div class="md-date">📅 ${date}</div>
      ${winnerBadge}
      <div class="md-score-banner">
        <div class="md-team-score">
          <div class="md-team-name-s" style="color:${t1Color}">${match.team1_name}</div>
          <div class="md-score-big" style="color:${t1Color}">${match.team1_score}</div>
        </div>
        <div class="md-vs">VS</div>
        <div class="md-team-score">
          <div class="md-team-name-s" style="color:${t2Color}">${match.team2_name}</div>
          <div class="md-score-big" style="color:${t2Color}">${match.team2_score}</div>
        </div>
      </div>

      ${match.mvp_name ? `
      <div class="md-section">
        <h4>⭐ أفضل لاعب</h4>
        <div class="md-mvp-card">
          <div style="font-size:32px;margin-bottom:6px;">🥇</div>
          <div style="font-size:22px;font-weight:900;color:var(--gold);">${match.mvp_name}</div>
          <div style="font-size:13px;color:var(--text-dim);margin-top:4px;">${match.mvp_team} • ${match.mvp_points} نقطة</div>
        </div>
      </div>` : ''}

      <div class="md-section">
        <h4>👥 إحصائيات اللاعبين</h4>
        <div class="md-players-grid">
          <div class="md-team-col t1">
            <div class="md-team-col-name">${match.team1_name}</div>
            ${playersHtml(t1Players, t1Color) || '<div style="color:var(--text-dim);font-size:12px;">لا يوجد بيانات</div>'}
          </div>
          <div class="md-team-col t2">
            <div class="md-team-col-name">${match.team2_name}</div>
            ${playersHtml(t2Players, t2Color) || '<div style="color:var(--text-dim);font-size:12px;">لا يوجد بيانات</div>'}
          </div>
        </div>
      </div>

      ${catsHtml ? `
      <div class="md-section">
        <h4>📂 الكاتيجوريز</h4>
        <div class="md-cats-row">${catsHtml}</div>
      </div>` : ''}
    `;
  } catch(e) {
    content.innerHTML = `<div style="color:var(--accent2);text-align:center;padding:30px;">خطأ في التحميل</div>`;
  }
}

function closeMatchDetail() {
  document.getElementById('match-detail-overlay').classList.remove('open');
  document.body.style.overflow = '';
}

// ============================================================
// RANDOM POWER ASSIGNMENT
// ============================================================
function assignRandomPowers() {
  const ATTACK  = ['yellow','red','mute','dictator','deadly','fog'];
  const SELF    = ['hole','doubleAns','bomb','extraTurn','shield'];
  const ENDGAME = ['finalWager','wheel'];
  const ALL_REST = [...ATTACK, ...SELF];

  function shuffle(arr) {
    const a = [...arr];
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }
  function pick(arr, n) { return shuffle(arr).slice(0, n); }

  function buildPool() {
    // 1 guaranteed attack + 1 guaranteed self/defense
    const atk  = pick(ATTACK, 1);
    const self = pick(SELF, 1);
    const taken = new Set([...atk, ...self]);
    // Fill 2 remaining slots from non-endgame pool
    const fill = shuffle(ALL_REST.filter(p => !taken.has(p))).slice(0, 2);
    return shuffle([...atk, ...self, ...fill]);
  }

  const pool1 = buildPool();
  const pool2 = buildPool();

  // Each team independently: 50% chance to get 1 endgame power (max 1 per team)
  [pool1, pool2].forEach(pool => {
    if (Math.random() < 0.5) {
      const eg = pick(ENDGAME, 1)[0];
      pool[3] = eg; // replace last slot
    }
  });

  state.teamPowerPool[1] = pool1;
  state.teamPowerPool[2] = pool2;
}

// ============================================================
// POWER REVEAL OVERLAY
// ============================================================
const POWER_DISPLAY = {
  hole:       { icon:'🕳️', name:'الحفرة',        color:'var(--hole)' },
  doubleAns:  { icon:'💬', name:'إجابة ×٢',      color:'var(--accent3)' },
  yellow:     { icon:'🟨', name:'كارت أصفر',    color:'var(--card-yellow)' },
  red:        { icon:'🟥', name:'كارت أحمر',    color:'var(--card-red)' },
  mute:       { icon:'🤐', name:'الكاتم',         color:'#a855f7' },
  dictator:   { icon:'👉', name:'الديكتاتور',    color:'#f97316' },
  shield:     { icon:'🛡️', name:'الدرع',         color:'#22d3ee' },
  bomb:       { icon:'💣', name:'القنبلة',       color:'#ef4444' },
  extraTurn:  { icon:'⚡', name:'دور إضافي',     color:'#fbbf24' },
  deadly:     { icon:'⏳', name:'عد تنازلي قاتل', color:'#dc2626' },
  fog:        { icon:'🌫️', name:'ضبابية السؤال',  color:'#64748b' },
  finalWager: { icon:'💸', name:'الرهان الأخير',  color:'#ec4899' },
  wheel:      { icon:'🎡', name:'عجلة المصير',    color:'#f59e0b' },
};

function showPowerReveal(callback) {
  const overlay = document.getElementById('power-reveal-overlay');
  document.getElementById('pr-t1-label').textContent = state.teams[1].name;
  document.getElementById('pr-t2-label').textContent = state.teams[2].name;

  [1,2].forEach(t => {
    const container = document.getElementById(`pr-cards-t${t}`);
    container.innerHTML = '';
    state.teamPowerPool[t].forEach((pType, i) => {
      const cfg = POWER_DISPLAY[pType] || { icon:'⭐', name:pType, color:'var(--accent)' };
      const card = document.createElement('div');
      card.className = 'pr-card';
      card.style.borderColor = cfg.color;
      card.style.color = cfg.color;
      card.style.transitionDelay = `${(t===1?i:i+0.15)*0.18+0.3}s`;
      card.innerHTML = `<span class="pr-card-icon">${cfg.icon}</span><span class="pr-card-name">${cfg.name}</span>`;
      container.appendChild(card);
    });
  });

  overlay.classList.add('active');
  SFX.play('fanfare');
  flashScreen('var(--gold)');
  spawnParticles(window.innerWidth/2, window.innerHeight/2, 'var(--gold)', 40);

  // Reveal cards with staggered animation
  setTimeout(() => {
    overlay.querySelectorAll('.pr-card').forEach(card => card.classList.add('revealed'));
  }, 200);

  // Store callback for when user clicks continue
  overlay._callback = callback;
}

function hidePowerReveal() {
  const overlay = document.getElementById('power-reveal-overlay');
  const cb = overlay._callback;
  overlay.classList.remove('active');
  if (cb) cb();
}

// ============================================================
// FINAL WAGER
// ============================================================
let fwTimerInterval = null;
let fwState = { t1Answered:false, t2Answered:false, question:null };

async function startFinalWager() {
  state.finalWagerDone = true;
  flashScreen('#ec4899');
  spawnParticles(window.innerWidth/2, window.innerHeight/2, '#ec4899', 45);
  SFX.play('doubledrama');

  // ── 1. جلب السؤال الأول ──────────────────────────────────
  const playedCats = state.selectedCategories
    .filter((c, ci) => !state.gameData[ci]?.questions?.some(q => q.type === 'lineup' || q.type === 'globe' || q.type === 'goal_sort' || q.type === 'jersey_number' || q.type === 'diagnosis_clues' || q.type === 'tiki'))
    .map(c => ({ file: c.file, name: c.name }));

  const inGameIndices = {};
  state.gameData.forEach((cat, ci) => {
    const fileKey = state.selectedCategories[ci]?.file;
    if (fileKey) inGameIndices[fileKey] = cat.questions.map(q => q.index).filter(i => i !== undefined);
  });

  let questionData = null;
  try {
    let res = await fetch('/api/final-wager-question', {
      method:'POST',
      headers:{'Content-Type':'application/json','Authorization':authData.token},
      body: JSON.stringify({ played_categories: playedCats, in_game_indices: inGameIndices })
    });
    if (res.status === 401) {
      const saved = localStorage.getItem('hq_auth');
      if (saved) {
        const parsed = JSON.parse(saved);
        if (parsed.token && parsed.token !== authData.token) {
          authData = parsed;
          res = await fetch('/api/final-wager-question', {
            method:'POST',
            headers:{'Content-Type':'application/json','Authorization':authData.token},
            body: JSON.stringify({ played_categories: playedCats, in_game_indices: inGameIndices })
          });
        }
      }
    }
    if (res.status !== 401) {
      questionData = await res.json();
      if (questionData.error) questionData = null;
    }
  } catch(e) { questionData = null; }

  // ── 2. إنشاء الـ session مع السؤال مضمّن فيه ─────────────
  let sessionId = null;
  try {
    const res = await fetch('/api/wager/create', {
      method:'POST',
      headers:{'Content-Type':'application/json','Authorization':authData.token},
      body: JSON.stringify({
        max_wager: 1000,
        team1_name:  state.teams[1].name,
        team2_name:  state.teams[2].name,
        team1_score: state.scores[1],
        team2_score: state.scores[2],
        question:    questionData?.question || null,
        category:    questionData?.category || ''
      })
    });
    const sData = await res.json();
    if (sData.session_id) sessionId = sData.session_id;
  } catch(e) { console.warn('Wager session error:', e); }

  fwState.question   = questionData?.question || null;
  fwState.category   = questionData?.category || '';
  fwState.sessionId  = sessionId;
  fwState.t1Answered = false;
  fwState.t2Answered = false;

  // ── ملء الـ overlay ───────────────────────────────────────
  const ov = document.getElementById('final-wager-overlay');
  document.getElementById('fw-t1-name').textContent  = state.teams[1].name;
  document.getElementById('fw-t2-name').textContent  = state.teams[2].name;
  document.getElementById('fw-t1-score').textContent = state.scores[1];
  document.getElementById('fw-t2-score').textContent = state.scores[2];
  document.getElementById('fw-cat-name').textContent = questionData ? `📂 ${questionData.category}` : '📂 سؤال خارجي (اسأل المضيف)';
  document.getElementById('fw-wager-1').value = '';
  document.getElementById('fw-wager-2').value = '';
  document.getElementById('fw-question-box').classList.remove('shown');
  document.getElementById('fw-answer-box').classList.remove('shown');
  document.getElementById('fw-judge-section').style.display = 'none';
  const _fwAnsBox = document.getElementById('fw-team-answers');
  if (_fwAnsBox) _fwAnsBox.style.display = 'none';
  document.getElementById('fw-phase-bet').style.display = 'flex';
  document.getElementById('fw-phase-timers').style.display = 'flex';
  document.getElementById('fw-btn-t1-timer').disabled = true;
  document.getElementById('fw-btn-t2-timer').disabled = true;
  document.getElementById('fw-timer-num').textContent  = '30';
  document.getElementById('fw-timer-label').textContent = 'انتظار...';
  document.getElementById('fw-timer-team').textContent  = '';
  document.getElementById('fw-judge-t1').textContent = `✅ صح ${state.teams[1].name} فقط`;
  document.getElementById('fw-judge-t2').textContent = `✅ صح ${state.teams[2].name} فقط`;

  // ── عرض اللينكين السريين ─────────────────────────────────
  const linkBox = document.getElementById('fw-wager-links');
  if (linkBox) {
    if (sessionId) {
      const base = location.origin + '/wager';
      const l1 = `${base}?session=${sessionId}&team=1`;
      const l2 = `${base}?session=${sessionId}&team=2`;
      linkBox.innerHTML = `
        <div style="background:rgba(236,72,153,.07);border:1px solid rgba(236,72,153,.25);border-radius:14px;padding:14px 16px;margin-bottom:14px;text-align:right;">
          <div style="font-size:12px;color:#ec4899;font-weight:700;letter-spacing:1px;margin-bottom:10px;">🔗 ابعت اللينك لكل فريق على واتساب</div>
          <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px;">
            <span style="font-size:12px;color:#4f8ef7;font-weight:700;flex-shrink:0;">${state.teams[1].name}</span>
            <code style="flex:1;background:var(--surface2);border-radius:8px;padding:5px 8px;font-size:10px;color:var(--text-dim);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;direction:ltr;">${l1}</code>
            <button onclick="navigator.clipboard.writeText('${l1}').then(()=>showToast('تم النسخ!','var(--accent3)'))" style="background:rgba(79,142,247,.15);border:1px solid rgba(79,142,247,.3);color:#4f8ef7;border-radius:8px;padding:5px 10px;font-size:11px;cursor:pointer;font-family:'Cairo';white-space:nowrap;">نسخ</button>
          </div>
          <div style="display:flex;align-items:center;gap:8px;">
            <span style="font-size:12px;color:#f7614f;font-weight:700;flex-shrink:0;">${state.teams[2].name}</span>
            <code style="flex:1;background:var(--surface2);border-radius:8px;padding:5px 8px;font-size:10px;color:var(--text-dim);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;direction:ltr;">${l2}</code>
            <button onclick="navigator.clipboard.writeText('${l2}').then(()=>showToast('تم النسخ!','var(--accent3)'))" style="background:rgba(247,97,79,.15);border:1px solid rgba(247,97,79,.3);color:#f7614f;border-radius:8px;padding:5px 10px;font-size:11px;cursor:pointer;font-family:'Cairo';white-space:nowrap;">نسخ</button>
          </div>
          <div style="margin-top:10px;font-size:11px;color:var(--text-dim);">كود الجلسة: <strong style="color:var(--gold);letter-spacing:2px;">${sessionId}</strong></div>
        </div>`;
      // ── Polling: استنى الفريقين يراهنوا ──
      fwStartWagerPolling(sessionId);
    } else {
      linkBox.innerHTML = '';
    }
  }

  setTimeout(() => ov.classList.add('active'), 300);
}

let fwPollInterval = null;

function fwStartWagerPolling(sessionId) {
  clearInterval(fwPollInterval);
  const statusEl = document.getElementById('fw-wager-status');
  fwState._wagersLoaded = false;
  fwPollInterval = setInterval(async () => {
    try {
      const res  = await fetch(`/api/wager/status/${sessionId}`);
      const data = await res.json();

      if (statusEl) {
        const t1w = data.team1_ready, t2w = data.team2_ready;
        const t1a = data.team1_answered, t2a = data.team2_answered;
        statusEl.innerHTML = `
          <span style="color:${t1a?'var(--accent3)':t1w?'#f59e0b':'var(--text-dim)'};">${t1a?'✅ إجابة':t1w?'💸 رهان':'⏳'} ${state.teams[1].name}</span>
          <span style="color:${t2a?'var(--accent3)':t2w?'#f59e0b':'var(--text-dim)'};">${t2a?'✅ إجابة':t2w?'💸 رهان':'⏳'} ${state.teams[2].name}</span>`;
      }

      if (data.both_ready && !fwState._wagersLoaded) {
        fwState._wagersLoaded = true;
        document.getElementById('fw-wager-1').value = data.wager1 ?? 0;
        document.getElementById('fw-wager-2').value = data.wager2 ?? 0;
        showToast('💰 الفريقين أكدوا الرهان — ننتظر الإجابات من اللينكات', 'var(--accent3)');
      }

      if (data.both_answered) {
        clearInterval(fwPollInterval);
        fwState.wager1 = data.wager1 ?? 0;
        fwState.wager2 = data.wager2 ?? 0;
        document.getElementById('fw-wager-1').value = fwState.wager1;
        document.getElementById('fw-wager-2').value = fwState.wager2;

        if (fwState.question) {
          renderQuestionContent(fwState.question, fwState.category || '', {
            text: 'fw-q-text', image: 'fw-q-image', board: 'fw-q-board',
            answerText: 'fw-answer-text', answerImage: 'fw-answer-image',
            futCard: 'fw-fut-card', fplCard: 'fw-fpl-card'
          });
        } else {
          document.getElementById('fw-q-text').textContent = 'السؤال الخارجي';
          document.getElementById('fw-answer-text').textContent = '—';
        }

        document.getElementById('fw-question-box').classList.add('shown');
        document.getElementById('fw-answer-box').classList.add('shown');
        document.getElementById('fw-judge-section').style.display = 'grid';
        document.getElementById('fw-phase-bet').style.display = 'none';
        document.getElementById('fw-phase-timers').style.display = 'none';
        const _fwTimerSec = document.getElementById('fw-timer-section');
        if (_fwTimerSec) _fwTimerSec.style.display = 'none';

        const answersBox = document.getElementById('fw-team-answers');
        if (answersBox) {
          document.getElementById('fw-ans-t1-label').textContent = state.teams[1].name;
          document.getElementById('fw-ans-t2-label').textContent = state.teams[2].name;
          document.getElementById('fw-ans-t1-text').textContent  = data.answer1 || '—';
          document.getElementById('fw-ans-t2-text').textContent  = data.answer2 || '—';
          answersBox.style.display = 'block';
        }

        if (statusEl) statusEl.innerHTML = `<span style="color:var(--accent3);font-weight:700;">✅ الفريقان أجابا — راجع الإجابات واحكم</span>`;
        SFX.play('score');
        showToast('📱 وصلت إجابات الفريقين للهوست', 'var(--accent3)');
      }
    } catch(e) {}
  }, 2000);
}

function fwStartQuestion() {
  // host no longer starts the question manually; kept for backward compatibility
  document.getElementById('fw-phase-bet').style.display = 'none';
}

function fwStartTimer(team) {
  // host timer disabled in final wager review mode
  return;
}

function fwRevealAnswer() {
  clearInterval(fwTimerInterval);
  document.getElementById('fw-answer-box').classList.add('shown');
  document.getElementById('fw-judge-section').style.display = 'grid';
  document.getElementById('fw-phase-timers').style.display = 'none';
  SFX.play('double');
  // Reveal fut face (main modal)
  const futFace = document.getElementById('fut-player-face');
  const futMark = document.getElementById('fut-question-mark');
  if (futFace && futMark) { futFace.style.display = 'block'; futMark.style.display = 'none'; }
  // Reveal fut face (fw card)
  rqcRevealFace({ futCard: 'fw-fut-card' });
}

function fwJudge(result) {
  const w1 = fwState.wager1 || 0;
  const w2 = fwState.wager2 || 0;

  if (result === 'both' || result === 't1') { state.scores[1] += w1; animateScoreEl(1); }
  else { state.scores[1] -= w1; animateScoreEl(1); }

  if (result === 'both' || result === 't2') { state.scores[2] += w2; animateScoreEl(2); }
  else { state.scores[2] -= w2; animateScoreEl(2); }

  const ov = document.getElementById('final-wager-overlay');

  const msgs = {
    both: '🎉 الفريقين أجابوا صح!', none: '💥 الفريقين أجابوا غلط!',
    t1: `✅ ${state.teams[1].name} صح فقط`, t2: `✅ ${state.teams[2].name} صح فقط`
  };
  flashScreen(result==='none'?'var(--card-red)':'var(--accent3)');
  spawnParticles(window.innerWidth/2, window.innerHeight/2, result==='none'?'#ef4444':'var(--gold)', 40);
  SFX.play(result==='none'?'nobody':'fanfare');
  showToast(msgs[result], result==='none'?'var(--card-red)':'var(--accent3)');

  setTimeout(() => {
    ov.classList.remove('active');
    clearInterval(fwPollInterval);
    const hasEligible = state.selectedCategories.some((c, ci) =>
      !state.gameData[ci]?.questions?.some(q => q.type === 'lineup' || q.type === 'globe' || q.type === 'goal_sort' || q.type === 'jersey_number' || q.type === 'diagnosis_clues' || q.type === 'tiki')
    );
    const hasWheel = (state.powers[1].wheel || state.powers[2].wheel) && !state.wheelDone && hasEligible;
    setTimeout(hasWheel ? showWheelOrEnd : showEndGame, 400);
  }, 1800);
}


// ============================================================
// WHEEL OF DESTINY
// ============================================================
const WHEEL_PRIZES = [
  {
    icon: '🕵️', name: 'سرقة لاعب!', color: '#a855f7',
    desc: 'تختار لاعب من الفريق الفائز وتسرق كل نقاطه الشخصية وتضيفها لفريقك!',
    needsPlayerPick: true,
    result: (t, extra) => {
      const w = t===1?2:1;
      return `سُرقت نقاط ${extra?.playerName||'اللاعب'} (${extra?.pts||0}) من ${state.teams[w].name}`;
    },
    action: (t, extra) => {
      const w = t===1?2:1;
      const pts = extra?.pts || 0;
      state.scores[w] = Math.max(0, state.scores[w] - pts);
      state.scores[t] += pts;
    }
  },

  {
    icon: '📈', name: 'زيادة 30%!', color: '#00d4aa',
    desc: 'سكور فريقك الخاسر يزيد بنسبة ٣٠٪ من إجماليه الحالي — بدون ما الخصم يتأثر!',
    result: (t) => `نقاط ${state.teams[t].name} أصبحت ${state.scores[t]}`,
    action: (t) => { state.scores[t] = Math.round(state.scores[t] * 1.3); }
  },

  {
    icon: '📉', name: 'خصم 30%!', color: '#f97316',
    desc: 'سكور الفريق الفائز ينقص بنسبة ٣٠٪ — بدون ما إنت تاخد حاجة!',
    result: (t) => { const w=t===1?2:1; return `نقاط ${state.teams[w].name} أصبحت ${state.scores[w]}`; },
    action: (t) => { const w=t===1?2:1; state.scores[w] = Math.round(state.scores[w] * 0.7); }
  },

  {
    icon: '🥷', name: 'هات 600!', color: '#6c63ff',
    desc: 'يتخصم ٦٠٠ نقطة من الفائز وتتضاف مباشرة لسكورك — سرقة ثابتة!',
    result: (t) => { const w=t===1?2:1; return `سُرق ٦٠٠ من ${state.teams[w].name} → ${state.teams[t].name}`; },
    action: (t) => { const w=t===1?2:1; const s=Math.min(600,state.scores[w]); state.scores[w]-=s; state.scores[t]+=s; }
  },

  {
    icon: '🎁', name: 'بونص +1000!', color: '#ffd700',
    desc: 'تاخد ١٠٠٠ نقطة زيادة على سكورك من غير ما الفائز يتنقص منه أي حاجة — دعم مباشر!',
    result: (t) => `${state.teams[t].name} كسب ١٠٠٠ نقطة! إجماليه ${state.scores[t]}`,
    action: (t) => { state.scores[t] += 1000; }
  },

  {
    icon: '💣', name: 'قنبلة -1000!', color: '#ef4444',
    desc: 'الفريق الفائز يتخصم منه ١٠٠٠ نقطة كاملة من غير ما إنت تاخد حاجة — ضرر مباشر!',
    result: (t) => { const w=t===1?2:1; return `انفجرت ١٠٠٠ نقطة من ${state.teams[w].name}! باقيه ${state.scores[w]}`; },
    action: (t) => { const w=t===1?2:1; state.scores[w] = Math.max(0, state.scores[w] - 1000); }
  },

  {
    icon: '🔥', name: 'الأرض المحروقة!', color: '#dc2626',
    desc: 'سكور الفريقين ينزل لصفر — اللعبة تنتهي بدون فائز! الدمار الشامل!',
    result: () => 'الأرض المحروقة — الفريقين على صفر!',
    action: () => { state.scores[1] = 0; state.scores[2] = 0; }
  },

  {
    icon: '🔀', name: 'تبديل الكباتن!', color: '#22d3ee',
    desc: 'أعلى لاعب نقاط في فريقك وأعلى لاعب في فريقهم يتبادلوا نقاطهم — الكابتن بتاعهم يشتغل معاك!',
    result: (t) => {
      const w = t===1?2:1;
      const myTop = getTopPlayer(t), theirTop = getTopPlayer(w);
      return `${myTop.name} ↔ ${theirTop.name} — تم التبديل!`;
    },
    action: (t) => {
      const w = t===1?2:1;
      const myTop = getTopPlayer(t), theirTop = getTopPlayer(w);
      if (!myTop || !theirTop) return;
      const myPts = state.playerScores[myTop.name] || 0;
      const theirPts = state.playerScores[theirTop.name] || 0;
      // Swap from team scores
      state.scores[t] = state.scores[t] - myPts + theirPts;
      state.scores[w] = state.scores[w] - theirPts + myPts;
      // Swap player scores
      state.playerScores[myTop.name] = theirPts;
      state.playerScores[theirTop.name] = myPts;
    }
  },
];

function getTopPlayer(team) {
  const players = state.teams[team].players;
  if (!players.length) return null;
  return players.reduce((best, p) => {
    const pts = state.playerScores[p] || 0;
    return pts > (state.playerScores[best] || 0) ? p : best;
  }, players[0]);
  // Return as object for consistent access
}
// Fix getTopPlayer to return object
// Override:
function getTopPlayer(team) {
  const players = state.teams[team].players;
  if (!players.length) return null;
  let best = players[0];
  players.forEach(p => { if ((state.playerScores[p]||0) > (state.playerScores[best]||0)) best = p; });
  return { name: best, pts: state.playerScores[best] || 0 };
}

let wheelState = { losingTeam: null, prizeIndex: null, question: null, spinning: false };

function drawWheel(rotationDeg) {
  const canvas = document.getElementById('wheel-canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const cx = canvas.width / 2, cy = canvas.height / 2, r = cx - 4;
  const n = WHEEL_PRIZES.length;
  const arc = (Math.PI * 2) / n;
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  WHEEL_PRIZES.forEach((p, i) => {
    const start = arc * i + (rotationDeg * Math.PI / 180);
    const end = start + arc;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.arc(cx, cy, r, start, end);
    ctx.closePath();
    ctx.fillStyle = i % 2 === 0 ? p.color + 'cc' : p.color + '88';
    ctx.fill();
    ctx.strokeStyle = 'rgba(0,0,0,.4)';
    ctx.lineWidth = 2;
    ctx.stroke();
    // Icon + text
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(start + arc / 2);
    ctx.textAlign = 'center';
    ctx.font = '20px serif';
    ctx.fillText(p.icon, r * 0.65, 6);
    ctx.font = 'bold 10px Cairo, sans-serif';
    ctx.fillStyle = '#fff';
    ctx.shadowColor = 'rgba(0,0,0,.7)';
    ctx.shadowBlur = 3;
    const words = p.name.split(' ');
    words.forEach((w, wi) => ctx.fillText(w, r * 0.38, -4 + wi * 13));
    ctx.restore();
  });
  // Center circle
  ctx.beginPath();
  ctx.arc(cx, cy, 22, 0, Math.PI * 2);
  ctx.fillStyle = '#0a0a0f';
  ctx.fill();
  ctx.strokeStyle = 'rgba(245,158,11,.6)';
  ctx.lineWidth = 3;
  ctx.stroke();
  ctx.fillStyle = '#ffd700';
  ctx.font = 'bold 14px serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText('🎡', cx, cy);
}

async function startWheelOfDestiny(losingTeam) {
  state.wheelDone = true;
  wheelState.losingTeam = losingTeam;
  wheelState.prizeIndex = null;
  wheelState.spinning = false;

  const ov = document.getElementById('wheel-overlay');
  document.getElementById('wheel-subtitle').textContent =
    `${state.teams[losingTeam].name} — الفريق الخاسر — لف العجلة!`;

  // Reset phase 1
  document.getElementById('wheel-phase-prize').style.display = 'flex';
  document.getElementById('wheel-phase-prize').style.flexDirection = 'column';
  document.getElementById('wheel-phase-prize').style.alignItems = 'center';
  document.getElementById('wheel-phase-prize').style.gap = '14px';
  document.getElementById('wheel-phase-cat').style.display = 'none';
  document.getElementById('wheel-prize-reveal').classList.remove('shown');
  document.getElementById('wheel-question-box').classList.remove('shown');
  document.getElementById('wheel-answer-box').classList.remove('shown');
  document.getElementById('wheel-judge-row').style.display = 'none';
  document.getElementById('wheel-actions-spin').style.display = 'flex';
  document.getElementById('wheel-actions-cat').style.display = 'none';
  document.getElementById('cat-wheel-result').style.display = 'none';

  drawWheel(0);
  ov.classList.add('active');
  SFX.play('fanfare');
  flashScreen('#f59e0b');
  spawnParticles(window.innerWidth/2, window.innerHeight/2, '#f59e0b', 40);
}

function spinWheel() {
  if (wheelState.spinning) return;
  wheelState.spinning = true;
  document.getElementById('wheel-actions-spin').style.display = 'none';

  const n = WHEEL_PRIZES.length;
  const prizeIdx = Math.floor(Math.random() * n);
  wheelState.prizeIndex = prizeIdx;

  const arc = 360 / n;
  // Target rotation: spin 5+ full rounds then land on prize
  // Prize center is at prizeIdx * arc + arc/2 from start
  const extraSpins = (5 + Math.floor(Math.random() * 3)) * 360;
  // We want pointer (top = 270deg from canvas 0) to land on prize center
  const prizeCenter = prizeIdx * arc + arc / 2;
  const targetDeg = extraSpins + (360 - prizeCenter + 270) % 360;

  const canvas = document.getElementById('wheel-canvas');
  const duration = 4000;
  const start = performance.now();
  let lastDeg = 0;

  const animate = (now) => {
    const elapsed = now - start;
    const progress = Math.min(elapsed / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    const deg = eased * targetDeg;
    lastDeg = deg;
    drawWheel(deg);
    if (progress < 1) {
      requestAnimationFrame(animate);
    } else {
      SFX.play('score');
      showWheelPrize(prizeIdx);
    }
  };
  SFX.play('double');
  requestAnimationFrame(animate);
}

async function showWheelPrize(prizeIdx) {
  const prize = WHEEL_PRIZES[prizeIdx];
  const reveal = document.getElementById('wheel-prize-reveal');
  reveal.style.borderColor = prize.color;
  document.getElementById('wheel-prize-icon').textContent = prize.icon;
  document.getElementById('wheel-prize-name').textContent = prize.name;
  document.getElementById('wheel-prize-name').style.color = prize.color;
  document.getElementById('wheel-prize-desc').textContent = prize.desc;
  reveal.classList.add('shown');
  flashScreen(prize.color);
  spawnParticles(window.innerWidth/2, window.innerHeight/2, prize.color, 35);
  SFX.play('fanfare');

  // After 1.5s show the category wheel button
  setTimeout(() => {
    document.getElementById('wheel-actions-cat').style.display = 'flex';
    document.getElementById('wheel-subtitle').textContent = 'دلوقتي لف عجلة الكاتيجوري!';
  }, 1500);
}

function drawCatWheel(rotationDeg) {
  const canvas = document.getElementById('cat-wheel-canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const cx = canvas.width/2, cy = canvas.height/2, r = cx - 4;
  // استبعاد كاتيجوري التشكيلات والخريطة وترتيب الأهداف من العجلة
  const cats = state.selectedCategories.filter((c, i) =>
    !state.gameData[i]?.questions?.some(q => q.type === 'lineup' || q.type === 'globe' || q.type === 'goal_sort' || q.type === 'jersey_number' || q.type === 'diagnosis_clues' || q.type === 'tiki')
  );
  const n = cats.length;
  const arc = (Math.PI * 2) / n;
  const catColors = ['#6c63ff','#00d4aa','#ffd700','#ff6b9d','#4f8ef7','#8b5cf6'];
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  cats.forEach((cat, i) => {
    const start = arc * i + (rotationDeg * Math.PI / 180);
    const end = start + arc;
    ctx.beginPath(); ctx.moveTo(cx, cy);
    ctx.arc(cx, cy, r, start, end);
    ctx.closePath();
    ctx.fillStyle = i % 2 === 0 ? catColors[i % catColors.length] + 'cc' : catColors[i % catColors.length] + '77';
    ctx.fill();
    ctx.strokeStyle = 'rgba(0,0,0,.4)'; ctx.lineWidth = 2; ctx.stroke();
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(start + arc / 2);
    ctx.textAlign = 'center';
    ctx.font = 'bold 11px Cairo, sans-serif';
    ctx.fillStyle = '#fff';
    ctx.shadowColor = 'rgba(0,0,0,.8)'; ctx.shadowBlur = 4;
    // Wrap long category names
    const maxW = r * 0.65;
    const name = cat.name || cat.category || '';
    const words = name.split(' ');
    let lines = [], line = '';
    words.forEach(w => {
      const test = line ? line + ' ' + w : w;
      if (ctx.measureText(test).width > maxW && line) { lines.push(line); line = w; }
      else line = test;
    });
    if (line) lines.push(line);
    lines.forEach((l, li) => ctx.fillText(l, r * 0.5, (li - (lines.length-1)/2) * 13));
    ctx.restore();
  });
  // Center
  ctx.beginPath(); ctx.arc(cx, cy, 22, 0, Math.PI * 2);
  ctx.fillStyle = '#0a0a0f'; ctx.fill();
  ctx.strokeStyle = 'rgba(108,99,255,.6)'; ctx.lineWidth = 3; ctx.stroke();
  ctx.fillStyle = '#6c63ff'; ctx.font = 'bold 14px serif';
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText('🎯', cx, cy);
}

function spinCatWheel() {
  // Switch to cat wheel phase
  document.getElementById('wheel-phase-prize').style.display = 'none';
  document.getElementById('wheel-actions-cat').style.display = 'none';
  const catPhase = document.getElementById('wheel-phase-cat');
  catPhase.style.display = 'flex';
  document.getElementById('cat-wheel-result').style.display = 'none';
  document.getElementById('wheel-subtitle').textContent = 'جاري اختيار الكاتيجوري...';

  drawCatWheel(0);
  SFX.play('start');

  // استبعاد كاتيجوري التشكيلات والخريطة وترتيب الأهداف من العجلة
  const eligibleIndices = state.selectedCategories
    .map((c, i) => i)
    .filter(i => !state.gameData[i]?.questions?.some(q => q.type === 'lineup' || q.type === 'globe' || q.type === 'goal_sort' || q.type === 'jersey_number' || q.type === 'diagnosis_clues' || q.type === 'tiki'));
  const n = eligibleIndices.length || state.selectedCategories.length;
  const randomPick = Math.floor(Math.random() * n);
  const catIdx = eligibleIndices[randomPick] ?? randomPick;
  const arc = 360 / n;
  const extraSpins = (5 + Math.floor(Math.random() * 3)) * 360;
  const catCenter = catIdx * arc + arc / 2;
  const targetDeg = extraSpins + (360 - catCenter + 270) % 360;

  const duration = 4000;
  const start = performance.now();

  const animate = (now) => {
    const elapsed = now - start;
    const progress = Math.min(elapsed / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    drawCatWheel(eased * targetDeg);
    if (progress < 1) {
      requestAnimationFrame(animate);
    } else {
      SFX.play('score');
      onCatChosen(catIdx);
    }
  };
  SFX.play('double');
  requestAnimationFrame(animate);
}

async function onCatChosen(catIdx) {
  const chosenCat = state.selectedCategories[catIdx];
  const catName = chosenCat?.name || chosenCat?.category || '';

  document.getElementById('cat-wheel-name').textContent = catName;
  document.getElementById('cat-wheel-result').style.display = 'block';
  document.getElementById('wheel-subtitle').textContent = `الكاتيجوري: ${catName}`;

  flashScreen('#6c63ff');
  spawnParticles(window.innerWidth/2, window.innerHeight/2, '#6c63ff', 30);
  SFX.play('fanfare');

  // Fetch a 600pt question from this specific category
  const inGameIndices = {};
  state.gameData.forEach((cat, ci) => {
    const fk = state.selectedCategories[ci]?.file;
    if (fk) inGameIndices[fk] = cat.questions.map(q => q.index).filter(i => i !== undefined);
  });

  let qData = null;
  try {
    let res = await fetch('/api/final-wager-question', {
      method:'POST',
      headers:{'Content-Type':'application/json','Authorization':authData.token},
      body: JSON.stringify({ played_categories: [chosenCat], in_game_indices: inGameIndices })
    });
    if (res.status === 401) {
      const saved = localStorage.getItem('hq_auth');
      if (saved) { const p = JSON.parse(saved); if (p.token !== authData.token) { authData = p; res = await fetch('/api/final-wager-question',{method:'POST',headers:{'Content-Type':'application/json','Authorization':authData.token},body:JSON.stringify({played_categories:[chosenCat],in_game_indices:inGameIndices})}); } }
    }
    if (res.status !== 401) qData = await res.json();
  } catch(e) {}

  setTimeout(() => {
    if (!qData || qData.error) {
      showToast('مفيش سؤال متاح في الكاتيجوري دي — الجائزة تُنفَّذ مجاناً!','#f59e0b');
      wheelJudge(true);
      return;
    }
    wheelState.question = qData.question;
    renderQuestionContent(qData.question, catName, {
      text: 'wheel-q-text', image: 'wheel-q-image', board: 'wheel-q-board',
      answerText: 'wheel-answer-text', answerImage: 'wheel-answer-image', catLabel: 'wheel-q-cat-label',
      futCard: 'wheel-fut-card', fplCard: 'wheel-fpl-card'
    });
    // Reset timer
    clearInterval(wheelTimerInterval);
    document.getElementById('wheel-timer-num').textContent = '60';
    document.getElementById('wheel-timer-num').style.color = '';
    document.getElementById('wheel-timer-label').textContent = 'اضغط "بدأ الوقت" للبدء';
    document.getElementById('wheel-start-timer-btn').disabled = false;
    setWheelTimerRing(60, 60);
    document.getElementById('wheel-question-box').classList.add('shown');
  }, 1800);
}

let wheelTimerInterval = null;

// ============================================================
// SHARED QUESTION CONTENT RENDERER (wheel + wager)
// ============================================================
function renderQuestionContent(q, catName, ids) {
  // ids: { text, image, board, answerText, answerImage, catLabel, futCard, fplCard }
  const imgEl      = document.getElementById(ids.image);
  const boardEl    = document.getElementById(ids.board);
  const textEl     = document.getElementById(ids.text);
  const ansTextEl  = document.getElementById(ids.answerText);
  const ansImgEl   = ids.answerImage ? document.getElementById(ids.answerImage) : null;
  const catLabelEl = ids.catLabel   ? document.getElementById(ids.catLabel)    : null;
  const futCardEl  = ids.futCard    ? document.getElementById(ids.futCard)     : null;
  const fplCardEl  = ids.fplCard    ? document.getElementById(ids.fplCard)     : null;

  if (catLabelEl) catLabelEl.textContent = `📂 ${catName}`;
  textEl.textContent = q.q || q.question || '';

  // Hide all special containers first
  if (imgEl)     { imgEl.style.display = 'none'; imgEl.src = ''; }
  if (boardEl)   boardEl.style.display = 'none';
  if (futCardEl) futCardEl.style.display = 'none';
  if (fplCardEl) fplCardEl.style.display = 'none';

  // ── الألتيميت تيم (FUT) ──────────────────────────────────
  if (q.fut_stats && futCardEl) {
    const fs = q.fut_stats;
    let clubDisplay = '';
    if (fs.IsIcon || fs.Logo === 'ICON') {
      clubDisplay = `<div style="font-size:28px;filter:drop-shadow(0 2px 4px rgba(0,0,0,0.4));margin-bottom:3px;">👑</div><div style="font-size:9px;font-weight:900;letter-spacing:2px;color:#fff;background:#222;padding:2px 5px;border-radius:4px;">ICON</div>`;
    } else if (fs.Logo && fs.Logo.trim() !== '') {
      clubDisplay = `<img src="${fs.Logo}" alt="${fs.Club}" style="width:36px;height:36px;object-fit:contain;filter:drop-shadow(0 2px 3px rgba(0,0,0,0.3));">`;
    } else {
      clubDisplay = `<div style="font-size:10px;font-weight:900;text-align:center;word-wrap:break-word;max-width:55px;">${fs.Club||''}</div>`;
    }
    const statsLeft  = fs.Position === 'GK'
      ? `<div style="display:flex;gap:6px;font-size:16px;font-weight:800;"><span style="width:22px;text-align:right;">${fs.DIV??'—'}</span><span style="font-weight:400;font-size:13px;">DIV</span></div><div style="display:flex;gap:6px;font-size:16px;font-weight:800;"><span style="width:22px;text-align:right;">${fs.HAN??'—'}</span><span style="font-weight:400;font-size:13px;">HAN</span></div><div style="display:flex;gap:6px;font-size:16px;font-weight:800;"><span style="width:22px;text-align:right;">${fs.KIC??'—'}</span><span style="font-weight:400;font-size:13px;">KIC</span></div>`
      : `<div style="display:flex;gap:6px;font-size:16px;font-weight:800;"><span style="width:22px;text-align:right;">${fs.PAC}</span><span style="font-weight:400;font-size:13px;">PAC</span></div><div style="display:flex;gap:6px;font-size:16px;font-weight:800;"><span style="width:22px;text-align:right;">${fs.SHO}</span><span style="font-weight:400;font-size:13px;">SHO</span></div><div style="display:flex;gap:6px;font-size:16px;font-weight:800;"><span style="width:22px;text-align:right;">${fs.PAS}</span><span style="font-weight:400;font-size:13px;">PAS</span></div>`;
    const statsRight = fs.Position === 'GK'
      ? `<div style="display:flex;gap:6px;font-size:16px;font-weight:800;"><span style="width:22px;text-align:right;">${fs.REF??'—'}</span><span style="font-weight:400;font-size:13px;">REF</span></div><div style="display:flex;gap:6px;font-size:16px;font-weight:800;"><span style="width:22px;text-align:right;">${fs.SPD??'—'}</span><span style="font-weight:400;font-size:13px;">SPD</span></div><div style="display:flex;gap:6px;font-size:16px;font-weight:800;"><span style="width:22px;text-align:right;">${fs.POS??'—'}</span><span style="font-weight:400;font-size:13px;">POS</span></div>`
      : `<div style="display:flex;gap:6px;font-size:16px;font-weight:800;"><span style="width:22px;text-align:right;">${fs.DRI}</span><span style="font-weight:400;font-size:13px;">DRI</span></div><div style="display:flex;gap:6px;font-size:16px;font-weight:800;"><span style="width:22px;text-align:right;">${fs.DEF}</span><span style="font-weight:400;font-size:13px;">DEF</span></div><div style="display:flex;gap:6px;font-size:16px;font-weight:800;"><span style="width:22px;text-align:right;">${fs.PHY}</span><span style="font-weight:400;font-size:13px;">PHY</span></div>`;
    futCardEl.innerHTML = `
      <div class="fut-card" style="width:240px;height:auto;background:linear-gradient(135deg,#f9d976 0%,#e9b646 30%,#fff2a8 50%,#e9b646 70%,#f9d976 100%);border:2px solid #fff;border-radius:12px;padding:13px 18px;margin:12px auto 0;color:#3e2804;box-shadow:0 12px 30px rgba(0,0,0,0.4),inset 0 0 12px rgba(255,255,255,0.6);font-family:Arial,sans-serif;text-transform:uppercase;direction:ltr;display:flex;flex-direction:column;">
        <div style="text-align:center;font-size:16px;font-weight:900;letter-spacing:2px;border-bottom:2px solid rgba(62,40,4,0.2);padding-bottom:6px;margin-bottom:12px;">${fs.Version||''}</div>
        <div style="display:flex;flex:1;margin-bottom:12px;align-items:center;">
          <div style="display:flex;flex-direction:column;align-items:center;width:55px;">
            <div style="font-size:40px;font-weight:900;line-height:0.9;">${fs.OVR}</div>
            <div style="font-size:14px;font-weight:700;margin-top:4px;margin-bottom:6px;">${fs.Position}</div>
            ${clubDisplay}
            <div style="margin-top:6px;font-size:11px;font-weight:900;text-align:center;line-height:1.3;">
              <div>${fs.SM||'?'}★ SM</div><div>${fs.WF||'?'}★ WF</div>
            </div>
          </div>
          <div style="flex:1;display:flex;justify-content:center;align-items:center;position:relative;height:110px;">
            <div id="rqc-fut-qmark-${ids.futCard}" style="font-size:70px;font-weight:900;opacity:0.4;color:#3e2804;position:absolute;">?</div>
            <img id="rqc-fut-face-${ids.futCard}" src="${fs.PlayerFace||''}" referrerpolicy="no-referrer" style="display:none;max-width:100%;max-height:110px;object-fit:contain;filter:drop-shadow(0 4px 6px rgba(0,0,0,0.4));position:absolute;z-index:2;">
          </div>
        </div>
        <div style="border-top:2px solid rgba(62,40,4,0.2);padding-top:10px;">
          <div style="display:flex;justify-content:space-between;padding:0 8px;">
            <div style="display:flex;flex-direction:column;gap:4px;">${statsLeft}</div>
            <div style="display:flex;flex-direction:column;gap:4px;">${statsRight}</div>
          </div>
        </div>
      </div>`;
    futCardEl.style.display = 'block';
    // reveal player face on answer reveal — store IDs
    futCardEl._qmarkId = `rqc-fut-qmark-${ids.futCard}`;
    futCardEl._faceId  = `rqc-fut-face-${ids.futCard}`;

  // ── الفانتازي (FPL) ─────────────────────────────────────
  } else if (q.stats && fplCardEl) {
    const excludedKeys = ['Season','الموسم','Position','المركز','Total Points','إجمالي النقاط','Logo'];
    let statsHtml = '';
    for (const [key, value] of Object.entries(q.stats)) {
      if (!excludedKeys.includes(key) && value !== 'N/A' && value !== '') {
        statsHtml += `<div class="fpl-stat-box"><div class="fpl-stat-val">${value}</div><div class="fpl-stat-lbl">${key}</div></div>`;
      }
    }
    fplCardEl.innerHTML = `
      <div class="fpl-card">
        <div class="fpl-header">
          <span class="fpl-season">${q.stats['Season']||q.stats['الموسم']||'Unknown'}</span>
          <span class="fpl-pos">${q.stats['Position']||q.stats['المركز']||'PLY'}</span>
        </div>
        <div class="fpl-total-pts">
          <div class="fpl-pts-val">${q.stats['Total Points']||q.stats['إجمالي النقاط']||0}</div>
          <div class="fpl-pts-lbl">Total Points</div>
        </div>
        <div class="fpl-stats-grid">${statsHtml}</div>
      </div>`;
    fplCardEl.style.display = 'block';

  // ── شطرنج ───────────────────────────────────────────────
  } else if (catName === 'ألغاز شطرنج' && q.image && q.image.includes('fen=')) {
    if (boardEl) {
      boardEl.style.display = 'block';
      const urlParams = new URLSearchParams(q.image.split('?')[1]);
      const fen = urlParams.get('fen');
      const colorChar = urlParams.get('color') === 'black' ? 'b' : 'w';
      renderChessInto(boardEl, fen, q.a, colorChar);
    }

  // ── صورة عادية ──────────────────────────────────────────
  } else {
    const qImgUrl = q.zoomed_image_path || q.image;
    if (imgEl && qImgUrl) {
      imgEl.src = qImgUrl.startsWith('http') ? qImgUrl : '/' + qImgUrl;
      imgEl.style.display = 'block';
    }
  }

  // Answer text
  if (ansTextEl) ansTextEl.textContent = q.a || q.answer || '';

  // Answer image
  const origImgUrl = q.original_image_path || q.original_image;
  if (ansImgEl) {
    if (origImgUrl) {
      ansImgEl.src = origImgUrl.startsWith('http') ? origImgUrl : '/' + origImgUrl;
      ansImgEl.style.display = 'block';
    } else {
      ansImgEl.style.display = 'none';
      ansImgEl.src = '';
    }
  }
}

// Helper: reveal player face inside renderQuestionContent cards (called on answer reveal)
function rqcRevealFace(ids) {
  if (!ids.futCard) return;
  const el = document.getElementById(ids.futCard);
  if (!el) return;
  const qmarkId = el._qmarkId, faceId = el._faceId;
  if (qmarkId) { const q = document.getElementById(qmarkId); if (q) q.style.display = 'none'; }
  if (faceId)  { const f = document.getElementById(faceId);  if (f) f.style.display = 'block'; }
}

function renderChessInto(boardEl, fen, correctAns, turnChar) {
  boardEl.innerHTML = '';
  setTimeout(() => {
    const gameInst = new Chess(fen);
    const color = turnChar === 'b' ? 'black' : 'white';
    const dests = new Map();
    gameInst.SQUARES.forEach(s => {
      const ms = gameInst.moves({square: s, verbose: true});
      if (ms.length) dests.set(s, ms.map(m => m.to));
    });
    import('https://cdn.jsdelivr.net/npm/chessground@8.3.1/+esm').then(module => {
      module.Chessground(boardEl, {
        fen, orientation: color, turnColor: color,
        movable: { color, free: false, dests, showDests: true },
        drawable: { enabled: true, visible: true }
      });
    }).catch(()=>{});
  }, 300);
}

function wheelStartTimer() {
  clearInterval(wheelTimerInterval);
  document.getElementById('wheel-start-timer-btn').disabled = true;
  let t = 60;
  document.getElementById('wheel-timer-num').textContent = t;
  document.getElementById('wheel-timer-num').style.color = '';
  document.getElementById('wheel-timer-label').textContent = `دور ${state.teams[wheelState.losingTeam]?.name || ''}`;
  setWheelTimerRing(60, 60);
  SFX.play('start');

  wheelTimerInterval = setInterval(() => {
    t--;
    document.getElementById('wheel-timer-num').textContent = t;
    setWheelTimerRing(t, 60);
    if (t <= 10 && t > 0) {
      SFX.play('tick');
      document.getElementById('wheel-timer-num').style.color = '#ef4444';
      const row = document.getElementById('wheel-timer-row');
      row.classList.remove('timer-warning-anim'); void row.offsetWidth;
      row.classList.add('timer-warning-anim');
    }
    if (t <= 0) {
      clearInterval(wheelTimerInterval);
      document.getElementById('wheel-timer-label').textContent = 'انتهى الوقت!';
      SFX.play('timeout');
    }
  }, 1000);
}

function setWheelTimerRing(t, total) {
  const ring = document.getElementById('wheel-timer-ring');
  if (!ring) return;
  ring.style.strokeDashoffset = 188 - (t / total) * 188;
  ring.style.stroke = t <= 10 ? '#ef4444' : t <= 20 ? '#f59e0b' : '#f59e0b';
}

function wheelRevealAnswer() {
  clearInterval(wheelTimerInterval);
  document.getElementById('wheel-answer-box').classList.add('shown');
  document.getElementById('wheel-judge-row').style.display = 'grid';
  const futFace = document.getElementById('fut-player-face');
  const futMark = document.getElementById('fut-question-mark');
  if (futFace && futMark) { futFace.style.display = 'block'; futMark.style.display = 'none'; }
  // Reveal fut face (wheel card)
  rqcRevealFace({ futCard: 'wheel-fut-card' });
}

function wheelJudge(correct) {
  const ov = document.getElementById('wheel-overlay');
  const prize = WHEEL_PRIZES[wheelState.prizeIndex];
  const losingTeam = wheelState.losingTeam;

  if (correct) {
    // If prize needs player selection first, show picker before applying
    if (prize.needsPlayerPick) {
      document.getElementById('wheel-question-box').classList.remove('shown');
      document.getElementById('wheel-prize-reveal').classList.remove('shown');
      showWheelPlayerPick(losingTeam);
      return;
    }
    applyWheelPrize(losingTeam, null);
  } else {
    SFX.play('nobody');
    flashScreen('var(--card-red)');
    spawnParticles(window.innerWidth/2, window.innerHeight/2, '#ef4444', 20);
    showToast('❌ إجابة غلط — الجائزة انلغت!', 'var(--card-red)');
    setTimeout(() => {
      ov.classList.remove('active');
      ov.querySelectorAll('div[style*="modal-in"]').forEach(el=>el.remove());
      saveGameState();
      setTimeout(showEndGame, 400);
    }, 2000);
  }
}

function showWheelPlayerPick(losingTeam) {
  const winningTeam = losingTeam === 1 ? 2 : 1;
  const list = document.getElementById('wheel-player-list');
  list.innerHTML = '';
  state.teams[winningTeam].players.forEach(p => {
    const pts = state.playerScores[p] || 0;
    const btn = document.createElement('button');
    btn.className = 'wheel-player-btn';
    btn.innerHTML = `<strong>${p}</strong> — ${pts} نقطة`;
    btn.onclick = () => {
      document.getElementById('wheel-player-pick').classList.remove('shown');
      applyWheelPrize(losingTeam, { playerName: p, pts });
    };
    list.appendChild(btn);
  });
  document.getElementById('wheel-player-pick').classList.add('shown');
}

function applyWheelPrize(losingTeam, extra) {
  clearInterval(wheelTimerInterval);
  const ov = document.getElementById('wheel-overlay');
  const prize = WHEEL_PRIZES[wheelState.prizeIndex];
  const before1 = state.scores[1], before2 = state.scores[2];

  prize.action(losingTeam, extra);

  document.getElementById('score-team1').textContent = state.scores[1];
  document.getElementById('score-team2').textContent = state.scores[2];
  animateScoreEl(1); animateScoreEl(2);

  const resultText = prize.result(losingTeam, extra);
  const resultDiv = document.createElement('div');
  resultDiv.style.cssText = `text-align:center;padding:18px;background:var(--surface);border:2px solid ${prize.color};border-radius:18px;max-width:400px;width:100%;animation:modal-in .4s cubic-bezier(.34,1.56,.64,1);`;
  resultDiv.innerHTML = `
    <div style="font-size:36px;margin-bottom:8px;">${prize.icon}</div>
    <div style="font-size:20px;font-weight:900;color:${prize.color};margin-bottom:8px;">تم التنفيذ!</div>
    <div style="color:var(--text-dim);font-size:13px;margin-bottom:14px;">${resultText}</div>
    <div style="display:flex;justify-content:space-around;gap:12px;margin-bottom:10px;">
      <div style="text-align:center;">
        <div style="font-size:11px;color:var(--team1);font-weight:700;">${state.teams[1].name}</div>
        <div style="font-size:11px;color:var(--text-dim);">${before1} → </div>
        <div style="font-size:28px;font-weight:900;color:var(--team1);">${state.scores[1]}</div>
      </div>
      <div style="font-size:24px;color:var(--border);align-self:center;">VS</div>
      <div style="text-align:center;">
        <div style="font-size:11px;color:var(--team2);font-weight:700;">${state.teams[2].name}</div>
        <div style="font-size:11px;color:var(--text-dim);">${before2} → </div>
        <div style="font-size:28px;font-weight:900;color:var(--team2);">${state.scores[2]}</div>
      </div>
    </div>
  `;
  ov.appendChild(resultDiv);
  document.getElementById('wheel-question-box').classList.remove('shown');
  document.getElementById('wheel-prize-reveal').classList.remove('shown');

  flashScreen(prize.color);
  spawnParticles(window.innerWidth/2, window.innerHeight/2, prize.color, 50);
  SFX.play('fanfare');

  setTimeout(() => {
    ov.classList.remove('active');
    ov.querySelectorAll('div[style*="modal-in"]').forEach(el=>el.remove());
    saveGameState();
    setTimeout(showEndGame, 400);
  }, 2800);
}


function applyFogToBoard() {
  // Rebuild board in fog mode — one neutral button per category
  buildGameBoard(true);
  if (!document.getElementById('fog-board-banner')) {
    const banner = document.createElement('div');
    banner.id = 'fog-board-banner';
    banner.className = 'fog-banner';
    banner.textContent = '🌫️ الضبابية مفعّلة — الخصم يختار الكاتيجوري فقط!';
    document.getElementById('game-page').appendChild(banner);
  }
}

function clearFogFromBoard() {
  document.getElementById('fog-board-banner')?.remove();
  // Rebuild board in normal mode and re-mark done questions
  buildGameBoard(false);
  state.gameData.forEach((cat, ci) => {
    cat.questions.forEach((q, qi) => {
      if (q.isDone) {
        const btn = document.getElementById(`qbtn-${ci}-${qi}`);
        if (btn) {
          const key = `${ci}-${qi}`;
          const qa = state.questionAnswers[key];
          if (qa && qa.team > 0 && qa.playerName) markBtnAnswered(btn, qa.team, qa.playerName);
          else markBtnNobody(btn);
        }
      }
    });
  });
}


// ============================================================
// GUIDE PAGE
// ============================================================
const GUIDE_DATA = [
  {
    icon:'🕳️', name:'الحفرة', color:'#8b5cf6', timing:'في دورك — قبل ما تبدأ وقتك',
    desc:'لو أجبت صح → تاخد نقاطك <strong>وتُخصم نفس النقاط من الخصم</strong> كمان. لو أجبت غلط → ما فيش خسارة ولا عقوبة عليك.',
    risk:'لا تعمل مع التشكيلات والجلوب وترتيب الأحداث والكلو',
    riskColor:'rgba(139,92,246,.2)'
  },
  {
    icon:'💬', name:'إجابة مرتين', color:'#00d4aa', timing:'في دورك — قبل ما تبدأ وقتك',
    desc:'لو أجبت غلط في المرة الأولى، الوقت بيكمل وتاخد فرصة تانية. لو الثانية صح → تاخد النقاط عادي. لو الثانية غلط → ما حدش أجاب.',
    risk:'لا تعمل مع التشكيلات والجلوب وترتيب الأحداث والكلو',
    riskColor:'rgba(0,212,170,.2)'
  },
  {
    icon:'🟨', name:'كارت أصفر', color:'#f59e0b', timing:'في دور الخصم — قبل ما يبدأ وقته',
    desc:'لو أجاب صح → ياخد <strong>نص النقاط بس</strong>. لو أجاب غلط → تُخصم منه <strong>نص نقاط السؤال</strong> إضافي. بيتفعّل قبل ما الخصم يضغط ابدأ الوقت.',
    risk:'مش بيشتغل لو عنده درع 🛡️ — وبينحرق منك حتى لو صدّه',
    riskColor:'rgba(245,158,11,.2)'
  },
  {
    icon:'🟥', name:'كارت أحمر', color:'#ef4444', timing:'في دور الخصم — بعد ما يجاوب صح',
    desc:'يلغي نقاط السؤال كلها — الخصم <strong>لا يأخذ أي شيء</strong> رغم الإجابة الصحيحة. بيتفعّل بعد ما تتأكد إن إجابته صح وقبل ما المدير يضغط تأكيد.',
    risk:'مش بيشتغل لو عنده درع 🛡️ — وبينحرق منك حتى لو صدّه',
    riskColor:'rgba(239,68,68,.2)'
  },
  {
    icon:'🤐', name:'الكاتم', color:'#a855f7', timing:'في دور الخصم — قبل ما يبدأ وقته',
    desc:'بتختار لاعب معين من الفريق الخصم. لو اللاعب ده أجاب صح، <strong>اسمه مش هيظهر في قائمة الإجابة</strong> وفريقه مش هياخد النقاط بسببه.',
    risk:'مش بيشتغل لو عنده درع 🛡️ — ضرب نجم الخصم قبل ما يلعب',
    riskColor:'rgba(168,85,247,.2)'
  },
  {
    icon:'👉', name:'الديكتاتور', color:'#f97316', timing:'في دور الخصم — قبل ما يختار السؤال',
    desc:'<strong>أنت اللي تختار السؤال</strong> للخصم من البورد بدل منهم. بيظهرلك البورد وتختار أي سؤال تحب. استخدمه عشان تدفعهم لكاتيجوري ضعفهم أو سؤال صعب.',
    risk:'مش بيشتغل لو عنده درع 🛡️ — ولا يشتغل مع التشكيلات',
    riskColor:'rgba(249,115,22,.2)'
  },
  {
    icon:'🛡️', name:'الدرع', color:'#22d3ee', timing:'رد فعل تلقائي — لما الخصم يهاجمك',
    desc:'<strong>مش بيتفعّل يدوياً.</strong> لما الخصم يستخدم عليك أي خاصية هجومية، هتجيلك رسالة تنبيه فيها عداد ١٠ ثواني. لو ضغطت "تفعيل الدرع"، الدرع بيصدّ الخاصية والخاصيتين بتنحرقوا معاً بدون فايدة لأي حد.',
    risk:'لازم ترد في الـ١٠ ثواني — لو فاتك التنبيه، الهجوم بينفذ',
    riskColor:'rgba(34,211,238,.2)'
  },
  {
    icon:'💣', name:'القنبلة', color:'#ef4444', timing:'في دورك — قبل ما تبدأ وقتك',
    desc:'لو أجبت صح → <strong>ضعف النقاط</strong>. لو أجبت غلط → <strong>تُخصم منك ضعف نقاط السؤال</strong>! ريسك مرتفع جداً — بس لو واثق من إجابتك، المكسب كبير.',
    risk:'لا تعمل مع التشكيلات والجلوب وترتيب الأحداث والكلو',
    riskColor:'rgba(239,68,68,.2)'
  },
  {
    icon:'⚡', name:'الدور الإضافي', color:'#fbbf24', timing:'في دورك — قبل ما تبدأ وقتك',
    desc:'لو أجبت صح → تاخد النقاط + <strong>دور إضافي مجاني</strong> فوراً. لو أجبت غلط → الدور يعدّي للخصم عادي بدون عقوبة.',
    risk:'لا تعمل مع التشكيلات والجلوب وترتيب الأحداث والكلو',
    riskColor:'rgba(251,191,36,.2)'
  },
  {
    icon:'⏳', name:'العد التنازلي القاتل', color:'#dc2626', timing:'في دور الخصم — قبل ما يبدأ وقته',
    desc:'بيضاف عداد على سؤال الخصم — <strong>كل ثانية تعدّي بتقلّل النقاط</strong> بنسبة ١.٦٦٪. لو أجاب في الثانية الأولى = نقاط كاملة. في الثانية الأخيرة = صفر نقطة.',
    risk:'مش بيشتغل لو عنده درع 🛡️ — يضرّ المتأخرين في الإجابة أكتر',
    riskColor:'rgba(220,38,38,.2)'
  },
  {
    icon:'🌫️', name:'ضبابية السؤال', color:'#64748b', timing:'في دور الخصم — قبل ما يختار',
    desc:'<strong>بتخفي قيم النقاط</strong> من على البورد للخصم — مش هيعرف بيختار ٢٠٠ ولا ٦٠٠. كمان بتخلط ترتيب الأسئلة. الخصم بيختار الكاتيجوري بس من غير ما يعرف النقاط.',
    risk:'مش بيشتغل لو عنده درع 🛡️ — تأثير نفسي يزيد الأخطاء',
    riskColor:'rgba(100,116,139,.2)'
  },
  {
    icon:'💸', name:'الرهان الأخير', color:'#ec4899', timing:'بعد انتهاء البورد — قبل النتيجة النهائية',
    desc:'جولة خاصة بسؤال ٦٠٠. <strong>كل فريق يراهن سراً</strong> من ١ لـ ١٠٠٠ نقطة. الفريقان بيجاوبوا على نفس السؤال. من أجاب صح ياخد رهانه، من غلط يخسره. ممكن يقلب النتيجة كلياً.',
    risk:'بتتفعّل حتى لو ما فيش رهان عند الخصم — درامية عالية',
    riskColor:'rgba(236,72,153,.2)'
  },
  {
    icon:'🎡', name:'عجلة المصير', color:'#f59e0b', timing:'بعد انتهاء البورد — للفريق الخاسر فقط',
    desc:'الفريق الخاسر بيلف العجلة وفيها ٨ جوائز: 🕵️ سرقة لاعب | 📈 زيادة ٣٠٪ | 📉 خصم ٣٠٪ من الفائز | 🥷 سؤال ٦٠٠ مخفي | 🎁 بونص +١٠٠٠ | 💣 خصم -١٠٠٠ من الفائز | 🔥 الأرض المحروقة | 🔀 تبديل الكباتن. <strong>لازم تجيب سؤال ٦٠٠ صح</strong> عشان الجائزة تتنفّذ.',
    risk:'الخاسر بس اللي يلعبها — فرصة أخيرة لقلب اللعبة',
    riskColor:'rgba(245,158,11,.2)'
  },
];

let _guidePrevPage = 'categories';

function openGuide() {
  _guidePrevPage = document.querySelector('.page.active')?.id?.replace('-page','') || 'categories';
  const container = document.getElementById('guide-cards-container');
  container.innerHTML = '';
  GUIDE_DATA.forEach(p => {
    const card = document.createElement('div');
    card.className = 'guide-card';
    card.style.borderTopColor = p.color;
    card.innerHTML = `
      <div class="guide-card-header">
        <span class="guide-card-icon">${p.icon}</span>
        <span class="guide-card-name" style="color:${p.color}">${p.name}</span>
      </div>
      <div class="guide-card-timing">⏰ ${p.timing}</div>
      <div class="guide-card-desc">${p.desc}</div>
      <div class="guide-card-risk" style="background:${p.riskColor};color:${p.color}">⚠️ ${p.risk}</div>
    `;
    container.appendChild(card);
  });
  showPage('guide');
}

function closeGuide() { showPage(_guidePrevPage); }

// ============================================================
// REACTIVE SHIELD LOGIC (COUNTER-SPELL)
// ============================================================
let shieldTimerInt = null;
let shieldPendingData = null;

function triggerShieldPrompt(defendingTeam, attackingTeam, powerType, extraData = null) {
  shieldPendingData = { defendingTeam, attackingTeam, powerType, extraData };
  const names = {
    yellow:'الكارت الأصفر 🟨', red:'الكارت الأحمر 🟥', mute:'الكاتم 🤐',
    dictator:'الديكتاتور 👉', deadly:'العد التنازلي القاتل ⏳', fog:'الضبابية 🌫️'
  };

  document.getElementById('shield-prompt-text').textContent =
    `فريق "${state.teams[attackingTeam].name}" يهاجمك بـ (${names[powerType] || powerType})!\nهل تريد تفعيل الدرع لصد الهجوم؟`;

  const ov = document.getElementById('shield-prompt-overlay');
  ov.style.display = 'flex';

  let t = 10;
  document.getElementById('shield-prompt-timer').textContent = t;
  document.getElementById('shield-prompt-timer').style.color = '#ef4444';
  SFX.play('tick');

  shieldTimerInt = setInterval(() => {
    t--;
    const timerEl = document.getElementById('shield-prompt-timer');
    timerEl.textContent = t;
    if (t <= 3 && t > 0) {
      SFX.play('tick');
      timerEl.style.transform = 'scale(1.25)';
      setTimeout(() => timerEl.style.transform = 'scale(1)', 200);
    }
    if (t <= 0) declineShield();
  }, 1000);
}

function acceptShield() {
  clearInterval(shieldTimerInt);
  document.getElementById('shield-prompt-overlay').style.display = 'none';
  const { defendingTeam, attackingTeam, powerType } = shieldPendingData;

  // Both powers burn — attacker loses their power, defender burns shield
  state.powers[defendingTeam].shield = true;
  state.powers[attackingTeam][powerType] = true;
  state.pendingModalPower = null;

  SFX.play('doubledrama');
  flashScreen('#22d3ee');
  spawnParticles(window.innerWidth/2, window.innerHeight/2, '#22d3ee', 45);
  showToast(`🛡️ تم صد الهجوم! الخاصيتين اتحرقوا في الهواء!`, '#22d3ee');

  refreshBoardPowers();
  updatePowerBanners();
}

function declineShield() {
  clearInterval(shieldTimerInt);
  document.getElementById('shield-prompt-overlay').style.display = 'none';
  const { attackingTeam, powerType, extraData } = shieldPendingData;

  // Attack proceeds — bypass shield check
  if (powerType === 'mute') {
    confirmMute(attackingTeam, extraData, true);
  } else {
    state.pendingModalPower = { resolvedTeam: attackingTeam, type: powerType };
    confirmModalPower(powerType, true);
  }
}

function showPage(name) {
  document.querySelectorAll('.page').forEach(p=>p.classList.remove('active'));
  document.getElementById(`${name}-page`).classList.add('active');
  // manage sticky bar scroll listener
  const stickyBar = document.getElementById('cat-sticky-bar');
  if (name === 'categories') {
    window._catScrollHandler = () => {
      if (!stickyBar) return;
      const header = document.querySelector('#categories-page .page-header');
      if (!header) { stickyBar.style.display='none'; return; }
      const rect = header.getBoundingClientRect();
      // Show when the header count badge is scrolled out of view
      if (rect.bottom < 0) {
        stickyBar.style.display = 'flex';
      } else {
        stickyBar.style.display = 'none';
      }
    };
    window.addEventListener('scroll', window._catScrollHandler);
  } else {
    if (window._catScrollHandler) {
      window.removeEventListener('scroll', window._catScrollHandler);
      window._catScrollHandler = null;
    }
    if (stickyBar) stickyBar.style.display = 'none';
  }
}
function goBack(to){showPage(to);}
// ============================================================
// CHESS INTERACTIVE LOGIC (LICHESS STYLE - FINAL FIX)
// ============================================================
let cg = null;
let game = null;

function renderInteractiveChess(fen, correctAns, turnChar) {
  const boardEl = document.getElementById('interactive-board');
  const imgEl = document.getElementById('modal-q-image');
  
  imgEl.style.display = 'none';
  boardEl.style.display = 'block';

  // استنينا 300 ملي ثانية عشان الـ Modal يفتح بالكامل واللوحة ترسم القطع في أماكنها الصح 100%
  setTimeout(() => {
    game = new Chess(fen);
    const color = turnChar === 'b' ? 'black' : 'white';
    
    const dests = new Map();
    game.SQUARES.forEach(s => {
      const ms = game.moves({square: s, verbose: true});
      if (ms.length) dests.set(s, ms.map(m => m.to));
    });

    if (cg !== null) cg.destroy();
    
    import('https://cdn.jsdelivr.net/npm/chessground@8.3.1/+esm').then(module => {
      const Chessground = module.Chessground;
      
      cg = Chessground(boardEl, {
        fen: fen,
        orientation: color,
        turnColor: color,
        movable: {
          color: color,
          free: false,
          dests: dests,
          showDests: true
        },
        drawable: {
          enabled: true,
          visible: true
        },
        events: {
          move: (orig, dest) => {
            onDrop(orig, dest, correctAns);
          }
        }
      });
    }).catch(err => {
      console.error("حدث خطأ في تحميل مكتبة الشطرنج: ", err);
    });
    
  }, 300); 
}

function onDrop(source, target, correctAns) {
  const move = game.move({
    from: source,
    to: target,
    promotion: 'q' 
  });

  // لو النقلة غير قانونية خالص، رجع القطعة مكانها
  if (move === null) {
    cg.set({ fen: game.fen() });
    return;
  }

  if (move.san === correctAns) {
    // إجابة صح!
    setTimeout(() => {
      SFX.play('score');
      skipToReveal(); 
    }, 250);
  } else {
    // إجابة غلط!
    game.undo(); // نرجع النقلة من ذاكرة الشطرنج
    SFX.play('red'); 
    
    // --- التعديل هنا: نحسب المربعات المتاحة من تاني عشان نفتح اللوحة للفريق التاني يلعب ---
    const dests = new Map();
    game.SQUARES.forEach(s => {
      const ms = game.moves({square: s, verbose: true});
      if (ms.length) dests.set(s, ms.map(m => m.to));
    });
    const color = game.turn() === 'b' ? 'black' : 'white';

    // نحدث اللوحة ونفتحها (movable) من جديد
    cg.set({
        fen: game.fen(),
        turnColor: color,
        movable: {
          color: color,
          free: false,
          dests: dests,
          showDests: true
        }
    });

    if (state.timerPhase === 'main') {
      showToast('نقلة خاطئة! الفرصة للفريق الآخر', 'var(--accent2)');
      passToTeam2();
    } else {
      showToast('نقلة خاطئة! محدش هياخد النقط', 'var(--accent2)');
      skipToReveal();
    }
  }
}

// ==================== محرك لعبة التشكيلات (مدعوم بـ AI) ====================
let lineupState = {
  q: null, guessed: [], currentTeam: 1,
  points: {1: 0, 2: 0}, strikes: {1: 0, 2: 0},
  timer: 20, interval: null,
  timerStarted: false, isJudging: false
};

function setupLineupGame(q) {
  // إيقاف أي interval أو state من مباراة سابقة قبل أي حاجة
  clearInterval(lineupState.interval);
  lineupState.interval = null;
  lineupState.q = q;
  lineupState.guessed = [];
  // First match → team1 starts, second match → team2 starts (fairness)
  lineupState.currentTeam = (q._matchNumber === 1) ? 2 : 1;
  lineupState.points = {1: 0, 2: 0};
  lineupState.strikes = {1: 0, 2: 0};
  lineupState.timerStarted = false;
  lineupState.isJudging = false;

  // ترتيب المراكز من يسار لي يمين داخل كل صف
  // اللاعب اللي على الشمال (LB, LW) يجي أول، اللي على اليمين (RB, RW) يجي آخر
  const posOrder = {
    LB:0, LWB:0, LM:0, LW:0, LF:0,
    CB:1, CDM:1, CM:1, CAM:1, AM:1, SS:1,
    ST:2, CF:2,
    RB:3, RWB:3, RM:3, RW:3, RF:3,
    GK:2
  };
  function sortLine(players) {
    // لو صف فيه CB اتنين، نحطهم جنب بعض في المنتصف
    const cbPlayers = players.filter(p => p.pos === 'CB' || p.pos === 'CB2');
    const others    = players.filter(p => p.pos !== 'CB' && p.pos !== 'CB2');
    const leftSide  = others.filter(p => (posOrder[p.pos] ?? 2) < 1.5);
    const rightSide = others.filter(p => (posOrder[p.pos] ?? 2) > 1.5);
    const center    = others.filter(p => (posOrder[p.pos] ?? 2) >= 1.5 && (posOrder[p.pos] ?? 2) <= 1.5);
    return [...leftSide, ...cbPlayers.slice(0,1), ...center, ...cbPlayers.slice(1), ...rightSide];
  }

  // تجميع اللاعبين حسب الصف
  let lines = {};
  q.players.forEach((p, idx) => {
    p.originalIndex = idx;
    const line = p.line ?? 0;
    lines[line] = lines[line] || [];
    lines[line].push(p);
  });
  // ترتيب كل صف حسب المركز
  Object.keys(lines).forEach(k => { lines[k] = sortLine(lines[k]); });

  // SVG قميص حقيقي بتصميم محسّن
  function shirtSVG(num, pos = '', cls = '') {
    const numFontSize = String(num).length > 1 ? 14 : 16;
    return `<div class="player-shirt">
      <svg viewBox="0 0 48 50" xmlns="http://www.w3.org/2000/svg">
        <!-- كم أيسر -->
        <path class="shirt-sleeve" d="M2,22 L8,13 L16,11 L13,24 Z"/>
        <!-- كم أيمن -->
        <path class="shirt-sleeve" d="M46,22 L40,13 L32,11 L35,24 Z"/>
        <!-- جسم القميص -->
        <path class="shirt-body" d="M8,13 L13,10 Q18,5 24,6 Q30,5 35,10 L40,13 L46,22 L35,24 L35,48 L13,48 L13,24 L2,22 Z"/>
        <!-- الياقة -->
        <path class="shirt-collar" d="M18,6 Q24,11 30,6 Q27,3 24,3 Q21,3 18,6 Z"/>
        <!-- الرقم -->
        <text class="shirt-num ${cls}" x="24" y="33" font-size="${numFontSize}">${num}</text>
      </svg>
    </div>`;
  }

  // الحارس في line 0 — نعكس الترتيب عشان الهجوم فوق والحارس تحت
  const lineKeys = Object.keys(lines).map(Number).sort((a,b) => b-a);
  let pitchHtml = `<div class="pitch">
    <div class="pitch-markings"></div>
    <div class="pitch-box-top"></div>
    <div class="pitch-box-bottom"></div>
    <div class="pitch-dot-top"></div>
    <div class="pitch-dot-bottom"></div>`;
  lineKeys.forEach(lineNum => {
    const linePlayers = lines[lineNum];
    if (!linePlayers || linePlayers.length === 0) return;
    pitchHtml += `<div class="pitch-line">`;
    linePlayers.forEach(p => {
      pitchHtml += `<div class="player-spot" id="lineup-player-${p.originalIndex}">
        ${shirtSVG(p.number || '?', p.pos, '')}
        <div class="player-name">???</div>
      </div>`;
    });
    pitchHtml += `</div>`;
  });
  pitchHtml += `</div>`;

  const contentHtml = `
  <div style="width:100%; display:flex; flex-direction:column; align-items:center;">
    <div style="text-align:center; margin-bottom:10px; background:var(--surface2); padding:15px 30px; border-radius:12px; border-top:4px solid var(--accent); box-shadow:0 4px 10px rgba(0,0,0,0.5); width:100%; max-width:650px;">
      <h2 style="margin:0; color:white; font-size:22px;">${q.match_info.title}</h2>
      <div style="color:#aaa; font-size:13px; margin-top:5px;">${q.match_info.competition} | ${q.match_info.stage}</div>
      <div style="font-size:17px; font-weight:bold; margin-top:5px; color:#ffd700;">تشكيلة: ${q.match_info.target_team}</div>
    </div>
    ${pitchHtml}
    <div style="background:var(--surface2);padding:14px 18px;border-radius:14px;width:100%;max-width:650px;text-align:center;margin-top:10px;">

      <!-- ── SCOREBOARD ROW ── -->
      <div style="display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:8px;margin-bottom:10px;">

        <!-- فريق 1 -->
        <div style="text-align:right;">
          <div style="font-size:13px;font-weight:800;color:#4f8ef7;">${state.teams[1].name}</div>
          <div><span id="lineup-score-1" style="color:#4f8ef7;font-weight:900;font-size:22px;">0</span> <span style="font-size:11px;color:#7a7a9a;">نقطة</span></div>
          <!-- strikes فريق 1 -->
          <div id="lineup-strikes-1" style="display:flex;gap:3px;justify-content:flex-end;margin-top:4px;">
            ${[1,2,3,4,5].map(i=>'<span class="lsu-heart" id="lsu-h1-'+i+'">❤️</span>').join('')}
          </div>
        </div>

        <!-- timer center -->
        <div style="display:flex;flex-direction:column;align-items:center;gap:4px;">
          <div id="lineup-team-indicator" style="font-size:12px;font-weight:800;white-space:nowrap;color:${lineupState.currentTeam === 1 ? '#4f8ef7' : '#f7614f'};">دور ${state.teams[lineupState.currentTeam].name}</div>
          <div id="lineup-timer" style="font-size:34px;font-weight:900;color:#ef4444;text-shadow:0 0 10px rgba(239,68,68,.5);line-height:1;">30</div>
        </div>

        <!-- فريق 2 -->
        <div style="text-align:left;">
          <div style="font-size:13px;font-weight:800;color:#f7614f;">${state.teams[2].name}</div>
          <div><span id="lineup-score-2" style="color:#f7614f;font-weight:900;font-size:22px;">0</span> <span style="font-size:11px;color:#7a7a9a;">نقطة</span></div>
          <!-- strikes فريق 2 -->
          <div id="lineup-strikes-2" style="display:flex;gap:3px;justify-content:flex-start;margin-top:4px;">
            ${[1,2,3,4,5].map(i=>'<span class="lsu-heart" id="lsu-h2-'+i+'">❤️</span>').join('')}
          </div>
        </div>
      </div>

      <!-- ── START BUTTON ── -->
      <div id="lineup-start-area" style="margin-bottom:12px;">
        <button onclick="startLineupTimer()"
          style="padding:12px 36px;font-size:17px;background:linear-gradient(135deg,var(--accent),#8b83ff);color:white;border:none;border-radius:10px;cursor:pointer;font-weight:900;font-family:'Cairo',sans-serif;box-shadow:0 4px 20px rgba(108,99,255,0.4);">
          ⏱ ابدأ الوقت
        </button>
      </div>

      <!-- ── INPUT ── -->
      <div style="display:flex;gap:10px;justify-content:center;margin-bottom:12px;" id="lineup-input-area">
        <input type="text" id="lineup-guess-input"
          placeholder="اكتب اسم اللاعب (عربي/انجليزي)..."
          onkeypress="if(event.key==='Enter') checkLineupGuessAI()"
          disabled
          style="padding:12px;font-size:16px;font-weight:bold;border-radius:8px;border:2px solid var(--border);background:var(--surface);color:white;width:60%;text-align:center;font-family:'Cairo',sans-serif;opacity:0.5;">
        <button id="lineup-guess-btn" onclick="checkLineupGuessAI()" disabled
          style="padding:10px 22px;font-size:16px;background:#00d4aa;color:black;border:none;border-radius:8px;cursor:not-allowed;font-weight:900;font-family:'Cairo',sans-serif;opacity:0.5;">إجابة!</button>
      </div>

      <!-- ── ACTION BUTTONS ── -->
      <div style="display:flex;gap:10px;justify-content:center;" id="lineup-action-btns">
        <button onclick="switchLineupTurn()"
          style="padding:10px 18px;background:#4f8ef7;color:white;border:none;border-radius:8px;cursor:pointer;font-weight:bold;font-family:'Cairo',sans-serif;">الوقت خلص (نقل الدور)</button>
        <button onclick="endLineupGame()"
          style="padding:10px 18px;background:#ef4444;color:white;border:none;border-radius:8px;cursor:pointer;font-weight:bold;font-family:'Cairo',sans-serif;">الاستسلام</button>
      </div>
    </div>

    <style>
    .lsu-heart{font-size:16px;transition:filter .2s,transform .2s;}
    .lsu-heart.dead{filter:grayscale(1) brightness(.45);transform:scale(.85);}
    </style>
  </div>`;

  // إخفاء عناصر المودال العادية
  ['phase-pre','phase-main','phase-pass'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.style.display = 'none';
  });
  const ansEl = document.getElementById('answer-section');
  if (ansEl) ansEl.classList.remove('visible');
  const scEl = document.getElementById('scoring-section');
  if (scEl) scEl.classList.remove('visible');
  const timerRow = document.getElementById('timer-row');
  if (timerRow) timerRow.style.display = 'none';
  const modalTop = document.querySelector('#q-modal .modal-top');
  if (modalTop) modalTop.style.display = 'none';
  const miniScore = document.querySelector('#q-modal .modal-mini-score');
  if (miniScore) miniScore.style.display = 'none';

  // بناء أو تحديث حاوية التشكيلة داخل المودال
  let phaseLineup = document.getElementById('phase-lineup');
  if (!phaseLineup) {
    phaseLineup = document.createElement('div');
    phaseLineup.id = 'phase-lineup';
    phaseLineup.style.cssText = 'width:100%; display:flex; flex-direction:column; align-items:center; padding:15px;';
    const modalBody = document.querySelector('#q-modal .modal-body');
    if (modalBody) modalBody.appendChild(phaseLineup);
    else document.querySelector('#q-modal .modal-box').appendChild(phaseLineup);
  }
  phaseLineup.innerHTML = contentHtml;
  phaseLineup.style.display = 'flex';

  // لا نبدأ التايمر هنا — ينتظر المستخدم يضغط "ابدأ الوقت"
}

function startLineupTimer() {
  // إخفاء زر الابدأ وتفعيل حقل الإجابة (بس أول مرة)
  lineupState.timerStarted = true;
  const startArea = document.getElementById('lineup-start-area');
  if (startArea) startArea.style.display = 'none';
  const inputEl = document.getElementById('lineup-guess-input');
  if (inputEl) { inputEl.disabled = false; inputEl.style.opacity = '1'; inputEl.value = ''; inputEl.focus(); }
  const btn = document.getElementById('lineup-guess-btn');
  if (btn) { btn.disabled = false; btn.style.opacity = '1'; btn.style.cursor = 'pointer'; }

  clearInterval(lineupState.interval);
  lineupState.timer = 30;
  const timerEl = document.getElementById('lineup-timer');
  if (timerEl) { timerEl.innerText = lineupState.timer; timerEl.style.color = '#ef4444'; }

  lineupState.interval = setInterval(() => {
    lineupState.timer--;
    const te = document.getElementById('lineup-timer');
    if (te) {
      te.innerText = lineupState.timer;
      if (lineupState.timer <= 5) te.style.color = '#ff2222';
    }
    if (lineupState.timer <= 0) {
      SFX.play('red');
      clearInterval(lineupState.interval);
      lineupState.interval = null;
      const ct = lineupState.currentTeam;
      // احسب سترايك لما الوقت يخلص
      showToast(`⏱ وقت ${state.teams[ct]?.name || "الفريق"} خلص! ❤️ سترايك`, '#f59e0b');
      lineupAddStrike(ct);
    }
  }, 1000);
}

function switchLineupTurn() {
  clearInterval(lineupState.interval);
  const MAX = 5;
  const nextTeam = lineupState.currentTeam === 1 ? 2 : 1;

  // If the next team has exhausted strikes, keep current team
  if ((lineupState.strikes[nextTeam] || 0) >= MAX) {
    // next team is dead — stay with current if they still have strikes
    if ((lineupState.strikes[lineupState.currentTeam] || 0) >= MAX) {
      // both dead
      endLineupGame(false);
      return;
    }
    // stay with current team — just restart timer
    const t = lineupState.currentTeam;
    const color = t === 1 ? '#4f8ef7' : '#f7614f';
    const teamName = state.teams[t].name;
    const indEl = document.getElementById('lineup-team-indicator');
    if (indEl) indEl.innerHTML = `<span style="color:${color};">دور ${teamName} — بشكل دائم 🔒</span>`;
    const timerEl = document.getElementById('lineup-timer');
    if (timerEl) { timerEl.innerText = 30; timerEl.style.color = '#ef4444'; }
    const inputEl = document.getElementById('lineup-guess-input');
    if (inputEl) { inputEl.disabled = true; inputEl.style.opacity = '0.5'; inputEl.value = ''; }
    const guessBtn = document.getElementById('lineup-guess-btn');
    if (guessBtn) { guessBtn.disabled = true; guessBtn.style.opacity = '0.5'; guessBtn.style.cursor = 'not-allowed'; }
    // Auto-start since this team keeps their turn
    if (lineupState.timerStarted) {
      setTimeout(() => startLineupTimer(), 600);
    } else {
      const startArea = document.getElementById('lineup-start-area');
      if (startArea) startArea.style.display = 'block';
    }
    return;
  }

  lineupState.currentTeam = nextTeam;
  const t = lineupState.currentTeam;
  const color = t === 1 ? '#4f8ef7' : '#f7614f';
  const teamName = state.teams[t].name;

  // تحديث مؤشر الفريق
  const indEl = document.getElementById('lineup-team-indicator');
  if (indEl) indEl.innerHTML = `<span style="color:${color};">دور ${teamName}</span>`;

  // إعادة التايمر للـ 30 وإظهار زر "ابدأ الوقت" من جديد
  const timerEl = document.getElementById('lineup-timer');
  if (timerEl) { timerEl.innerText = 30; timerEl.style.color = '#ef4444'; }

  const inputEl = document.getElementById('lineup-guess-input');
  if (inputEl) { inputEl.disabled = true; inputEl.style.opacity = '0.5'; inputEl.value = ''; }
  const guessBtn = document.getElementById('lineup-guess-btn');
  if (guessBtn) { guessBtn.disabled = true; guessBtn.style.opacity = '0.5'; guessBtn.style.cursor = 'not-allowed'; }

  // Auto-start timer for all turns after the first
  if (lineupState.timerStarted) {
    setTimeout(() => startLineupTimer(), 600);
  } else {
    const startArea = document.getElementById('lineup-start-area');
    if (startArea) startArea.style.display = 'block';
  }
}

// ============================================================
// GUESS THE DIAGNOSIS
// ============================================================
function openDiagnosisRound(isDouble, q, cat) {
  ['goal-map-ui','modal-q-image','interactive-board','fpl-card-container','fut-card-container','goal-sort-ui','jersey-number-ui'].forEach(id => {
    const el = document.getElementById(id); if (el) el.style.display = 'none';
  });
  document.getElementById('phase-pre').style.display = 'none';
  document.getElementById('phase-main').style.display = 'none';
  document.getElementById('phase-pass').style.display = 'none';
  document.getElementById('timer-row').style.display = 'none';
  document.getElementById('answer-section').style.display = 'none';
  document.getElementById('scoring-section').style.display = 'none';
  document.getElementById('active-power-banner').classList.remove('shown');
  diagnosisState.active = true;
  diagnosisState.q = q;
  diagnosisState.cat = cat;
  diagnosisState.isDouble = !!isDouble;
  diagnosisState.currentClueIndex = 0;
  diagnosisState.currentValue = (q.clue_values?.[0] || q.points) * (isDouble ? 2 : 1);
  diagnosisState.timeLeft = q.time_per_clue || 30;
  diagnosisState.isJudging = false;
  diagnosisState.awaitingPlayerSelection = false;
  diagnosisState.pendingMatchedAnswer = '';
  clearInterval(diagnosisState.interval);
  document.getElementById('modal-cat-label').textContent = cat.category;
  document.getElementById('modal-q-text').textContent = q.q || 'What is the most likely diagnosis?';
  const badge = document.getElementById('modal-pts-badge');
  badge.textContent = `${q.points}${isDouble ? ' ⚡' : ''} نقطة`;
  badge.style.background = q.points===200?'rgba(79,142,247,.2)':q.points===400?'rgba(0,212,170,.2)':'rgba(255,215,0,.2)';
  badge.style.color = q.points===200?'#4f8ef7':q.points===400?'#00d4aa':'#ffd700';
  const doubleBadge = document.getElementById('double-badge');
  const modalBox = document.querySelector('#q-modal .modal-box');
  if (isDouble) { doubleBadge.classList.add('shown'); modalBox.classList.add('is-double'); }
  else { doubleBadge.classList.remove('shown'); modalBox.classList.remove('is-double'); }
  updateMiniScore();
  renderDiagnosisState();
  const diagnosisUi = document.getElementById('diagnosis-ui');
  diagnosisUi.style.display = '';
  diagnosisUi.classList.add('shown');
  document.getElementById('q-modal').classList.add('open');
  // Enter key يعمل submit
  const inputEl2 = document.getElementById('diagnosis-guess-input');
  if (inputEl2) {
    inputEl2.disabled = false;
    inputEl2.style.opacity = '1';
    // إزالة أي listener قديم وإضافة واحد جديد
    inputEl2.onkeydown = (e) => {
      if (e.key === 'Enter') { e.preventDefault(); submitDiagnosisGuess(); }
    };
    setTimeout(() => inputEl2.focus(), 50);
  }
}
function renderDiagnosisState() {
  const q = diagnosisState.q; if (!q) return;
  const diagnosisUi = document.getElementById('diagnosis-ui');
  if (diagnosisUi) diagnosisUi.style.display = '';
  const team = state.currentTurn;
  const teamPill = document.getElementById('diagnosis-team-pill');
  teamPill.textContent = `دور ${state.teams[team].name}`;
  teamPill.className = `diagnosis-team-pill ${team===1?'turn-indicator t1':'turn-indicator t2'}`;
  document.getElementById('diagnosis-progress-text').textContent = `Clue ${diagnosisState.currentClueIndex + 1} / ${q.clues.length}`;
  document.getElementById('diagnosis-current-points').textContent = `${diagnosisState.currentValue} نقطة`;
  const cluesWrap = document.getElementById('diagnosis-clues');
  cluesWrap.innerHTML = '';
  q.clues.slice(0, diagnosisState.currentClueIndex + 1).forEach((clue, idx) => {
    const div = document.createElement('div');
    div.className = `diagnosis-clue${idx === diagnosisState.currentClueIndex ? ' current' : ''}`;
    div.innerHTML = `<strong style="color:var(--gold)">Clue ${idx + 1}:</strong> ${clue}`;
    cluesWrap.appendChild(div);
  });
  // تـ enable الـ input دايماً عند رسم الـ state
  const inputEl = document.getElementById('diagnosis-guess-input');
  const guessBtn = document.getElementById('diagnosis-guess-btn');
  if (inputEl) { inputEl.disabled = false; inputEl.style.opacity = '1'; inputEl.value = ''; }
  if (guessBtn) { guessBtn.disabled = false; guessBtn.style.opacity = '1'; guessBtn.textContent = 'تأكيد'; }
  document.getElementById('diagnosis-start-btn').style.display = 'inline-flex';
  const res = document.getElementById('diagnosis-result');
  res.className = 'diagnosis-result';
  res.textContent = '';
  document.getElementById('diagnosis-hint').textContent = `لديك ${(q.time_per_clue || 30)} ثانية قبل الانتقال للـ clue التالية.`;
  // إخفاء التايمر الرينج لحد ما يبدأ الوقت
  const timerRow = document.getElementById('diagnosis-timer-row');
  if (timerRow) timerRow.style.display = 'none';
  setDiagnosisTimerRing(q.time_per_clue || 30, q.time_per_clue || 30);
}
function setDiagnosisTimerRing(timeLeft, total) {
  const ring = document.getElementById('diagnosis-timer-ring');
  const num  = document.getElementById('diagnosis-timer-num');
  const lbl  = document.getElementById('diagnosis-timer-label');
  if (!ring) return;
  const circumference = 163;
  ring.style.strokeDashoffset = circumference - (timeLeft / total) * circumference;
  const color = timeLeft <= 5 ? '#ef4444' : timeLeft <= 10 ? '#f59e0b' : '#6c63ff';
  ring.style.stroke = color;
  if (num) { num.textContent = timeLeft; num.style.color = timeLeft <= 5 ? '#ef4444' : timeLeft <= 10 ? '#f59e0b' : 'var(--text)'; }
  if (lbl) lbl.textContent = timeLeft > 0 ? `الوقت المتبقي — ${timeLeft} ثانية` : 'انتهى الوقت!';
}
function startDiagnosisClueTimer() {
  clearInterval(diagnosisState.interval);
  const total = diagnosisState.q.time_per_clue || 30;
  diagnosisState.timeLeft = total;
  document.getElementById('diagnosis-start-btn').style.display = 'none';
  // إظهار التايمر الرينج
  const timerRow = document.getElementById('diagnosis-timer-row');
  if (timerRow) timerRow.style.display = 'flex';
  setDiagnosisTimerRing(total, total);
  document.getElementById('diagnosis-hint').textContent = '';
  // التأكد إن الـ input مفعّل
  const inputEl = document.getElementById('diagnosis-guess-input');
  if (inputEl) { inputEl.disabled = false; inputEl.style.opacity = '1'; inputEl.focus(); }
  diagnosisState.interval = setInterval(() => {
    diagnosisState.timeLeft--;
    setDiagnosisTimerRing(diagnosisState.timeLeft, total);
    // اهتزاز خفيف في آخر 5 ثواني
    if (diagnosisState.timeLeft <= 5 && diagnosisState.timeLeft > 0) {
      SFX.play('tick');
      const row = document.getElementById('diagnosis-timer-row');
      if (row) { row.classList.remove('timer-warning-anim'); void row.offsetWidth; row.classList.add('timer-warning-anim'); }
    }
    if (diagnosisState.timeLeft <= 0) { clearInterval(diagnosisState.interval); advanceDiagnosisClue(true); }
  }, 1000);
}
function advanceDiagnosisClue(timedOut = false) {
  clearInterval(diagnosisState.interval);
  const q = diagnosisState.q; const maxIdx = q.clues.length - 1;
  if (diagnosisState.currentClueIndex >= maxIdx) { finishDiagnosisRound(false, false); return; }
  diagnosisState.currentClueIndex++;
  diagnosisState.currentValue = ((q.clue_values?.[diagnosisState.currentClueIndex]) || Math.round(q.points / 2)) * (diagnosisState.isDouble ? 2 : 1);
  renderDiagnosisState();
  const res = document.getElementById('diagnosis-result');
  res.className = 'diagnosis-result shown bad';
  res.textContent = timedOut ? 'انتهى الوقت — انتقلت للـ clue التالية.' : 'إجابة غير صحيحة — clue جديدة، والوقت بدأ تلقائيًا.';
  startDiagnosisClueTimer();
}
async function submitDiagnosisGuess() {
  const inputEl = document.getElementById('diagnosis-guess-input');
  const btn = document.getElementById('diagnosis-guess-btn');
  const guess = inputEl.value.trim();
  if (!guess || diagnosisState.isJudging) return;
  diagnosisState.isJudging = true;
  clearInterval(diagnosisState.interval);
  inputEl.disabled = true; btn.disabled = true; btn.textContent = 'جاري التحكيم...';
  try {
    const response = await fetch('/api/gemini-judge', { method: 'POST', headers: { 'Content-Type': 'application/json', 'Authorization': authData.token }, body: JSON.stringify({ judge_mode: 'diagnosis', guess, remaining: diagnosisState.q.accepted_answers?.length ? diagnosisState.q.accepted_answers : [diagnosisState.q.a] }) });
    const data = await response.json();
    if (!response.ok || data.error) throw new Error(data.error || 'Server error');
    const aiResponse = (data.result || '').trim();
    if (aiResponse !== 'NO') finishDiagnosisRound(true, false, aiResponse); else advanceDiagnosisClue(false);
  } catch (e) {
    showToast('حصل خطأ في التحكيم', 'var(--accent2)');
    document.getElementById('diagnosis-start-btn').style.display = 'inline-flex';
    // إعادة تشغيل التايمر لو كان شغّال قبل
    const total = diagnosisState.q?.time_per_clue || 30;
    if (diagnosisState.timeLeft > 0) startDiagnosisClueTimer();
  } finally {
    diagnosisState.isJudging = false;
    const inputEl3 = document.getElementById('diagnosis-guess-input');
    const btn3 = document.getElementById('diagnosis-guess-btn');
    if (inputEl3) { inputEl3.disabled = false; inputEl3.style.opacity = '1'; }
    if (btn3) { btn3.disabled = false; btn3.style.opacity = '1'; btn3.textContent = 'تأكيد'; }
  }
}

function openDiagnosisWinnerSelection(matchedAnswer = '') {
  const cq = state.currentQ; if (!cq || !diagnosisState.q) return;
  diagnosisState.awaitingPlayerSelection = true;
  diagnosisState.pendingMatchedAnswer = matchedAnswer || diagnosisState.q.a || '';
  clearInterval(diagnosisState.interval);

  const team = state.currentTurn;
  buildScoringPlayers();
  state.selectedWinner = null;

  // إظهار قسم الكارت الأحمر (الفريق الآخر ممكن يستخدمه)
  const redPowers = document.getElementById('powers-red');
  if (redPowers) { redPowers.style.display = ''; refreshModalPowers(); }

  const nobodyBtn = document.querySelector('.btn-nobody');
  if (nobodyBtn) nobodyBtn.style.display = 'none';

  const t1 = document.querySelector('.scoring-team-col.t1');
  const t2 = document.querySelector('.scoring-team-col.t2');
  if (t1) t1.style.display = team === 1 ? '' : 'none';
  if (t2) t2.style.display = team === 2 ? '' : 'none';

  const teamPlayers = document.getElementById(`score-players-t${team}`);
  if (teamPlayers && !teamPlayers.children.length) {
    const fallback = document.createElement('div');
    fallback.className = 'diagnosis-result shown bad';
    fallback.textContent = 'لا يوجد لاعبون للاختيار منهم.';
    teamPlayers.appendChild(fallback);
  }

  const confirmBtn = document.getElementById('btn-confirm');
  if (confirmBtn) {
    confirmBtn.disabled = true;
    confirmBtn.textContent = 'تأكيد اللاعب وإضافة النقاط ✓';
    confirmBtn.onclick = confirmDiagnosisScore;
  }

  const diagnosisUi2 = document.getElementById('diagnosis-ui');
  diagnosisUi2.classList.remove('shown');
  diagnosisUi2.style.display = 'none';

  // إظهار الإجابة الصحيحة
  const ansEl = document.getElementById('answer-section');
  const ansTextEl = document.getElementById('answer-text');
  if (ansTextEl) ansTextEl.textContent = diagnosisState.pendingMatchedAnswer || diagnosisState.q.a || '';
  if (ansEl) { ansEl.style.display = ''; ansEl.classList.add('visible'); }

  const scoringSection = document.getElementById('scoring-section');
  scoringSection.style.display = '';
  scoringSection.classList.add('visible');

  showToast(`✅ اختر اللاعب الذي أجاب: ${diagnosisState.pendingMatchedAnswer}`, team===1?'var(--team1)':'var(--team2)');
}

function confirmDiagnosisScore() {
  const cq = state.currentQ; if (!cq || !diagnosisState.q) return;
  const winner = state.selectedWinner;
  const team = state.currentTurn;
  if (!winner || winner.team !== team || !winner.playerName) return;

  const btn = cq.btnEl;
  const ap = state.activePower;
  const matchedAnswer = diagnosisState.pendingMatchedAnswer || diagnosisState.q.a || '';

  // حساب النقاط مع تأثير الخواص
  let pts = diagnosisState.currentValue;

  if (ap && ap.type === 'red') {
    pts = 0;
    showToast('🟥 الكارت الأحمر — تم إلغاء النقاط!', 'var(--card-red)');
    flashScreen('var(--card-red)');
    spawnParticles(window.innerWidth/2, window.innerHeight/2, 'var(--card-red)', 25);
  } else if (ap && ap.type === 'yellow') {
    pts = Math.floor(pts / 2);
    showToast(`🟨 كارت أصفر — ${pts} نقطة فقط`, 'var(--card-yellow)');
  }

  if (pts > 0) {
    state.scores[team] += pts;
    state.playerScores = state.playerScores || {};
    state.playerAnswers = state.playerAnswers || {};
    state.playerScores[winner.playerName] = (state.playerScores[winner.playerName] || 0) + pts;
    state.playerAnswers[winner.playerName] = (state.playerAnswers[winner.playerName] || 0) + 1;
    SFX.play('score');
    flashScreen(team===1?'var(--team1)':'var(--team2)');
    showToast(`✅ ${matchedAnswer} — ${winner.playerName} +${pts} نقطة`, team===1?'var(--team1)':'var(--team2)');
  } else if (!(ap && ap.type === 'red')) {
    state.playerAnswers = state.playerAnswers || {};
    state.playerAnswers[winner.playerName] = (state.playerAnswers[winner.playerName] || 0) + 1;
  }

  document.getElementById(`score-team${team}`).textContent = state.scores[team];
  animateScoreEl(team);
  updateMiniScore(team);

  if (btn) markBtnAnswered(btn, team, winner.playerName);

  state.gameData[cq.catIndex].questions[cq.qIndex].isDone = true;
  const key = `${cq.catIndex}-${cq.qIndex}`;
  state.questionAnswers[key] = { team, playerName: winner.playerName, pts };

  state.currentTurn = team === 1 ? 2 : 1;

  // الحفرة: تخصم من الخصم لو أجاب الفريق الصح
  if (ap && ap.type === 'hole' && team === ap.team && pts > 0) {
    const otherTeam = team === 1 ? 2 : 1;
    const deduct = diagnosisState.isDouble ? diagnosisState.q.points * 2 : diagnosisState.q.points;
    state.scores[otherTeam] = (state.scores[otherTeam] || 0) - deduct;
    document.getElementById('score-team1').textContent = state.scores[1];
    document.getElementById('score-team2').textContent = state.scores[2];
    animateScoreEl(otherTeam);
    flashScreen('var(--hole)');
    spawnParticles(window.innerWidth/2, window.innerHeight/2, 'var(--hole)', 25);
    showToast(`🕳️ الحفرة — خُصم ${deduct} من ${state.teams[otherTeam].name}`, 'var(--hole)');
  }

  document.getElementById('score-team1').textContent = state.scores[1];
  document.getElementById('score-team2').textContent = state.scores[2];

  state.activePower = null;
  state.mutedPlayer = null;
  state.dictatorPending = null;
  diagnosisState.active = false;
  diagnosisState.awaitingPlayerSelection = false;
  diagnosisState.pendingMatchedAnswer = '';

  document.getElementById('answer-section').classList.remove('visible');
  document.getElementById('scoring-section').classList.remove('visible');
  document.getElementById('q-modal').classList.remove('open');
  const redPowers = document.getElementById('powers-red');
  if (redPowers) redPowers.style.display = '';
  const nobodyBtn = document.querySelector('.btn-nobody');
  if (nobodyBtn) nobodyBtn.style.display = '';
  const t1 = document.querySelector('.scoring-team-col.t1');
  const t2 = document.querySelector('.scoring-team-col.t2');
  if (t1) t1.style.display = '';
  if (t2) t2.style.display = '';
  const confirmBtn = document.getElementById('btn-confirm');
  if (confirmBtn) {
    confirmBtn.onclick = () => confirmScore();
    confirmBtn.disabled = true;
    confirmBtn.textContent = 'تأكيد وإضافة النقاط ✓';
  }

  saveGameState();
  updateTurnIndicator();
  updatePowerBanners();
  checkGameOver();
}

function finishDiagnosisRound(correct, forcedNoPoints = false, matchedAnswer = '') {
  clearInterval(diagnosisState.interval);
  const cq = state.currentQ; if (!cq) return;
  const team = state.currentTurn; const btn = cq.btnEl; const q = diagnosisState.q;
  let pts = 0;
  if (correct && !forcedNoPoints) {
    openDiagnosisWinnerSelection(matchedAnswer || q.a || '');
    return;
  } else {
    const res = document.getElementById('diagnosis-result');
    if (res) {
      res.className = 'diagnosis-result shown bad';
      res.innerHTML = '\u274C \u0627\u0646\u062A\u0647\u062A \u0627\u0644\u062D\u0627\u0644\u0629 \u2014 \u0627\u0644\u0625\u062C\u0627\u0628\u0629 \u0627\u0644\u0635\u062D\u064A\u062D\u0629: <strong style="color:var(--accent3);font-size:17px;">' + (q.a||'') + '</strong>';
    }
    const timerRowF = document.getElementById('diagnosis-timer-row');
    if (timerRowF) timerRowF.style.display = 'none';
    const diagStartBtn = document.getElementById('diagnosis-start-btn');
    const diagGuessInput = document.getElementById('diagnosis-guess-input');
    const diagGuessBtn2 = document.getElementById('diagnosis-guess-btn');
    if (diagStartBtn) diagStartBtn.style.display = 'none';
    if (diagGuessInput) diagGuessInput.disabled = true;
    if (diagGuessBtn2) diagGuessBtn2.disabled = true;
    if (btn) markBtnNobody(btn);
  }
  state.gameData[cq.catIndex].questions[cq.qIndex].isDone = true;
  const key = `${cq.catIndex}-${cq.qIndex}`;
  state.questionAnswers[key] = { team: 0, playerName: null, pts };
  state.currentTurn = team === 1 ? 2 : 1;
  state.activePower = null; state.mutedPlayer = null; state.dictatorPending = null; diagnosisState.active = false;
  diagnosisState.awaitingPlayerSelection = false;
  diagnosisState.pendingMatchedAnswer = '';
  setTimeout(() => {
    const diagnosisUi3 = document.getElementById('diagnosis-ui');
    if (diagnosisUi3) { diagnosisUi3.classList.remove('shown'); diagnosisUi3.style.display = 'none'; }
    document.getElementById('q-modal').classList.remove('open');
    saveGameState(); updateTurnIndicator(); updatePowerBanners(); checkGameOver();
  }, 2500);
}

// دالة التحكيم الذكية عبر Gemini AI
async function checkLineupGuessAI() {

  const inputEl = document.getElementById('lineup-guess-input');
  const btn = document.getElementById('lineup-guess-btn');
  const guess = inputEl.value.trim();
  if (!guess) return;
  if (lineupState.isJudging) return; // منع الـ double submission
  lineupState.isJudging = true;
  // Snapshot currentTeam NOW — before any turn switch happens
  const judgingTeam = lineupState.currentTeam;

  // إيقاف التايمر لمنع الظلم أثناء تفكير الـ AI
  clearInterval(lineupState.interval);
  inputEl.disabled = true;
  btn.innerText = 'جاري التحكيم...';
  btn.style.background = '#f59e0b';

  const remainingPlayers = lineupState.q.players
    .map((p, idx) => ({ idx, name: p.name }))
    .filter(p => !lineupState.guessed.includes(p.idx));
  const remainingNamesList = remainingPlayers.map(p => p.name).join(', ');

  const prompt = `أنت حكم في لعبة مسابقات كرة قدم. اللاعب قام بتخمين الاسم التالي: "${guess}".
الأسماء المتبقية المتاحة في التشكيلة هي: [${remainingNamesList}].
هل تخمين اللاعب يطابق أو يقصد أي اسم من هذه القائمة؟
(يجب أن تتغاضى عن الأخطاء الإملائية البسيطة، وإذا كان الاسم مكتوب بالعربية وهو في القائمة بالإنجليزية اعتبره صحيحاً، وإذا كتب اسم الشهرة أو الاسم الأخير فقط اعتبره صحيحاً طالما القصد واضح).
إذا كانت الإجابة صحيحة، قم بالرد فقط وفقط بالاسم الصحيح من القائمة كما هو مكتوب بالضبط بدون أي إضافات.
إذا كانت الإجابة خاطئة تماماً، قم بالرد بكلمة NO فقط.`;

  const callGeminiWithRetry = async (retries = 2) => {
    const response = await fetch('/api/gemini-judge', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Authorization': authData.token },
      body: JSON.stringify({ guess, remaining: remainingPlayers.map(p => p.name) })
    });
    const data = await response.json();
    if (!response.ok || data.error) {
      const errMsg = data.error || 'Server error';
      if ((errMsg.includes('429') || errMsg.includes('503')) && retries > 0) {
        showToast('⏳ AI مشغول، بحاول تاني...', '#f59e0b');
        await new Promise(r => setTimeout(r, 2000));
        return callGeminiWithRetry(retries - 1);
      }
      throw new Error(errMsg);
    }
    return data.result.trim();
  };

  try {
    const aiResponse = await callGeminiWithRetry();

    let foundIdx = -1;
    if (aiResponse !== 'NO') {
      const matchedPlayer = remainingPlayers.find(
        p => p.name.toLowerCase() === aiResponse.toLowerCase()
      );
      if (matchedPlayer) foundIdx = matchedPlayer.idx;
    }

    if (foundIdx !== -1) {
      // ✅ إجابة صح — use snapshot team, not currentTeam (may have changed)
      SFX.play('score');
      const t = judgingTeam;
      const teamColor = t === 1 ? '#4f8ef7' : '#f7614f';
      const teamName = state.teams[t].name;
      showToast(`✅ صح! ${lineupState.q.players[foundIdx].name}`, teamColor);

      lineupState.guessed.push(foundIdx);
      lineupState.points[t] += 100;
      const scoreEl = document.getElementById(`lineup-score-${t}`);
      if (scoreEl) scoreEl.innerText = lineupState.points[t];

      const spot = document.getElementById(`lineup-player-${foundIdx}`);
      if (spot) {
        spot.classList.add(`revealed-t${t}`);
        const p = lineupState.q.players[foundIdx];
        // تحديث الرقم على القميص
        const numEl = spot.querySelector('.shirt-num');
        if (numEl) { numEl.textContent = p.number || '?'; numEl.classList.remove('unknown'); }
        // تحديث الاسم
        spot.querySelector('.player-name').innerText = p.name;
      }
      inputEl.value = '';

      if (lineupState.guessed.length === lineupState.q.players.length) {
        setTimeout(() => endLineupGame(true), 1000);
      } else {
        switchLineupTurn();
      }
    } else {
      // ❌ إجابة غلط — add strike to snapshot team
      SFX.play('red');
      showToast(`❌ غلط! "${guess}" مش في التشكيلة`, 'var(--accent2)');
      inputEl.value = '';
      lineupAddStrike(judgingTeam);
    }
  } catch (e) {
    console.error('AI Error:', e);
    showToast('AI: ' + (e.message || e).toString().slice(0, 80), 'var(--accent2)');
    startLineupTimer();
  } finally {
    lineupState.isJudging = false;
    // Only re-enable if this team still has the turn
    // (currentTeam may have changed due to switchLineupTurn inside try block)
    if (lineupState.currentTeam === judgingTeam && !lineupState.interval) {
      // timer not running yet (will be started by auto-start or manually)
      // just reset button, don't re-enable input (startLineupTimer handles it)
    } else if (lineupState.currentTeam === judgingTeam) {
      inputEl.disabled = false;
      inputEl.style.opacity = '1';
      btn.disabled = false;
      btn.style.opacity = '1';
      btn.style.cursor = 'pointer';
      btn.innerText = 'إجابة!';
      btn.style.background = '#00d4aa';
      inputEl.focus();
    } else {
      // turn switched — disable & reset input for old team
      inputEl.disabled = true;
      inputEl.style.opacity = '0.5';
      inputEl.value = '';
      btn.disabled = true;
      btn.style.opacity = '0.5';
      btn.style.cursor = 'not-allowed';
      btn.innerText = 'إجابة!';
      btn.style.background = '#00d4aa';
    }
  }
}

function lineupAddStrike(team) {
  const MAX = 5;
  lineupState.strikes[team] = (lineupState.strikes[team] || 0) + 1;
  const s = lineupState.strikes[team];
  // visually kill the heart
  const heartEl = document.getElementById(`lsu-h${team}-${s}`);
  if (heartEl) {
    heartEl.classList.add('dead');
    heartEl.textContent = '💔';
  }
  if (s >= MAX) {
    // All strikes used for this team
    const teamName = state.teams[team]?.name || ('فريق '+team);
    const otherTeam = team === 1 ? 2 : 1;
    const otherStrikes = lineupState.strikes[otherTeam] || 0;

    if (otherStrikes >= MAX) {
      // Both teams exhausted — end game
      showToast('💀 كلا الفريقين خلصت strikes!', 'var(--accent2)');
      setTimeout(() => endLineupGame(false), 800);
    } else {
      // Other team still has strikes — give them the turn permanently
      const otherName = state.teams[otherTeam]?.name || ('فريق '+otherTeam);
      showToast(`💀 ${teamName} خلص strikes — الدور لـ ${otherName} بشكل دائم`, 'var(--accent2)');
      flashScreen('var(--accent2)');
      // Force switch to other team
      setTimeout(() => {
        lineupState.currentTeam = otherTeam;
        const color = otherTeam === 1 ? '#4f8ef7' : '#f7614f';
        const indEl = document.getElementById('lineup-team-indicator');
        if (indEl) indEl.innerHTML = `<span style="color:${color};">دور ${otherName} — بشكل دائم 🔒</span>`;
        const timerEl = document.getElementById('lineup-timer');
        if (timerEl) { timerEl.innerText = 30; timerEl.style.color = '#ef4444'; }
        const inputEl = document.getElementById('lineup-guess-input');
        if (inputEl) { inputEl.disabled = true; inputEl.style.opacity = '0.5'; inputEl.value = ''; }
        const guessBtn = document.getElementById('lineup-guess-btn');
        if (guessBtn) { guessBtn.disabled = true; guessBtn.style.opacity = '0.5'; guessBtn.style.cursor = 'not-allowed'; }
        // Show start button again
        // Auto-start for other team since timerStarted is already true
        if (lineupState.timerStarted) {
          setTimeout(() => startLineupTimer(), 300);
        } else {
          const startArea = document.getElementById('lineup-start-area');
          if (startArea) startArea.style.display = 'block';
        }
      }, 800);
    }
  } else {
    switchLineupTurn();
  }
}

function endLineupGame(allGuessed = false) {
  clearInterval(lineupState.interval);

  // إضافة النقاط لـ state الأساسي
  state.scores[1] += lineupState.points[1];
  state.scores[2] += lineupState.points[2];
  updateGameHeader();

  // كشف اللاعبين اللي ما اتعرفوش
  lineupState.q.players.forEach((p, idx) => {
    if (!lineupState.guessed.includes(idx)) {
      const spot = document.getElementById(`lineup-player-${idx}`);
      if (spot) {
        spot.classList.add('missed');
        const numEl = spot.querySelector('.shirt-num');
        if (numEl) { numEl.textContent = p.number || '?'; numEl.classList.remove('unknown'); }
        spot.querySelector('.player-name').innerText = p.name;
      }
    }
  });

  // إخفاء أدوات اللعب
  ['lineup-input-area','lineup-action-btns','lineup-start-area'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.style.display = 'none';
  });
  const timerEl = document.getElementById('lineup-timer');
  if (timerEl) timerEl.style.display = 'none';

  const indEl = document.getElementById('lineup-team-indicator');
  if (indEl) indEl.innerHTML = `
    <div style="font-size:24px; color:var(--accent3); margin-bottom:10px;">${allGuessed ? '🏆 تشكيلة كاملة!' : '🏳️ انتهت التشكيلة!'}</div>
    <div style="font-size:15px; color:#aaa; margin-bottom:15px;">
      ${state.teams[1].name}: <strong style="color:#4f8ef7;">${lineupState.points[1]}</strong> نقطة &nbsp;|&nbsp;
      ${state.teams[2].name}: <strong style="color:#f7614f;">${lineupState.points[2]}</strong> نقطة
    </div>
    <button onclick="closeLineupGame()"
      style="padding:12px 30px; font-size:17px; background:var(--accent); color:white; border:none; border-radius:10px; cursor:pointer; font-weight:900; font-family:'Cairo',sans-serif;">
      العودة للوحة الرئيسية
    </button>`;

  // تعليم السؤال كمنتهي
  const cq = state.currentQ;
  if (cq) {
    state.gameData[cq.catIndex].questions[cq.qIndex].isDone = true;
    const btn = document.getElementById(`qbtn-${cq.catIndex}-${cq.qIndex}`);
    if (btn) markBtnNobody(btn);
  }
  saveGameState();
}

function closeLineupGame() {
  // إيقاف التايمر فوراً عشان ميأثرش على أي مباراة جاية
  clearInterval(lineupState.interval);
  lineupState.interval = null;
  lineupState.isJudging = false;
  // إعادة عناصر المودال العادية لحالتها
  const timerRow = document.getElementById('timer-row');
  if (timerRow) timerRow.style.display = '';
  const modalTop = document.querySelector('#q-modal .modal-top');
  if (modalTop) modalTop.style.display = '';
  const miniScore = document.querySelector('#q-modal .modal-mini-score');
  if (miniScore) miniScore.style.display = '';
  const phaseLineup = document.getElementById('phase-lineup');
  if (phaseLineup) phaseLineup.style.display = 'none';

  document.getElementById('q-modal').classList.remove('open');
  clearInterval(state.timerInterval);
  checkGameOver();
}

// ================= دوال حركة خريطة الأهداف =================
// ============= GOAL MAP ENGINE v2 — Dynamic BBox + Multi-Player =============

const GM_STEPS = 6;
const GM_COLORS = ['#5b53f5','#0ea5e9','#10b981','#a855f7','#f97316','#06b6d4','#ec4899'];

let gmState = { animating:false, players:{}, colorIdx:0, trail:[], trailOn:false, bbox:null };

function gmComputeBBox(chain) {
  const steps = chain.slice(-GM_STEPS);
  let xs=[], ys=[];
  steps.forEach(s=>{ xs.push(s.start[0],s.end[0]); ys.push(s.start[1],s.end[1]); });
  const PAD=10;
  let xmin=Math.max(0,Math.min(...xs)-PAD);
  let xmax=Math.min(120,Math.max(...xs)+PAD);
  let ymin=Math.max(0,Math.min(...ys)-PAD);
  let ymax=Math.min(80,Math.max(...ys)+PAD);
  if(xmax-xmin<25) xmin=Math.max(0,xmax-30);
  if(ymax-ymin<20){ const mid=(ymin+ymax)/2; ymin=Math.max(0,mid-13); ymax=Math.min(80,mid+13); }
  return { xmin, xmax, ymin, ymax };
}

function gmToScreen(x,y){ const b=gmState.bbox; return { l:(y-b.ymin)/(b.ymax-b.ymin)*100, t:(x-b.xmin)/(b.xmax-b.xmin)*100 }; }
function gmToSvg(x,y,W,H){ const b=gmState.bbox; return { x:(y-b.ymin)/(b.ymax-b.ymin)*W, y:(x-b.xmin)/(b.xmax-b.xmin)*H }; }

function gmGetColor(name,ans){
  if(name===ans) return '#991b1b';
  if(!gmState.players[name] || !gmState.players[name].color){
    if(!gmState.players[name]) gmState.players[name]={};
    gmState.players[name].color=GM_COLORS[gmState.colorIdx++%GM_COLORS.length];
  }
  return gmState.players[name].color;
}

function gmInitCanvas(id){
  const p=document.getElementById('pitch-container'), c=document.getElementById(id);
  if(!c||!p) return; c.width=p.offsetWidth; c.height=p.offsetHeight;
}

function gmMkSvg(tag,attrs){
  const e=document.createElementNS('http://www.w3.org/2000/svg',tag);
  Object.entries(attrs).forEach(([k,v])=>e.setAttribute(k,v)); return e;
}

function gmDrawMarkings(){
  const svg=document.getElementById('pitch-svg');
  const p=document.getElementById('pitch-container');
  if(!svg||!p) return;
  // Clear everything except defs
  [...svg.children].filter(c=>c.tagName!=='defs').forEach(c=>svg.removeChild(c));
  const W=p.offsetWidth, H=p.offsetHeight;
  svg.setAttribute('viewBox',`0 0 ${W} ${H}`);
  svg.setAttribute('width',W); svg.setAttribute('height',H);

  const pt=(x,y)=>gmToSvg(x,y,W,H);
  const S='stroke:rgba(255,255,255,0.22);stroke-width:1;fill:none;';

  // Build defs if not present
  if(!svg.querySelector('defs')){
    const defs=gmMkSvg('defs',{});
    const mkM=(id,col)=>{ const m=gmMkSvg('marker',{id,'markerWidth':'7','markerHeight':'7','refX':'6','refY':'2.5','orient':'auto'}); const path=gmMkSvg('path',{d:'M0,0 L0,5 L6.5,2.5 z',fill:col}); m.appendChild(path); return m; };
    defs.appendChild(mkM('gm-ag','#f0b429')); defs.appendChild(mkM('gm-ar','#ef4444'));
    svg.appendChild(defs);
  }

  // Penalty area x:102-120, y:18-62
  const pa1=pt(102,18),pa2=pt(120,62);
  if(pa2.y>0) svg.appendChild(gmMkSvg('rect',{x:pa1.x,y:pa1.y,width:pa2.x-pa1.x,height:pa2.y-pa1.y,style:S}));

  // 6-yard box x:114-120, y:30-50
  const sb1=pt(114,30),sb2=pt(120,50);
  if(sb2.y>0) svg.appendChild(gmMkSvg('rect',{x:sb1.x,y:sb1.y,width:sb2.x-sb1.x,height:sb2.y-sb1.y,style:S}));

  // Goal line
  const gl1=pt(120,0),gl2=pt(120,80);
  svg.appendChild(gmMkSvg('line',{x1:gl1.x,y1:gl1.y,x2:gl2.x,y2:gl2.y,stroke:'rgba(255,255,255,0.55)','stroke-width':'1.5'}));

  // Goal posts x=120, y:36-44
  const gp1=pt(120,36),gp2=pt(120,44);
  svg.appendChild(gmMkSvg('rect',{x:gp1.x-4,y:gp1.y,width:4,height:gp2.y-gp1.y,fill:'rgba(255,255,255,0.55)'}));

  // Net lines
  for(let i=1;i<4;i++) svg.appendChild(gmMkSvg('line',{x1:gp1.x-4+(4*i/4),y1:gp1.y,x2:gp1.x-4+(4*i/4),y2:gp1.y+8,stroke:'rgba(255,255,255,0.1)','stroke-width':'0.5'}));

  // Penalty spot + arc
  const ps=pt(108,40);
  svg.appendChild(gmMkSvg('circle',{cx:ps.x,cy:ps.y,r:3,fill:'rgba(255,255,255,0.3)'}));
  const arcR=H/(gmState.bbox.xmax-gmState.bbox.xmin)*10;
  svg.appendChild(gmMkSvg('circle',{cx:ps.x,cy:ps.y,r:arcR,stroke:'rgba(255,255,255,0.12)','stroke-width':'1',fill:'none','stroke-dasharray':'5 5'}));

  // Half line (if bbox includes it)
  if(gmState.bbox.xmin<62){ const hl=pt(60,0),hr=pt(60,80); svg.appendChild(gmMkSvg('line',{x1:hl.x,y1:hl.y,x2:hr.x,y2:hr.y,stroke:'rgba(255,255,255,0.14)','stroke-width':'1','stroke-dasharray':'6 6'})); }
}

function gmAnimLine(x1,y1,x2,y2,type,dur){
  return new Promise(res=>{
    const svg=document.getElementById('pitch-svg');
    const line=gmMkSvg('line',{x1,y1,x2:x1,y2:y1});
    if(type==='Pass'){ line.setAttribute('stroke','rgba(255,255,255,0.82)'); line.setAttribute('stroke-width','2'); line.setAttribute('stroke-dasharray','5 4'); line.setAttribute('stroke-linecap','round'); }
    else if(type==='Carry'){ line.setAttribute('stroke','#f0b429'); line.setAttribute('stroke-width','2.5'); line.setAttribute('stroke-linecap','round'); line.setAttribute('marker-end','url(#gm-ag)'); }
    else { line.setAttribute('stroke','#ef4444'); line.setAttribute('stroke-width','4'); line.setAttribute('stroke-linecap','round'); line.setAttribute('marker-end','url(#gm-ar)'); }
    svg.appendChild(line);
    let t0=null;
    const tick=(ts)=>{ if(!t0)t0=ts; let pr=Math.min((ts-t0)/dur,1); const e=type==='Shot'?pr*pr*pr:pr; line.setAttribute('x2',x1+(x2-x1)*e); line.setAttribute('y2',y1+(y2-y1)*e); if(pr<1)requestAnimationFrame(tick); else res(); };
    requestAnimationFrame(tick);
  });
}

function gmPushTrail(l,t){ const p=document.getElementById('pitch-container'); if(!p) return; gmState.trail.push({x:(l/100)*p.offsetWidth,y:(t/100)*p.offsetHeight}); if(gmState.trail.length>30) gmState.trail.shift(); }

function gmRenderTrail(){
  const c=document.getElementById('gm-trail-canvas'); if(!c) return;
  const ctx=c.getContext('2d'); ctx.clearRect(0,0,c.width,c.height);
  for(let i=1;i<gmState.trail.length;i++){
    const a=(i/gmState.trail.length)*0.55, w=(i/gmState.trail.length)*6;
    ctx.beginPath(); ctx.moveTo(gmState.trail[i-1].x,gmState.trail[i-1].y); ctx.lineTo(gmState.trail[i].x,gmState.trail[i].y);
    ctx.strokeStyle=`rgba(255,255,255,${a})`; ctx.lineWidth=w; ctx.lineCap='round'; ctx.stroke();
  }
  if(gmState.trailOn) requestAnimationFrame(gmRenderTrail); else ctx.clearRect(0,0,c.width,c.height);
}

function gmGetOrCreatePlayer(name,l,t,ans){
  const existing=gmState.players[name];
  if(existing && existing.node) return existing;
  const pitch=document.getElementById('pitch-container');
  const isMys=name===ans;
  const color=gmGetColor(name,ans);
  const initials=isMys?'?':name.split(' ').filter(Boolean).map(w=>w[0]).join('').slice(0,2).toUpperCase();
  const node=document.createElement('div');
  node.className='gm-pnode'+(isMys?' gm-mystery':'');
  if(!isMys) node.style.background=color;
  node.style.left=l+'%'; node.style.top=t+'%';
  node.textContent=initials;
  pitch.appendChild(node);
  const lbl=document.createElement('div');
  lbl.className='gm-pname'+(isMys?' gm-mystery':'');
  lbl.textContent=isMys?'؟ ؟ ؟':name;
  lbl.style.left=l+'%'; lbl.style.top=t+'%'; lbl.style.opacity='0';
  pitch.appendChild(lbl);
  gmState.players[name]={...(existing||{}),node,lbl,color,isMys};
  return gmState.players[name];
}

function gmSetActive(name){ const p=gmState.players[name]; if(!p||!p.node) return; p.node.classList.remove('gm-idle','gm-fading'); p.node.classList.add('gm-active'); if(!p.isMys) p.node.style.boxShadow=`0 0 14px ${p.color}`; if(p.lbl) p.lbl.style.opacity='1'; }
function gmSetIdle(name){ const p=gmState.players[name]; if(!p||!p.node) return; p.node.classList.remove('gm-active','gm-fading'); p.node.classList.add('gm-idle'); p.node.style.boxShadow='none'; if(p.lbl) p.lbl.style.opacity='0'; }
function gmFadeOut(name){ const p=gmState.players[name]; if(!p||!p.node) return; p.node.classList.remove('gm-active','gm-idle'); p.node.classList.add('gm-fading'); if(p.lbl) p.lbl.style.opacity='0'; const saved={color:p.color}; setTimeout(()=>{ if(p.node&&p.node.parentNode)p.node.parentNode.removeChild(p.node); if(p.lbl&&p.lbl.parentNode)p.lbl.parentNode.removeChild(p.lbl); gmState.players[name]=saved; },450); }
function gmSetPos(name,l,t,animate,dur){ const p=gmState.players[name]; if(!p||!p.node) return; const tr=animate?`left ${dur}ms linear,top ${dur}ms linear,opacity .4s,box-shadow .3s`:'opacity .4s,box-shadow .3s'; p.node.style.transition=tr; if(p.lbl) p.lbl.style.transition=animate?`left ${dur}ms linear,top ${dur}ms linear,opacity .3s`:'opacity .3s'; p.node.style.left=l+'%'; p.node.style.top=t+'%'; if(p.lbl){p.lbl.style.left=l+'%';p.lbl.style.top=t+'%';} }

function gmUpdDots(i){ document.querySelectorAll('#gm-dots .gm-dot').forEach((d,j)=>{ d.classList.toggle('gm-dot-dn',j<i); d.classList.toggle('gm-dot-act',j===i); }); }

function gmClearPlayers(){
  Object.values(gmState.players).forEach(p=>{ if(p.node&&p.node.parentNode)p.node.parentNode.removeChild(p.node); if(p.lbl&&p.lbl.parentNode)p.lbl.parentNode.removeChild(p.lbl); });
  const colorMap={}; Object.entries(gmState.players).forEach(([k,v])=>{ if(v.color) colorMap[k]={color:v.color}; });
  gmState.players=colorMap; gmState.colorIdx=0;
}

function gmLaunchConfetti(){
  const p=document.getElementById('pitch-container'), c=document.getElementById('gm-conf-canvas');
  if(!c||!p) return; c.width=p.offsetWidth; c.height=p.offsetHeight;
  const ctx=c.getContext('2d');
  const cols=['#f0b429','#5b53f5','#ef4444','#00d4aa','#fff','#06b6d4','#a855f7'];
  const ps=Array.from({length:90},()=>({x:Math.random()*c.width,y:-10-Math.random()*60,vx:(Math.random()-.5)*5.5,vy:1.5+Math.random()*3.5,w:3+Math.random()*7,h:2+Math.random()*5,col:cols[Math.floor(Math.random()*cols.length)],r:Math.random()*360,rs:(Math.random()-.5)*9}));
  let fr=0;
  const tick=()=>{ ctx.clearRect(0,0,c.width,c.height); ps.forEach(pp=>{pp.x+=pp.vx;pp.y+=pp.vy;pp.vy+=0.07;pp.r+=pp.rs;ctx.save();ctx.translate(pp.x,pp.y);ctx.rotate(pp.r*Math.PI/180);ctx.fillStyle=pp.col;ctx.fillRect(-pp.w/2,-pp.h/2,pp.w,pp.h);ctx.restore();}); if(++fr<170)requestAnimationFrame(tick); else ctx.clearRect(0,0,c.width,c.height); };
  tick();
}

function setupGoalMapVisuals(){
  document.getElementById('btn-play-goal').style.display='inline-block';
  document.getElementById('btn-replay-goal').style.display='none';
  const overlay=document.getElementById('gm-goal-overlay');
  if(overlay) overlay.style.display='none';
  const ball=document.getElementById('match-ball');
  if(ball) ball.style.display='none';
  gmClearPlayers(); gmState.trail=[]; gmState.trailOn=false; gmState.animating=false;

  const q=state.currentQ?state.currentQ.q:null;
  if(q&&q.chain){
    gmState.bbox=gmComputeBBox(q.chain);
    const b=gmState.bbox;
    const dataW=b.ymax-b.ymin, dataH=b.xmax-b.xmin;
    const ratio=dataH/dataW*(80/120)*1.15;
    const container=document.getElementById('pitch-container');
    if(container) container.style.aspectRatio=`1 / ${Math.max(0.75,Math.min(2.2,ratio))}`;
  }
  // أخّر الرسم فقط عشان الـ layout يتحسب الأبعاد الصح
  setTimeout(()=>{
    gmDrawMarkings();
    gmInitCanvas('gm-trail-canvas');
    gmInitCanvas('gm-conf-canvas');
  },80);
}

async function playGoalAnimation(){
  if(gmState.animating) return;

  // لو الـ bbox لسه متحسبش (نادر) نحسبه دلوقتي
  if(!gmState.bbox){
    const q=state.currentQ?state.currentQ.q:null;
    if(!q||!q.chain){ gmState.animating=false; return; }
    gmState.bbox=gmComputeBBox(q.chain);
    gmDrawMarkings();
    gmInitCanvas('gm-trail-canvas');
    gmInitCanvas('gm-conf-canvas');
    await new Promise(r=>setTimeout(r,50));
  }

  gmState.animating=true;
  document.getElementById('btn-play-goal').style.display='none';
  document.getElementById('btn-replay-goal').style.display='none';

  const q=state.currentQ.q;
  const chain=q.chain.slice(-GM_STEPS);
  const ans=q.answer||q.a;

  gmClearPlayers();
  const svg=document.getElementById('pitch-svg');
  [...svg.children].filter(c=>c.tagName!=='defs').forEach(c=>svg.removeChild(c));
  gmDrawMarkings();
  gmInitCanvas('gm-trail-canvas');
  gmState.trail=[]; gmState.trailOn=true; gmRenderTrail();

  const ball=document.getElementById('match-ball');
  ball.style.display='none';
  const p=document.getElementById('pitch-container');
  const W=p.offsetWidth, H=p.offsetHeight;

  // Pre-place first player
  const first=chain[0];
  const fpos=gmToScreen(first.start[0],first.start[1]);
  gmGetOrCreatePlayer(first.player,fpos.l,fpos.t,ans);
  gmSetActive(first.player);
  ball.style.cssText=`display:block;left:${fpos.l}%;top:${fpos.t}%;transition:none;box-shadow:0 0 9px rgba(255,255,255,.85);`;
  await new Promise(r=>setTimeout(r,350));

  for(let i=0;i<chain.length;i++){
    gmUpdDots(i);
    const c=chain[i];
    const sp=gmToScreen(c.start[0],c.start[1]);
    const ep=gmToScreen(c.end[0],c.end[1]);
    const ss=gmToSvg(c.start[0],c.start[1],W,H);
    const es=gmToSvg(c.end[0],c.end[1],W,H);
    const dur=c.type==='Shot'?420:c.type==='Carry'?1100:800;
    const passer=c.player;

    if(c.type==='Carry'){
      if(!gmState.players[passer]||!gmState.players[passer].node) gmGetOrCreatePlayer(passer,sp.l,sp.t,ans);
      else gmSetPos(passer,sp.l,sp.t,false,0);
      gmSetActive(passer);
      ball.style.transition='none'; ball.style.left=sp.l+'%'; ball.style.top=sp.t+'%';
      await new Promise(r=>setTimeout(r,30));
      gmSetPos(passer,ep.l,ep.t,true,dur);
      ball.style.transition=`left ${dur}ms linear,top ${dur}ms linear`;
      ball.style.left=ep.l+'%'; ball.style.top=ep.t+'%';
      let t0=null; const trk=(ts)=>{ if(!t0)t0=ts; const pr=Math.min((ts-t0)/dur,1); gmPushTrail(sp.l+(ep.l-sp.l)*pr,sp.t+(ep.t-sp.t)*pr); if(pr<1)requestAnimationFrame(trk); }; requestAnimationFrame(trk);
      await gmAnimLine(ss.x,ss.y,es.x,es.y,'Carry',dur);
      await new Promise(r=>setTimeout(r,80));

    } else {
      if(!gmState.players[passer]||!gmState.players[passer].node) gmGetOrCreatePlayer(passer,sp.l,sp.t,ans);
      else gmSetPos(passer,sp.l,sp.t,false,0);
      gmSetActive(passer);
      ball.style.transition='none'; ball.style.left=sp.l+'%'; ball.style.top=sp.t+'%';
      if(c.type==='Shot') ball.style.boxShadow='0 0 20px rgba(239,68,68,.9),0 0 5px white';
      await new Promise(r=>setTimeout(r,30));

      const next=chain[i+1]; const receiver=next?next.player:null;
      if(c.type==='Pass'&&receiver&&receiver!==passer){
        if(!gmState.players[receiver]||!gmState.players[receiver].node) gmGetOrCreatePlayer(receiver,ep.l,ep.t,ans);
        else gmSetPos(receiver,ep.l,ep.t,false,0);
        gmSetIdle(receiver);
        await new Promise(r=>setTimeout(r,80));
      }

      ball.style.transition=`left ${dur}ms ${c.type==='Shot'?'cubic-bezier(.4,0,1,1)':'linear'},top ${dur}ms ${c.type==='Shot'?'cubic-bezier(.4,0,1,1)':'linear'}`;
      ball.style.left=ep.l+'%'; ball.style.top=ep.t+'%';
      let t0=null; const trk=(ts)=>{ if(!t0)t0=ts; const pr=Math.min((ts-t0)/dur,1); const e=c.type==='Shot'?pr*pr*pr:pr; gmPushTrail(sp.l+(ep.l-sp.l)*e,sp.t+(ep.t-sp.t)*e); if(pr<1)requestAnimationFrame(trk); }; requestAnimationFrame(trk);
      await gmAnimLine(ss.x,ss.y,es.x,es.y,c.type,dur);

      if(c.type==='Shot'){
        const ring=document.createElement('div'); ring.className='gm-ring';
        ring.style.left=ep.l+'%'; ring.style.top=ep.t+'%';
        document.getElementById('pitch-container').appendChild(ring);
        setTimeout(()=>ring.remove(),550);
        await new Promise(r=>setTimeout(r,200));
      }
      if(c.type==='Pass'&&receiver&&receiver!==passer){ gmSetActive(receiver); await new Promise(r=>setTimeout(r,150)); gmFadeOut(passer); }
      else if(!next){ await new Promise(r=>setTimeout(r,100)); gmFadeOut(passer); }
      await new Promise(r=>setTimeout(r,100));
    }
  }

  gmUpdDots(chain.length);
  gmState.trailOn=false;
  await new Promise(r=>setTimeout(r,280));
  const overlay=document.getElementById('gm-goal-overlay');

  // Show the OTHER person — not the answer
  let revealName, actionText;
  const theAnswer = q.answer || q.a;
  if (q.question_type === 'scorer' && q.goal_info && q.goal_info.assister && q.goal_info.assister !== theAnswer) {
    // سأل عن المسجّل → اكشف الصانع (بشرط إن الصانع مختلف عن المسجّل)
    revealName = q.goal_info.assister;
    actionText  = 'صنع الهدف 🎯';
  } else if (q.question_type === 'assister' && q.goal_info && q.goal_info.scorer && q.goal_info.scorer !== theAnswer) {
    // سأل عن الصانع → اكشف المسجّل
    revealName = q.goal_info.scorer;
    actionText  = 'سجّل الهدف ⚽';
  } else {
    // fallback: مفيش شخص تاني واضح — متعرضش حاجة في الأوفرلاي
    revealName = null;
    actionText  = '';
  }

  if (revealName) {
    overlay.querySelector('#gm-goal-name').textContent = 'اللاعب ' + revealName;
    overlay.querySelector('#gm-goal-sub').textContent = actionText;
    overlay.style.display='flex';
  } else {
    // مفيش شخص تاني — اخفي الأوفرلاي وامشي
    overlay.style.display='none';
  }
  gmLaunchConfetti();
  document.getElementById('btn-replay-goal').style.display='inline-block';
  gmState.animating=false;
}

function gmReset(){
  const overlay=document.getElementById('gm-goal-overlay'); if(overlay) overlay.style.display='none';
  document.getElementById('btn-replay-goal').style.display='none';
  document.getElementById('btn-play-goal').style.display='inline-block';
  const ball=document.getElementById('match-ball'); if(ball) ball.style.display='none';
  gmClearPlayers(); gmState.trail=[]; gmState.trailOn=false; gmState.animating=false;
  ['gm-trail-canvas','gm-conf-canvas'].forEach(id=>{ const c=document.getElementById(id); if(c) c.getContext('2d').clearRect(0,0,c.width,c.height); });
  const svg=document.getElementById('pitch-svg');
  [...svg.children].filter(c=>c.tagName!=='defs').forEach(c=>svg.removeChild(c));
  gmDrawMarkings();
  document.querySelectorAll('#gm-dots .gm-dot').forEach(d=>d.classList.remove('gm-dot-act','gm-dot-dn'));
}

// Legacy stubs (not used anymore but kept to avoid errors if called elsewhere)
let isGoalMapAnimating = false;
const getPos = (coord) => ({ x:(coord[0]/120)*100, y:(coord[1]/80)*100 });
function drawSvgLine(){} function animateSvgLine(){}

// ═══════════════════════════════════════════════════════════
//  GLOBE ROUND  v9  –  cinematic reveal + slim panel
// ═══════════════════════════════════════════════════════════

function _initRTLPlugin(){
  // MapLibre GL v4.7+ has built-in RTL text support (no external plugin needed)
  // The 'maplibre-gl-rtl-text' is now bundled. Just ensure it's set to 'loaded' if needed.
  if (typeof maplibregl !== 'undefined' && typeof maplibregl.getRTLTextPluginStatus === 'function') {
    const status = maplibregl.getRTLTextPluginStatus();
    if (status === 'unavailable') {
      // Fallback: use @mapbox/mapbox-gl-rtl-text from jsDelivr (not unpkg)
      try {
        maplibregl.setRTLTextPlugin(
          'https://cdn.jsdelivr.net/npm/@mapbox/mapbox-gl-rtl-text@0.2.3/mapbox-gl-rtl-text.min.js',
          null,
          true
        );
      } catch(e) {
        console.warn('RTL plugin already loading:', e);
      }
    }
  }
}
_initRTLPlugin();

let _map = null, _mapReady = false;
let _gTimerIv = null, _gMarkers = [], _gArcId = 0;
let _gState = {
  active: false, timerGoing: false,
  q: null, catIdx: null, qIdx: null, btnEl: null,
  teamNum: 0, teamColor: '#4f8ef7', teamName: 'فريق',
  guessLat: null, guessLng: null, _score: 0, _selectedPlayer: null
};
const _G_CIRC = Math.round(2 * Math.PI * 20); // ≈126

/* ── type detection ── */
const _G_TYPES = {
  city:    {icon:'🏙️',label:'مدينة',color:'#4f8ef7'},
  landmark:{icon:'🏛️',label:'معلم أثري',color:'#8b5cf6'},
  event:   {icon:'⚔️',label:'حدث تاريخي',color:'#f59e0b'},
  natural: {icon:'🌋',label:'موقع جغرافي',color:'#00d4aa'},
  building:{icon:'🏢',label:'مبنى',color:'#ff6b9d'},
};
function _gType(q){
  if(q.subtype&&_G_TYPES[q.subtype]) return _G_TYPES[q.subtype];
  const t=q.q||'';
  if(/معركة|اغتيل|هزيمة|حصار|ثورة|مجزرة|انفجار|غزو/.test(t)) return _G_TYPES.event;
  if(/متحف|برج|تمثال|معبد|قصر|مسجد|جسر|سد|كهف|ملعب/.test(t))  return _G_TYPES.landmark;
  if(/جبل|بركان|بحيرة|نهر|جزيرة|وادي|دلتا/.test(t))             return _G_TYPES.natural;
  return _G_TYPES.city;
}

/* ── math ── */
function _ghav(la1,lo1,la2,lo2){
  const R=6371,r=x=>x*Math.PI/180;
  const a=Math.sin(r(la2-la1)/2)**2+Math.cos(r(la1))*Math.cos(r(la2))*Math.sin(r(lo2-lo1)/2)**2;
  return Math.round(R*2*Math.asin(Math.sqrt(a)));
}
function _gscore(km,max){return Math.max(0,Math.round(max*Math.exp(-km/3000)));}

/* ── pin element ── */
function _gMkPin(color, size, label){
  const wrap=document.createElement('div');
  wrap.style.cssText='pointer-events:none;display:flex;flex-direction:column;align-items:center;';
  if(label){
    const lbl=document.createElement('div');
    lbl.textContent=label;
    lbl.style.cssText=`white-space:nowrap;font-size:11px;font-weight:800;
      font-family:'Cairo',sans-serif;background:rgba(6,6,18,.92);
      border:1.5px solid ${color}99;border-radius:7px;
      padding:3px 10px;color:#fff;margin-bottom:3px;
      box-shadow:0 2px 10px rgba(0,0,0,.5);
      animation:g-pin-pop .5s cubic-bezier(.34,1.56,.64,1) both;`;
    wrap.appendChild(lbl);
  }
  const head=document.createElement('div');
  head.style.cssText=`width:${size}px;height:${size}px;border-radius:50%;
    background:${color};border:3px solid rgba(255,255,255,.95);
    box-shadow:0 0 0 2px ${color},0 3px 12px rgba(0,0,0,.6),0 0 28px ${color}aa;
    animation:g-pin-pop .5s cubic-bezier(.34,1.56,.64,1) both;flex-shrink:0;`;
  const spike=document.createElement('div');
  spike.style.cssText=`width:4px;height:22px;margin-top:-2px;flex-shrink:0;
    background:linear-gradient(to bottom,${color},transparent);border-radius:0 0 4px 4px;`;
  wrap.appendChild(head);wrap.appendChild(spike);
  return wrap;
}

/* ── map init ── */
function _gInitMap(){
  if(_map) return;
  if(typeof maplibregl === 'undefined'){
    setTimeout(_gInitMap, 100);
    return;
  }
  _map=new maplibregl.Map({
    container:'globe-el',
    style:'https://tiles.openfreemap.org/styles/bright',
    center:[20,20],zoom:1.5,
    projection:{type:'globe'},
    attributionControl:false,pitchWithRotate:false
  });
  _map.on('style.load',()=>{
    try {
      if(typeof _map.setFog === 'function'){
        _map.setFog({color:'rgba(8,8,22,1)','high-color':'rgba(18,18,50,1)',
          'horizon-blend':0.05,'space-color':'rgba(4,4,14,1)','star-intensity':0.8});
      }
    } catch(e){ console.warn('setFog not supported:', e); }
    _mapReady=true;
  });
  _map.on('click',e=>_gClick(e.lngLat.lat,e.lngLat.lng));
  _map.addControl(new maplibregl.NavigationControl({showCompass:false}),'bottom-right');
  _gResize();
  window.addEventListener('resize',_gResize);
}

function _gResize(){
  if(!_map) return;
  const tp=document.getElementById('g-top-panel');
  const tH=tp?tp.offsetHeight:0;
  const el=document.getElementById('globe-el');
  if(el) el.style.height=(window.innerHeight-tH)+'px';
  _map.resize();
}

function _gClearMap(){
  _gMarkers.forEach(m=>m.remove());_gMarkers=[];
  _gClearCanvas();
  for(let i=0;i<_gArcId;i++){
    ['g-arc-lyr-','g-arc-glow-'].forEach(p=>{
      try{if(_map.getLayer(p+i))_map.removeLayer(p+i);}catch(e){}
    });
    try{if(_map.getSource('g-arc-src-'+i))_map.removeSource('g-arc-src-'+i);}catch(e){}
  }
  _gArcId=0;
}

/* ── canvas line overlay ─────────────────────────────────
   رسم الخط على canvas فوق الخريطة مباشرة — يشتغل مع globe
──────────────────────────────────────────────────────── */
let _gCanvas = null, _gCtx = null, _gLineData = null, _gRafId = null, _gMoveHandler = null;

function _gInitCanvas() {
  if (_gCanvas) return;
  const mapEl = document.getElementById('globe-el');
  _gCanvas = document.createElement('canvas');
  _gCanvas.style.cssText = 'position:absolute;top:0;left:0;pointer-events:none;z-index:5;';
  mapEl.appendChild(_gCanvas);
  _gCtx = _gCanvas.getContext('2d');
}

function _gResizeCanvas() {
  if (!_gCanvas) return;
  const mapEl = document.getElementById('globe-el');
  _gCanvas.width  = mapEl.offsetWidth;
  _gCanvas.height = mapEl.offsetHeight;
}

function _gClearCanvas() {
  if (_gRafId) { cancelAnimationFrame(_gRafId); _gRafId = null; }
  // Remove move listener
  if (_gMoveHandler && _map) { _map.off('move', _gMoveHandler); _gMoveHandler = null; }
  if (_gCtx && _gCanvas) _gCtx.clearRect(0, 0, _gCanvas.width, _gCanvas.height);
  _gLineData = null;
}

function _gProj(lng, lat) {
  try { const p = _map.project([lng, lat]); return {x:p.x, y:p.y}; }
  catch(e) { return null; }
}

function _gGreatCircle(fromLat, fromLng, toLat, toLng, steps) {
  const pts = [];
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    pts.push([fromLng+(toLng-fromLng)*t, fromLat+(toLat-fromLat)*t]);
  }
  return pts;
}

// Single draw call — reads progress from _gLineData
function _gDraw() {
  if (!_gCtx || !_gLineData || !_gCanvas) return;
  const {pts, color, progress, distLabel} = _gLineData;

  _gResizeCanvas();
  _gCtx.clearRect(0, 0, _gCanvas.width, _gCanvas.height);

  const end = Math.floor(progress * (pts.length - 1));
  if (end < 1) return;

  const screenPts = pts.slice(0, end + 1)
    .map(([lng,lat]) => _gProj(lng, lat))
    .filter(Boolean);

  if (screenPts.length < 2) return;

  // glow
  _gCtx.save();
  _gCtx.strokeStyle = color; _gCtx.lineWidth = 12;
  _gCtx.globalAlpha = 0.18; _gCtx.shadowColor = color; _gCtx.shadowBlur = 14;
  _gCtx.setLineDash([]);
  _gCtx.beginPath();
  screenPts.forEach((p,i) => i===0 ? _gCtx.moveTo(p.x,p.y) : _gCtx.lineTo(p.x,p.y));
  _gCtx.stroke();
  _gCtx.restore();

  // dashed line
  _gCtx.save();
  _gCtx.strokeStyle = color; _gCtx.lineWidth = 2.5;
  _gCtx.globalAlpha = 0.92; _gCtx.setLineDash([8,5]);
  _gCtx.lineDashOffset = -(progress * 40);
  _gCtx.beginPath();
  screenPts.forEach((p,i) => i===0 ? _gCtx.moveTo(p.x,p.y) : _gCtx.lineTo(p.x,p.y));
  _gCtx.stroke();
  _gCtx.restore();

  // distance badge (appears when line finishes)
  if (progress >= 1 && distLabel) {
    const mid = screenPts[Math.floor(screenPts.length / 2)];
    if (mid) {
      _gCtx.font = 'bold 12px Cairo, sans-serif';
      const tw = _gCtx.measureText(distLabel).width;
      const bw = tw + 22, bh = 24, br = 12;
      const bx = mid.x - bw/2, by = mid.y - bh/2 - 18;
      _gCtx.save();
      _gCtx.globalAlpha = 0.92;
      _gCtx.fillStyle = 'rgba(6,6,18,.90)';
      _gCtx.strokeStyle = color; _gCtx.lineWidth = 1.5;
      _gCtx.beginPath(); _gCtx.roundRect(bx,by,bw,bh,br);
      _gCtx.fill(); _gCtx.stroke();
      _gCtx.fillStyle = '#fff'; _gCtx.textAlign = 'center'; _gCtx.textBaseline = 'middle';
      _gCtx.fillText(distLabel, mid.x, by + bh/2);
      _gCtx.restore();
    }
  }
}

function _gAnimateLine(fromLat, fromLng, toLat, toLng, color, km, onDone) {
  if (!_map) { onDone && onDone(); return; }
  _gInitCanvas();
  _gResizeCanvas();

  // Cancel any previous animation + listener
  if (_gRafId) { cancelAnimationFrame(_gRafId); _gRafId = null; }
  if (_gMoveHandler) { _map.off('move', _gMoveHandler); _gMoveHandler = null; }

  const pts = _gGreatCircle(fromLat, fromLng, toLat, toLng, 100);
  _gLineData = {pts, color, progress:0, distLabel: km.toLocaleString('ar-EG')+' كم'};

  const DURATION = 950;
  const start = performance.now();
  let done = false;

  // Single RAF loop — handles both progress update AND drawing
  function tick(now) {
    if (!_gLineData) return; // cleared externally
    const t = Math.min(1, (now - start) / DURATION);
    const ease = t < 0.5 ? 2*t*t : 1 - Math.pow(-2*t+2, 2)/2;
    _gLineData.progress = ease;
    _gDraw();
    if (t < 1) {
      _gRafId = requestAnimationFrame(tick);
    } else {
      _gRafId = null;
      if (!done) {
        done = true;
        // After animation: redraw on every map move so line stays glued
        _gMoveHandler = () => { if (_gLineData) _gDraw(); };
        _map.on('move', _gMoveHandler);
        onDone && setTimeout(onDone, 150);
      }
    }
  }

  _gRafId = requestAnimationFrame(tick);
}

/* ── distance badge on map ── */
function _gAddDistBadge(midLat,midLng,km,color){
  const el=document.createElement('div');
  el.textContent=km.toLocaleString('ar-EG')+' كم';
  el.style.cssText=`
    font-family:'Cairo',sans-serif;font-size:12px;font-weight:900;color:#fff;
    background:rgba(8,8,20,.82);border:1.5px solid ${color};border-radius:14px;
    padding:4px 14px;white-space:nowrap;pointer-events:none;
    box-shadow:0 2px 14px rgba(0,0,0,.5),0 0 14px ${color}55;
    opacity:0;transform:translate(-50%,-50%) scale(.5) translateY(10px);
    transition:opacity .5s ease,transform .5s cubic-bezier(.34,1.56,.64,1);
  `;
  const m=new maplibregl.Marker({element:el,anchor:'center'}).setLngLat([midLng,midLat]).addTo(_map);
  _gMarkers.push(m);
  requestAnimationFrame(()=>{
    el.style.opacity='1';
    el.style.transform='translate(-50%,-50%) scale(1) translateY(0)';
  });
}

/* ── fit map to both pins ── */
function _gFitBoth(lat1,lng1,lat2,lng2){
  const minLng=Math.min(lng1,lng2),maxLng=Math.max(lng1,lng2);
  const minLat=Math.min(lat1,lat2),maxLat=Math.max(lat1,lat2);
  const padLng=(maxLng-minLng)*0.35+2;
  const padLat=(maxLat-minLat)*0.35+2;
  _map.fitBounds(
    [[minLng-padLng,minLat-padLat],[maxLng+padLng,maxLat+padLat]],
    {duration:1800,essential:true}
  );
}

/* ── open round ── */
function openGlobeRound(q,catIdx,qIdx,btnEl){
  SFX.play('open');
  const teamNum=state.currentTurn||1;
  const teamColor=teamNum===1?'#4f8ef7':'#f7614f';
  const teamName=state.teams[teamNum]?.name||('فريق '+teamNum);
  _gState={active:true,timerGoing:false,q,catIdx,qIdx,btnEl,teamNum,teamColor,teamName,guessLat:null,guessLng:null,_score:0,_selectedPlayer:null};

  // Set state.currentQ so double detection and power cleanup work
  const isDouble = !!(state.doubleInfo && state.doubleInfo.cat_index===catIdx && state.doubleInfo.q_index===qIdx);
  state.currentQ = {catIndex:catIdx, qIndex:qIdx, q, cat:state.gameData[catIdx], isDouble, btnEl, isFog:false, bombPenaltyApplied: false};

  const bp=document.getElementById('g-bottom-panel');
  bp.classList.remove('open');
  document.getElementById('g-globe-overlay').style.display='flex';
  document.getElementById('g-hint').style.opacity='1';
  document.getElementById('g-top-panel').style.opacity='1';

  const qt=_gType(q);
  document.getElementById('g-q-text').textContent=q.q;
  document.getElementById('g-pts-badge').textContent=q.points+' نقطة';
  const tb=document.getElementById('g-type-badge');
  tb.textContent=qt.icon+' '+qt.label;
  tb.style.color=qt.color;tb.style.borderColor=qt.color+'66';tb.style.background=qt.color+'22';

  // team bar
  const bar=document.getElementById('g-team-bar');
  bar.style.borderLeftColor=teamColor;
  document.getElementById('g-team-label').textContent=teamName;
  document.getElementById('g-team-label').style.color=teamColor;
  document.getElementById('g-team-pts').textContent=(state.scores[teamNum]||0)+' نقطة';

  _gResetTimer();
  document.getElementById('g-start-btn-wrap').style.display='flex';
  document.getElementById('g-timer-wrap').style.opacity='0.35';

  if(!_map){
    _gInitMap();
    const w=setInterval(()=>{if(_mapReady){clearInterval(w);_gResize();}},120);
  } else {
    _gClearMap();
    if(_mapReady) _map.flyTo({center:[20,20],zoom:1.5,duration:600});
    _gResize();
  }
}

/* ── manual timer ── */
function gStartTimer(){
  if(_gState.timerGoing||!_gState.active) return;
  _gState.timerGoing=true;
  document.getElementById('g-start-btn-wrap').style.display='none';
  document.getElementById('g-timer-wrap').style.opacity='1';
  _gRunTimer(60,_gState.teamColor);
}
function _gResetTimer(){
  _gClearTimer();
  const arc=document.getElementById('g-t-arc'),num=document.getElementById('g-t-num');
  if(arc){arc.style.stroke='#4f8ef7';arc.style.strokeDashoffset='0';}
  if(num){num.textContent='60';num.style.color='var(--text)';}
}
function _gRunTimer(secs,color){
  let left=secs;
  const arc=document.getElementById('g-t-arc'),num=document.getElementById('g-t-num');
  arc.style.stroke=color;arc.style.strokeDashoffset='0';
  num.style.color='var(--text)';num.textContent=secs;
  _gTimerIv=setInterval(()=>{
    left--;
    num.textContent=left;
    arc.style.strokeDashoffset=_G_CIRC*(1-left/secs);
    if(left<=8){arc.style.stroke='#ef4444';num.style.color='#ef4444';}
    if(left<=0){
      _gClearTimer();
      if(_gState.active){const ctr=_map.getCenter();_gClick(ctr.lat,ctr.lng);}
    }
  },1000);
}
function _gClearTimer(){if(_gTimerIv){clearInterval(_gTimerIv);_gTimerIv=null;}}

/* ── place pin → cinematic reveal ── */
function _gClick(lat,lng){
  if(!_gState.active) return;
  _gState.active=false;_gClearTimer();
  const{q,teamColor,teamName}=_gState;
  _gState.guessLat=lat;_gState.guessLng=lng;

  // team pin
  _gMarkers.push(new maplibregl.Marker({element:_gMkPin(teamColor,22,teamName),anchor:'bottom'}).setLngLat([lng,lat]).addTo(_map));
  document.getElementById('g-hint').style.opacity='0';
  document.getElementById('g-start-btn-wrap').style.display='none';

  const km=_ghav(lat,lng,q.lat,q.lng);
  const score=_gscore(km,q.points);
  _gState._score=score;

  // ── STEP 1: fit map to show both pins ──
  _gFitBoth(lat,lng,q.lat,q.lng);

  // ── STEP 2: after map settles, drop correct pin ──
  setTimeout(()=>{
    _gMarkers.push(new maplibregl.Marker({element:_gMkPin('#00d4aa',28,'📍 '+q.city_ar),anchor:'bottom'}).setLngLat([q.lng,q.lat]).addTo(_map));

    // ── STEP 3: animate line (canvas) + distance badge ──
    setTimeout(()=>{
      _gAnimateLine(lat,lng,q.lat,q.lng,teamColor,km,()=>{
        // ── STEP 4: slide up panel ──
        setTimeout(()=>_gShowPanel(km,score),400);
      });
    },500);
  },1900);
}

/* ── bottom panel ── */
function _gShowPanel(km,score){
  const{q,teamColor,teamName}=_gState;
  const pct=Math.round((score/q.points)*100);
  let msg='',mc='#7a7a9a';
  if(pct===100){msg='🎯 مثالي تماماً!';mc='#00d4aa';}
  else if(pct>=75){msg='🔥 قريب جداً!';mc='#00d4aa';}
  else if(pct>=40){msg='👍 مش بعيد';mc='#f59e0b';}
  else if(pct>0){msg='😅 بعيد نوعاً ما';mc='#f97316';}
  else{msg='❌ بعيد جداً';mc='#ef4444';}

  document.getElementById('g-rev-answer').textContent=q.a||q.city_ar;
  document.getElementById('g-rev-dist-txt').textContent=km.toLocaleString('ar-EG')+' كم';
  document.getElementById('g-rev-result-txt').textContent=msg;
  document.getElementById('g-rev-result-txt').style.color=mc;
  document.getElementById('g-rev-result-pill').style.borderColor=mc+'66';
  document.getElementById('g-rev-score-num').textContent='+'+score;
  document.getElementById('g-rev-score-num').style.color=score>0?'var(--gold)':'#7a7a9a';

  const bar=document.getElementById('g-rev-bar-fill');
  bar.style.width='0%';
  bar.style.background=pct>60?'#00d4aa':pct>25?'#f59e0b':'#ef4444';
  setTimeout(()=>{bar.style.width=pct+'%';},80);

  _gBuildPlayers(_gState.teamNum,teamColor);

  const bp=document.getElementById('g-bottom-panel');
  bp.classList.add('open');

  SFX.play('score');
  flashScreen(pct>=60?'var(--accent3)':pct>0?'var(--gold)':'var(--accent2)');
}

function _gBuildPlayers(teamNum, teamColor){
  const container = document.getElementById('g-player-btns');
  container.innerHTML = '';

  // nobody button
  const nobody = document.createElement('button');
  nobody.textContent = '🚫'; nobody.title = 'لا أحد';
  nobody.className = 'g-pbtn';
  nobody.onclick = () => _gSel(nobody, null, 0);
  container.appendChild(nobody);

  // Show players of the answering team (both teams if needed)
  // If dictator was used, show all teams
  const teamsToShow = [teamNum];

  teamsToShow.forEach(t => {
    const tColor = t === 1 ? '#4f8ef7' : '#f7614f';
    (state.teams[t]?.players || []).forEach(p => {
      // Hide muted player
      if (state.mutedPlayer && state.mutedPlayer.playerName === p && state.mutedPlayer.team === t) {
        const muted = document.createElement('button');
        muted.className = 'g-pbtn';
        muted.textContent = `🤐 ${p}`;
        muted.style.opacity = '0.35';
        muted.style.cursor = 'not-allowed';
        container.appendChild(muted);
        return;
      }
      const btn = document.createElement('button');
      btn.textContent = p;
      btn.className = 'g-pbtn';
      btn.onclick = () => _gSel(btn, p, t, tColor);
      container.appendChild(btn);
    });
  });

  document.getElementById('g-confirm-btn').disabled = true;
}

function _gSel(btn, playerName, team, color){
  document.querySelectorAll('.g-pbtn').forEach(b => b.classList.remove('g-pbtn-sel'));
  btn.classList.add('g-pbtn-sel');
  const c = color || (team > 0 ? _gState.teamColor : '#6b7280');
  btn.style.setProperty('--sel-color', c);
  _gState._selectedPlayer = {playerName, team};
  document.getElementById('g-confirm-btn').disabled = false;
}

/* ── confirm with full powers ── */
function gConfirmScore(){
  const {catIdx, qIdx, btnEl, _score, _selectedPlayer} = _gState;
  const sel = _selectedPlayer || {playerName:null, team:0};
  const ap  = state.activePower;

  // Build currentQ shape so cleanup code works
  const isDouble = state.doubleInfo &&
    state.doubleInfo.cat_index === catIdx &&
    state.doubleInfo.q_index  === qIdx;
  state.currentQ = {
    catIndex: catIdx, qIndex: qIdx,
    q: _gState.q, cat: state.gameData[catIdx],
    isDouble, btnEl, isFog: false
  };

  // Base score = proximity score (already calculated), apply double
  let basePts = isDouble ? _score * 2 : _score;
  let skipTurnSwitch = false;
  const winner = sel.team > 0 && sel.playerName
    ? {playerName: sel.playerName, team: sel.team}
    : {playerName: null, team: 0};

  // ── Apply active powers ──

  // DEADLY: scale by remaining timer (globe has own 60s timer)
  if (ap && ap.type === 'deadly') {
    const tLeft = typeof state.deadlyTimeLeft === 'number' ? state.deadlyTimeLeft : 60;
    basePts = Math.max(0, Math.round(basePts * (tLeft / 60)));
    state.deadlyCountdownActive = false;
  }

  // RED CARD
  if (ap && ap.type === 'red') {
    basePts = 0;
    showToast('🟥 الكارت الأحمر — تم إلغاء النقاط!', 'var(--card-red)');
    flashScreen('var(--card-red)');
  }

  // YELLOW CARD
  if (ap && ap.type === 'yellow') {
    basePts = Math.floor(basePts / 2);
  }

  // BOMB — disabled for globe (globe always gives points, bomb needs a wrong answer)
  if (ap && ap.type === 'bomb') {
    showToast('💣 القنبلة لا تعمل مع الجلوب! هترجع للفريق', '#f59e0b');
    state.powers[ap.team].bomb = false;
    state.activePower = null;
    updatePowerBanners();
    refreshBoardPowers();
  }

  // Award points & track player
  if (winner.team > 0 && winner.playerName) {
    state.scores[winner.team] = (state.scores[winner.team]||0) + basePts;

    // HOLE: deduct from other team
    if (ap && ap.type === 'hole' && winner.team === ap.team) {
      const otherTeam = winner.team === 1 ? 2 : 1;
      const deduct = isDouble ? _gState.q.points * 2 : _gState.q.points;
      state.scores[otherTeam] = Math.max(0, (state.scores[otherTeam]||0) - deduct);
      flashScreen('var(--hole)');
      spawnParticles(window.innerWidth/2, window.innerHeight/2, 'var(--hole)', 25);
      showToast(`🕳️ الحفرة — خُصم ${deduct} من ${state.teams[otherTeam].name}`, 'var(--hole)');
      animateScoreEl(otherTeam);
    }

    if (ap && ap.type === 'yellow')  showToast(`🟨 كارت أصفر — ${basePts} نقطة فقط`, 'var(--card-yellow)');
    if (ap && ap.type === 'deadly')  showToast(`⏳ العد القاتل — ${basePts} نقطة فقط`, '#dc2626');

    // EXTRA TURN
    if (ap && ap.type === 'extraTurn' && winner.team === ap.team) {
      skipTurnSwitch = true;
      showToast(`⚡ دور إضافي لـ ${state.teams[winner.team].name}!`, '#fbbf24');
      flashScreen('#fbbf24');
    }

    state.playerScores = state.playerScores || {};
    state.playerAnswers = state.playerAnswers || {};
    state.playerScores[winner.playerName] = (state.playerScores[winner.playerName]||0) + basePts;
    state.playerAnswers[winner.playerName] = (state.playerAnswers[winner.playerName]||0) + 1;

    document.getElementById('score-team1').textContent = state.scores[1];
    document.getElementById('score-team2').textContent = state.scores[2];
    animateScoreEl(winner.team);
    SFX.play('score');
    flashScreen(winner.team === 1 ? 'var(--team1)' : 'var(--team2)');
    updateMiniScore(winner.team);
    markBtnAnswered(btnEl, winner.team, winner.playerName);
    state.questionAnswers[`${catIdx}-${qIdx}`] = {team: winner.team, playerName: winner.playerName};
  } else {
    markBtnNobody(btnEl);
    state.questionAnswers[`${catIdx}-${qIdx}`] = {team: 0, playerName: null};
  }

  // Mark done & cleanup (same as confirmScore)
  state.gameData[catIdx].questions[qIdx].isDone = true;
  if (!skipTurnSwitch) state.currentTurn = state.currentTurn === 1 ? 2 : 1;
  state.mutedPlayer    = null;
  state.dictatorPending = null;
  state.deadlyCountdownActive = false;
  state.deadlyTimeLeft  = 60;
  state.activePower     = null;

  if (state.fogActive !== null) {
    state.fogActive = null;
    clearFogFromBoard();
  }

  saveGameState();
  updateTurnIndicator();
  updatePowerBanners();
  refreshBoardPowers();
  checkGameOver();

  // Close globe overlay
  const bp = document.getElementById('g-bottom-panel');
  bp.classList.remove('open');
  document.getElementById('g-globe-overlay').style.display = 'none';
}

/* ── CSS injection ── */
(()=>{
  const s=document.createElement('style');
  s.textContent=`
  @keyframes g-pin-pop{
    0%{opacity:0;transform:scale(.1) translateY(16px);}
    70%{transform:scale(1.15) translateY(-4px);}
    100%{opacity:1;transform:scale(1) translateY(0);}
  }
  #globe-el .maplibregl-canvas{cursor:crosshair!important;}
  #globe-el .maplibregl-ctrl-attrib{display:none!important;}
  #globe-el .maplibregl-ctrl-bottom-right{bottom:70px!important;}

  #g-bottom-panel{
    position:absolute;bottom:14px;left:50%;transform:translateX(-50%) translateY(120%);
    z-index:15;width:calc(100% - 28px);max-width:680px;
    transition:transform .42s cubic-bezier(.4,0,.2,1);
  }
  #g-bottom-panel.open{transform:translateX(-50%) translateY(0);}
  .g-bar-track{width:100%;height:6px;background:rgba(255,255,255,.1);border-radius:6px;overflow:hidden;}
  .g-bar-fill{height:100%;width:0%;border-radius:6px;transition:width 1.5s cubic-bezier(.4,0,.2,1);}

  /* player buttons — same style as answer pill */
  .g-pbtn{
    padding:6px 14px;
    border:1.5px solid rgba(255,255,255,.25);
    border-radius:22px;
    background:rgba(6,8,22,.88);
    color:#e8e8f0;
    font-family:'Cairo',sans-serif;font-size:12px;font-weight:700;
    cursor:pointer;transition:all .2s;white-space:nowrap;flex-shrink:0;
    backdrop-filter:blur(10px);
    box-shadow:0 2px 8px rgba(0,0,0,.4);
  }
  .g-pbtn:hover{border-color:var(--accent);color:#fff;background:rgba(108,99,255,.18);}
  .g-pbtn.g-pbtn-sel{
    background:rgba(6,8,22,.92);
    border-color:var(--sel-color,var(--accent));
    border-width:2px;
    color:var(--sel-color,var(--accent));
    font-weight:900;
    box-shadow:0 0 12px color-mix(in srgb,var(--sel-color,var(--accent)) 40%,transparent);
  }
  /* start button */
  #g-start-btn{
    display:flex;align-items:center;gap:7px;
    padding:9px 24px;border:none;border-radius:22px;
    background:linear-gradient(135deg,#00d4aa,#00a88a);
    color:#fff;font-family:'Cairo';font-size:14px;font-weight:900;
    cursor:pointer;box-shadow:0 3px 16px rgba(0,212,170,.45);
    transition:all .25s;
  }
  #g-start-btn:hover{transform:translateY(-2px);box-shadow:0 6px 24px rgba(0,212,170,.55);}
  /* confirm button */
  #g-confirm-btn{
    padding:8px 22px;border:none;border-radius:20px;
    background:linear-gradient(135deg,var(--accent),#8b83ff);
    color:#fff;font-family:'Cairo';font-size:13px;font-weight:800;
    cursor:pointer;transition:all .22s;white-space:nowrap;flex-shrink:0;
    box-shadow:0 3px 14px rgba(108,99,255,.4);
  }
  #g-confirm-btn:disabled{opacity:.25;cursor:not-allowed;transform:none!important;box-shadow:none;}
  #g-confirm-btn:not(:disabled):hover{transform:translateY(-1px);filter:brightness(1.12);}
  `;
  document.head.appendChild(s);
})();

// ════════════════════════════════════════════════════════
// GOAL SORT — State & Logic
// ════════════════════════════════════════════════════════
const gsState = { order:[], revealed:false, dragEl:null, origIdx:null, earnedPts:0, correctCount:0, totalCount:0 };

function setupGoalSort(q) {
  const ui = document.getElementById('goal-sort-ui');
  if (!ui) return;
  gsState.revealed = false;
  gsState.order    = q.goals.map((_,i) => i);
  document.getElementById('gs-title').textContent       = q.match_info?.title       || '';
  document.getElementById('gs-competition').textContent = q.match_info?.competition  || '';
  document.getElementById('gs-score').textContent       = q.match_info?.score ? `النتيجة: ${q.match_info.score}` : '';
  const res = document.getElementById('gs-result');
  res.className = ''; res.style.display = 'none';
  gsRenderCards(q);
}

function gsRenderCards(q) {
  const list = document.getElementById('gs-list');
  list.innerHTML = '';
  gsState.order.forEach((goalIdx, pos) => {
    const goal = q.goals[goalIdx];
    const tc   = goal.is_home ? '#4f8ef7' : '#f7614f';
    const bg   = goal.is_home ? 'rgba(79,142,247,.15)' : 'rgba(247,97,79,.15)';
    const border = goal.is_home ? 'rgba(79,142,247,.35)' : 'rgba(247,97,79,.35)';
    const card = document.createElement('div');
    card.className       = 'gs-card';
    card.dataset.goalIdx = goalIdx;
    card.dataset.pos     = pos;
    card.innerHTML = `
      <div class="gs-handle" title="اسحب">
        <span class="gs-handle-dot"></span><span class="gs-handle-dot"></span>
        <span class="gs-handle-dot"></span><span class="gs-handle-dot"></span>
        <span class="gs-handle-dot"></span><span class="gs-handle-dot"></span>
      </div>
      <div class="gs-rank">${pos + 1}</div>
      <div class="gs-info">
        <div class="gs-scorer">⚽ ${goal.scorer}</div>
        ${goal.assister ? `<div class="gs-assister">🎯 ${goal.assister}</div>` : ''}
        <span class="gs-team-badge" style="background:${bg};color:${tc};border:1px solid ${border};">${goal.team}</span>
      </div>
      <div class="gs-minute" id="gs-min-${goalIdx}">??'</div>`;
    gsDragBind(card);
    list.appendChild(card);
  });
}

function gsDragBind(card) {
  card.addEventListener('pointerdown', e => {
    if (gsState.revealed) return;
    e.preventDefault();
    gsState.dragEl  = card;
    gsState.origIdx = parseInt(card.dataset.pos);
    card.classList.add('gs-dragging');
    card.setPointerCapture(e.pointerId);

    // درو placeholder
    let placeholder = document.createElement('div');
    placeholder.className = 'gs-card';
    placeholder.style.cssText = 'border-style:dashed;border-color:rgba(108,99,255,.3);background:rgba(108,99,255,.04);opacity:.5;pointer-events:none;height:' + card.offsetHeight + 'px;';
    placeholder.dataset.isPlaceholder = '1';

    let autoScrollId = null;
    const list = document.getElementById('gs-list');

    const onMove = ev => {
      ev.preventDefault();
      list.querySelectorAll('.gs-card:not(.gs-dragging):not([data-is-placeholder])').forEach(c => c.classList.remove('gs-over'));

      // auto-scroll
      const margin = 80;
      const listRect = list.closest('.modal-box, .modal-content, .q-content') || document.body;
      const scrollEl = card.closest('[style*="overflow"]') || document.querySelector('.modal-content') || document.querySelector('.modal-box') || document.body;
      const vy = ev.clientY;
      if (vy < margin) {
        if (!autoScrollId) autoScrollId = setInterval(() => { scrollEl.scrollTop -= 6; }, 16);
      } else if (vy > window.innerHeight - margin) {
        if (!autoScrollId) autoScrollId = setInterval(() => { scrollEl.scrollTop += 6; }, 16);
      } else {
        clearInterval(autoScrollId); autoScrollId = null;
      }

      // حدد المكان
      let newPos = gsState.order.length;
      const others = [...list.querySelectorAll('.gs-card:not(.gs-dragging):not([data-is-placeholder])')];
      for (const c of others) {
        const r = c.getBoundingClientRect();
        if (ev.clientY < r.top + r.height / 2) { newPos = parseInt(c.dataset.pos); break; }
      }
      const t = list.querySelector(`.gs-card[data-pos="${newPos}"]:not(.gs-dragging)`);
      if (t) { t.classList.add('gs-over'); t.before(placeholder); }
      else list.appendChild(placeholder);
    };

    const onUp = ev => {
      clearInterval(autoScrollId);
      card.removeEventListener('pointermove', onMove);
      card.removeEventListener('pointerup',   onUp);
      card.removeEventListener('pointercancel', onUp);
      list.querySelectorAll('.gs-card').forEach(c => c.classList.remove('gs-over'));
      if (placeholder.parentNode) placeholder.parentNode.removeChild(placeholder);
      card.classList.remove('gs-dragging');

      let newPos = gsState.order.length;
      const others = [...list.querySelectorAll('.gs-card:not(.gs-dragging)')];
      for (const c of others) {
        const r = c.getBoundingClientRect();
        if (ev.clientY < r.top + r.height / 2) { newPos = parseInt(c.dataset.pos); break; }
      }
      if (newPos > gsState.origIdx) newPos--;
      if (newPos !== gsState.origIdx) {
        const moved = gsState.order.splice(gsState.origIdx, 1)[0];
        gsState.order.splice(newPos, 0, moved);
      }
      gsState.dragEl = null;
      gsRenderCards(state.currentQ.q);
    };

    card.addEventListener('pointermove', onMove, { passive: false });
    card.addEventListener('pointerup',   onUp);
    card.addEventListener('pointercancel', onUp);
  }, { passive: false });
}

async function gsReveal() {
  if (gsState.revealed) return;
  gsState.revealed = true;
  const q            = state.currentQ.q;
  const correctOrder = q.correct_order;
  const list         = document.getElementById('gs-list');

  // 1. كشف الدقائق واحدة واحدة
  for (const card of list.querySelectorAll('.gs-card')) {
    await new Promise(r => setTimeout(r, 200));
    const gIdx = parseInt(card.dataset.goalIdx);
    const el   = document.getElementById(`gs-min-${gIdx}`);
    if (el) { el.textContent = `${q.goals[gIdx].minute}'`; el.classList.add('gs-revealed'); }
  }
  await new Promise(r => setTimeout(r, 350));

  // 2. تلوين صح / غلط
  let correct = 0;
  gsState.order.forEach((goalIdx, pos) => {
    const card = list.querySelector(`.gs-card[data-goal-idx="${goalIdx}"]`);
    if (!card) return;
    if (correctOrder[pos] === goalIdx) { card.classList.add('gs-correct'); correct++; }
    else card.classList.add('gs-wrong');
  });
  await new Promise(r => setTimeout(r, 500));

  // 3. FLIP animation
  const cardEls     = [...list.querySelectorAll('.gs-card')];
  const beforeRects = cardEls.map(c => c.getBoundingClientRect());
  correctOrder.forEach(gi => {
    const c = list.querySelector(`.gs-card[data-goal-idx="${gi}"]`);
    if (c) list.appendChild(c);
  });
  cardEls.forEach(c => {
    const oldRect = beforeRects[cardEls.indexOf(c)];
    if (!oldRect) return;
    const dy = oldRect.top - c.getBoundingClientRect().top;
    if (Math.abs(dy) > 2) {
      c.style.transform = `translateY(${dy}px)`;
      c.classList.add('gs-moving');
      void c.offsetHeight;
      c.style.transform = '';
    }
  });
  setTimeout(() => {
    cardEls.forEach(c => c.classList.remove('gs-moving'));
    [...list.querySelectorAll('.gs-card')].forEach((c, i) => {
      const rk = c.querySelector('.gs-rank');
      if (!rk) return;
      rk.textContent = i + 1;
      rk.style.background  = '#1b5e20';
      rk.style.color       = '#a6e3a1';
      rk.style.borderColor = '#00d4aa';
    });
  }, 600);

  // 4. حساب النقاط النسبية
  const n        = correctOrder.length;
  const basePts  = state.currentQ.isDouble ? q.points * 2 : q.points;
  const earnedPts = correct === 0 ? 0 : Math.round((correct / n) * basePts);
  gsState.earnedPts    = earnedPts;
  gsState.correctCount = correct;
  gsState.totalCount   = n;

  // 5. نتيجة
  await new Promise(r => setTimeout(r, 750));
  const res = document.getElementById('gs-result');
  if (correct === n) {
    res.className   = 'gs-full-correct';
    res.textContent = `🎉 ترتيب صح 100%! +${earnedPts} نقطة`;
    if (typeof spawnParticles === 'function') spawnParticles(window.innerWidth/2, window.innerHeight/2, '#ffd700', 50);
    if (typeof SFX !== 'undefined') SFX.play('fanfare');
  } else if (correct > 0) {
    res.className   = 'gs-partial';
    res.textContent = `👏 صح ${correct} من ${n} — +${earnedPts} نقطة`;
    if (typeof SFX !== 'undefined') SFX.play('double');
  } else {
    res.className   = 'gs-all-wrong';
    res.textContent = `❌ مفيش إجابة صح — 0 نقطة`;
    if (typeof SFX !== 'undefined') SFX.play('nobody');
  }

  // 6. إظهار scoring بعد ثانية
  setTimeout(() => gsShowScoring(earnedPts), 900);
}

function gsShowScoring(pts) {
  document.getElementById('goal-sort-ui').style.display = 'none';
  document.getElementById('answer-text').textContent = state.currentQ.q.answer || state.currentQ.q.a || '';
  document.getElementById('answer-section').classList.add('visible');

  // إخفاء عناصر غير ضرورية
  const redPowers = document.getElementById('powers-red');
  if (redPowers) redPowers.style.display = 'none';
  const nobodyBtn = document.querySelector('.btn-nobody');
  if (nobodyBtn) nobodyBtn.style.display = 'none';

  // فريق الدور فقط
  const cur = state.currentTurn;
  const t1  = document.querySelector('.scoring-team-col.t1');
  const t2  = document.querySelector('.scoring-team-col.t2');
  if (t1) t1.style.display = cur === 1 ? 'block' : 'none';
  if (t2) t2.style.display = cur === 2 ? 'block' : 'none';

  // badge
  const badge = document.getElementById('modal-pts-badge');
  if (badge) {
    badge.textContent      = pts > 0 ? `+${pts} نقطة 🎯` : '0 نقطة ❌';
    badge.style.background = pts > 0 ? 'rgba(0,212,170,.2)'   : 'rgba(239,68,68,.15)';
    badge.style.color      = pts > 0 ? '#00d4aa'              : '#ef4444';
  }

  // زرار التأكيد
  const confirmBtn = document.getElementById('btn-confirm');
  if (confirmBtn) {
    confirmBtn.textContent = pts > 0 ? `✓ إضافة ${pts} نقطة` : '✓ إنهاء (0 نقطة)';
    confirmBtn.disabled    = false;
    confirmBtn.onclick     = () => gsConfirmScore(pts);
  }

  document.getElementById('scoring-section').classList.add('visible');
}

function gsConfirmScore(pts) {
  const cur = state.currentTurn;
  const q   = state.currentQ;

  if (pts > 0) {
    state.scores[cur] += pts;
    document.getElementById('score-team1').textContent = state.scores[1];
    document.getElementById('score-team2').textContent = state.scores[2];
    animateScoreEl(cur);
    const color = cur === 1 ? 'var(--team1)' : 'var(--team2)';
    flashScreen(color);
    spawnParticles(window.innerWidth/2, window.innerHeight/2, color, 30);
    SFX.play('score');
    updateMiniScore(cur);
  }

  // إعادة العناصر للوضع الطبيعي
  const redPowers = document.getElementById('powers-red');
  if (redPowers) redPowers.style.display = '';
  const nobodyBtn = document.querySelector('.btn-nobody');
  if (nobodyBtn) nobodyBtn.style.display = '';
  const t1 = document.querySelector('.scoring-team-col.t1');
  const t2 = document.querySelector('.scoring-team-col.t2');
  if (t1) t1.style.display = '';
  if (t2) t2.style.display = '';
  const confirmBtn = document.getElementById('btn-confirm');
  if (confirmBtn) {
    confirmBtn.onclick     = () => confirmScore();
    confirmBtn.disabled    = true;
    confirmBtn.textContent = 'تأكيد وإضافة النقاط ✓';
  }

  // تسجيل السؤال
  state.gameData[q.catIndex].questions[q.qIndex].isDone = true;
  const key = `${q.catIndex}-${q.qIndex}`;
  state.questionAnswers[key] = { team: cur, playerName: null, pts };
  if (!q.isFog) {
    q.btnEl.classList.add('done', `done-t${cur}`);
    const label = gsState.correctCount === gsState.totalCount ? '✓' : `${gsState.correctCount}/${gsState.totalCount}`;
    q.btnEl.innerHTML = `<span class="q-btn-inner"><span class="q-btn-pts">${label}</span></span>`;
  }

  state.currentTurn = cur === 1 ? 2 : 1;
  state.activePower = null;
  state.mutedPlayer = null;

  saveGameState();
  updateTurnIndicator();
  updatePowerBanners();
  document.getElementById('q-modal').classList.remove('open');
  clearInterval(state.timerInterval);
  checkGameOver();
}

// ════════════════════════════════════════════════════════
// JERSEY NUMBER — فقرة أرقام القمصان
// ════════════════════════════════════════════════════════
function makeJerseySVG(color1, color2, accentColor, stripes, label) {
  const c1 = color1 || '#1a3a6e';
  const c2 = color2 || '#ffffff';
  const ac = accentColor || c2;

  // ألوان المناطق
  let bodyFill    = c1;
  let sleeveFill  = c2;
  let collarFill  = ac;

  // أنماط القميص
  let bodyPattern = '';
  let patternDef  = '';
  if (stripes === 'vertical') {
    patternDef = `<pattern id="jstripes" x="0" y="0" width="8" height="1" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="${c1}"/><rect x="4" width="4" height="1" fill="${c2}"/>
    </pattern>`;
    bodyFill = 'url(#jstripes)';
  } else if (stripes === 'horizontal') {
    patternDef = `<pattern id="jstripes" x="0" y="0" width="1" height="10" patternUnits="userSpaceOnUse">
      <rect width="1" height="5" fill="${c1}"/><rect y="5" width="1" height="5" fill="${c2}"/>
    </pattern>`;
    bodyFill = 'url(#jstripes)';
  } else if (stripes === 'diagonal') {
    patternDef = `<pattern id="jstripes" x="0" y="0" width="10" height="10" patternUnits="userSpaceOnUse">
      <line x1="0" y1="10" x2="10" y2="0" stroke="${c2}" stroke-width="4"/>
    </pattern>`;
    bodyFill = c1; bodyPattern = `<path class="jsvg-body" d="M8,13 L13,10 Q18,5 24,6 Q30,5 35,10 L40,13 L46,22 L35,24 L35,48 L13,48 L13,24 L2,22 Z" fill="url(#jstripes)" opacity=".7"/>`;
  }

  return `<svg viewBox="0 0 48 56" xmlns="http://www.w3.org/2000/svg" class="jn-jersey-svg">
  <defs>
    ${patternDef}
    <filter id="jglow"><feGaussianBlur stdDeviation="2" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <linearGradient id="jsheen" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="rgba(255,255,255,.15)"/>
      <stop offset="50%" stop-color="rgba(255,255,255,.04)"/>
      <stop offset="100%" stop-color="rgba(0,0,0,.1)"/>
    </linearGradient>
  </defs>
  <!-- shadow -->
  <ellipse cx="24" cy="54" rx="16" ry="3" fill="rgba(0,0,0,.35)"/>
  <!-- كم أيسر -->
  <path d="M2,22 L8,13 L16,11 L13,24 Z" fill="${sleeveFill}" opacity=".9"/>
  <!-- كم أيمن -->
  <path d="M46,22 L40,13 L32,11 L35,24 Z" fill="${sleeveFill}" opacity=".9"/>
  <!-- جسم القميص -->
  <path d="M8,13 L13,10 Q18,5 24,6 Q30,5 35,10 L40,13 L46,22 L35,24 L35,48 L13,48 L13,24 L2,22 Z" fill="${bodyFill}"/>
  ${bodyPattern}
  <!-- الياقة -->
  <path d="M18,6 Q24,11 30,6 Q27,3 24,3 Q21,3 18,6 Z" fill="${collarFill}"/>
  <!-- بريق -->
  <path d="M8,13 L13,10 Q18,5 24,6 Q30,5 35,10 L40,13 L46,22 L35,24 L35,48 L13,48 L13,24 L2,22 Z" fill="url(#jsheen)"/>
  <!-- اسم اللاعب -->
  ${label ? `<text x="24" y="44" text-anchor="middle" font-family="Cairo,sans-serif" font-size="4.5" font-weight="900" fill="${ac}" opacity=".85" letter-spacing="1">${label.toUpperCase().substring(0,12)}</text>` : ''}
</svg>`;
}

function setupJerseyNumber(q) {
  const ui = document.getElementById('jersey-number-ui');
  if (!ui) return;

  document.getElementById('jn-team-name').textContent   = q.player_info?.team   || q.match_info?.team || '';
  document.getElementById('jn-season').textContent      = q.player_info?.season || q.match_info?.season || '';

  const wrap = document.getElementById('jn-jersey-wrap');
  const color1 = q.player_info?.color1 || '#1a3a8c';
  const color2 = q.player_info?.color2 || '#ffffff';
  const accent = q.player_info?.accent || color2;
  const stripes= q.player_info?.stripes|| 'solid';
  const label  = q.player_info?.player_name_short || q.player_info?.player || '';

  wrap.innerHTML = makeJerseySVG(color1, color2, accent, stripes, label) +
    `<div class="jn-number-area" id="jn-num-display">?</div>`;
}

function revealJerseyNumber(q) {
  const numEl = document.getElementById('jn-num-display');
  if (!numEl) return;
  const num = q.answer || q.a || '?';
  numEl.textContent = num;
  numEl.classList.add('revealed');
  if (typeof SFX !== 'undefined') SFX.play('double');
  if (typeof spawnParticles === 'function')
    spawnParticles(window.innerWidth/2, window.innerHeight*0.45, '#ffd700', 35);
}

</script>{% endraw %}
<!-- ═══════════════════════════════════════════════════════
     GLOBE ROUND OVERLAY  v9
═══════════════════════════════════════════════════════ -->
<div id="g-globe-overlay" style="display:none;position:fixed;inset:0;z-index:1400;background:#04040e;flex-direction:column;">

  <!-- ─── TOP PANEL ─── -->
  <div id="g-top-panel" style="flex-shrink:0;background:rgba(6,6,18,.97);border-bottom:1px solid rgba(255,255,255,.07);padding:10px 16px;z-index:11;transition:opacity .4s;">
    <div style="display:flex;align-items:center;gap:10px;">

      <!-- team pill -->
      <div id="g-team-bar" style="display:flex;flex-direction:column;justify-content:center;padding:7px 14px;border-radius:12px;border-left:3px solid var(--team1);background:rgba(255,255,255,.04);min-width:95px;flex-shrink:0;transition:border-color .3s;">
        <div id="g-team-label" style="font-size:12px;font-weight:800;color:var(--team1);line-height:1.2;">فريق 1</div>
        <div id="g-team-pts" style="font-size:10px;color:#7a7a9a;margin-top:1px;">0 نقطة</div>
      </div>

      <!-- question -->
      <div style="flex:1;min-width:0;">
        <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin-bottom:5px;">
          <div id="g-pts-badge" style="background:rgba(255,215,0,.1);border:1px solid rgba(255,215,0,.3);color:var(--gold);border-radius:20px;padding:2px 11px;font-size:11px;font-weight:700;flex-shrink:0;">200 نقطة</div>
          <div id="g-type-badge" style="border-radius:20px;padding:2px 11px;font-size:11px;font-weight:700;border:1px solid #2a2a3e;color:#7a7a9a;flex-shrink:0;">📍 موقع</div>
        </div>
        <div id="g-q-text" style="font-size:16px;font-weight:800;color:#eeeef8;line-height:1.45;font-family:'Cairo',sans-serif;"></div>
      </div>
    </div>

    <!-- timer row -->
    <div style="display:flex;align-items:center;gap:10px;margin-top:9px;">

      <!-- circle timer -->
      <div id="g-timer-wrap" style="position:relative;width:46px;height:46px;flex-shrink:0;transition:opacity .3s;">
        <svg viewBox="0 0 46 46" style="width:46px;height:46px;transform:rotate(-90deg);">
          <circle cx="23" cy="23" r="20" fill="none" stroke="rgba(255,255,255,.07)" stroke-width="4"/>
          <circle id="g-t-arc" cx="23" cy="23" r="20" fill="none" stroke="#4f8ef7" stroke-width="4"
            stroke-linecap="round" stroke-dasharray="126" stroke-dashoffset="0"
            style="transition:stroke-dashoffset 1s linear,stroke .3s;"/>
        </svg>
        <div id="g-t-num" style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:900;transition:color .3s;">60</div>
      </div>

      <!-- start button -->
      <div id="g-start-btn-wrap" style="display:none;align-items:center;">
        <button id="g-start-btn" onclick="gStartTimer()">▶ ابدأ</button>
      </div>

      <!-- hint -->
      <div id="g-hint" style="flex:1;font-size:11px;color:#5a5a7a;transition:opacity .5s;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">
        🌍 اسحب للتدوير — اسكرول للزوم — اضغط لوضع PIN
      </div>
    </div>
  </div>

  <!-- ─── MAP ─── -->
  <div style="flex:1;position:relative;overflow:hidden;">
    <div id="globe-el" style="width:100%;height:100%;"></div>

    <!-- ─── REVEAL CARD (floats in center-bottom, doesn't cover map) ─── -->
    <div id="g-bottom-panel" style="pointer-events:none;">

      <div style="display:flex;flex-direction:column;gap:6px;pointer-events:all;">

        <!-- top row: answer pill + score bubble -->
        <div style="display:flex;align-items:center;gap:8px;justify-content:center;">

          <!-- answer -->
          <div style="background:rgba(6,8,22,.88);border:1.5px solid #00d4aa55;border-radius:22px;
               padding:6px 18px;backdrop-filter:blur(14px);
               display:flex;align-items:center;gap:8px;max-width:calc(100vw - 140px);">
            <span style="font-size:10px;color:#00d4aa;flex-shrink:0;">📍</span>
            <span id="g-rev-answer" style="font-size:15px;font-weight:900;color:#00d4aa;
              white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:55vw;"></span>
            <span style="width:1px;height:16px;background:rgba(255,255,255,.1);flex-shrink:0;"></span>
            <span id="g-rev-dist-txt" style="font-size:13px;font-weight:700;color:#e8e8f0;flex-shrink:0;"></span>
          </div>

          <!-- score bubble -->
          <div style="background:rgba(6,8,22,.9);border:1.5px solid rgba(255,215,0,.35);border-radius:22px;
               padding:6px 16px;backdrop-filter:blur(14px);text-align:center;flex-shrink:0;">
            <div id="g-rev-score-num" style="font-size:22px;font-weight:900;color:var(--gold);line-height:1;">+0</div>
          </div>
        </div>

        <!-- bar row -->
        <div style="display:flex;align-items:center;gap:8px;padding:0 6px;">
          <div class="g-bar-track" style="flex:1;margin:0;">
            <div id="g-rev-bar-fill" class="g-bar-fill"></div>
          </div>
          <div id="g-rev-result-pill" style="background:rgba(6,8,22,.88);border:1.5px solid rgba(255,255,255,.2);border-radius:22px;padding:4px 12px;backdrop-filter:blur(10px);box-shadow:0 2px 8px rgba(0,0,0,.4);flex-shrink:0;">
            <span id="g-rev-result-txt" style="font-size:12px;font-weight:700;white-space:nowrap;"></span>
          </div>
        </div>

        <!-- player row: label + buttons + confirm -->
        <div style="display:flex;align-items:center;gap:7px;padding:0 4px;">
          <span style="font-size:10px;color:#5a5a7a;flex-shrink:0;">من أجاب؟</span>
          <div id="g-player-btns" style="display:flex;gap:5px;flex:1;overflow-x:auto;
               scrollbar-width:none;padding-bottom:1px;"></div>
          <button id="g-confirm-btn" disabled onclick="gConfirmScore()">تأكيد ✓</button>
        </div>

      </div>
    </div>
  </div>
</div>
<div id="shield-prompt-overlay" style="display:none; position:fixed; inset:0; z-index:1500; background:rgba(0,0,0,.85); backdrop-filter:blur(8px); flex-direction:column; align-items:center; justify-content:center; padding:20px; text-align:center;">
  <div style="font-size:70px; margin-bottom:10px; animation:icon-bounce .6s cubic-bezier(.34,1.56,.64,1);">🛡️</div>
  <div style="font-size:28px; font-weight:900; color:#22d3ee; margin-bottom:12px;">هجوم قادم! ⚠️</div>
  <div id="shield-prompt-text" style="font-size:18px; color:white; margin-bottom:24px; max-width:450px; line-height:1.6; font-weight:700;">الفريق الآخر يهاجم! هل تريد تفعيل الدرع؟</div>
  <div style="font-size:50px; font-weight:900; color:#ef4444; margin-bottom:24px; text-shadow:0 0 15px rgba(239,68,68,.5);" id="shield-prompt-timer">10</div>
  <div style="display:flex; gap:16px; width:100%; max-width:400px;">
    <button onclick="acceptShield()" style="flex:1; padding:14px; background:linear-gradient(135deg,#22d3ee,#0284c7); color:#fff; border:none; border-radius:12px; font-weight:900; cursor:pointer; font-family:'Cairo'; font-size:16px; transition:transform 0.2s;">تفعيل الدرع للصد 🛡️</button>
    <button onclick="declineShield()" style="flex:1; padding:14px; background:transparent; color:#94a3b8; border:2px solid #334155; border-radius:12px; cursor:pointer; font-family:'Cairo'; font-size:16px; font-weight:700; transition:background 0.2s;">تلقي الهجوم 💥</button>
  </div>
</div>

<div id="leaderboard-page" class="page">
  <div style="max-width:900px;margin:0 auto;padding:40px 20px;">
    <button class="btn-back" onclick="goBack('setup')">← رجوع</button>
    <div class="lb-header">
      <h2>🏆 أفضل الماتشات</h2>
      <p id="lb-subtitle">سجل الإنجازات على هذا الأكونت</p>
    </div>
    <div id="lb-list" class="lb-list">
      <div class="lb-empty">⏳ جاري التحميل…</div>
    </div>
  </div>
</div>

<!-- Match Detail Overlay -->
<div id="match-detail-overlay">
  <div class="md-box">
    <button class="md-close" onclick="closeMatchDetail()">✕ إغلاق</button>
    <div id="md-content"></div>
  </div>
</div>


<!-- ═══════════════════════════════════════════════════════
     XO-FOOTBALL FULL-SCREEN OVERLAY
     ═══════════════════════════════════════════════════════ -->
<div id="tiki-overlay">

  <!-- Top bar -->
  <div class="tiki-header">
    <div class="tiki-team tiki-ht1">
      <div class="tiki-team-name" id="tiki-t1-name">فريق 1</div>
      <div class="tiki-team-score" id="tiki-t1-score">0</div>
      <div class="tiki-strikes-wrap tiki-t1-strike" id="tiki-strikes-1">
        <div class="tiki-strike-dot" id="tiki-s1-1"></div>
        <div class="tiki-strike-dot" id="tiki-s1-2"></div>
        <div class="tiki-strike-dot" id="tiki-s1-3"></div>
        <div class="tiki-strike-dot" id="tiki-s1-4"></div>
      </div>
    </div>
    <div class="tiki-center-col">
      <div class="tiki-logo-txt">⚽ XO-Football</div>
      <div class="tiki-turn-pill tt1" id="tiki-turn-pill">دور …</div>
    </div>
    <div class="tiki-team tiki-ht2">
      <div class="tiki-team-name" id="tiki-t2-name">فريق 2</div>
      <div class="tiki-team-score" id="tiki-t2-score">0</div>
      <div class="tiki-strikes-wrap tiki-t2-strike" id="tiki-strikes-2">
        <div class="tiki-strike-dot" id="tiki-s2-1"></div>
        <div class="tiki-strike-dot" id="tiki-s2-2"></div>
        <div class="tiki-strike-dot" id="tiki-s2-3"></div>
        <div class="tiki-strike-dot" id="tiki-s2-4"></div>
      </div>
    </div>
  </div>

  <!-- Loading -->
  <div class="tiki-loading" id="tiki-loading-div">
    <div class="tiki-loading-spin"></div>
    <div style="font-size:13px;">جاري توليد البورد…</div>
  </div>

  <!-- Timer bar (shown once board is visible) -->
  <div class="tiki-timer-bar-wrap" id="tiki-timer-bar-wrap" style="display:none;">
    <div class="tiki-timer-bar-label" id="tiki-timer-bar-team">دور …</div>
    <div class="tiki-timer-bar-track">
      <div class="tiki-timer-bar-fill" id="tiki-timer-bar-fill" style="width:100%;"></div>
    </div>
    <div class="tiki-timer-num" id="tiki-timer-num">30</div>
    <button class="tiki-btn-surrender" onclick="tikiSurrender()">🏳️ استسلام</button>
  </div>

  <!-- Game area -->
  <div class="tiki-game-area" id="tiki-game-area">
    <div class="tiki-grid-wrap">
      <div class="tiki-grid" id="tiki-grid"></div>
    </div>

    <!-- Bottom input sheet -->
    <div class="tiki-input-sheet" id="tiki-input-sheet">
      <div class="tiki-sheet-cats">
        <div class="tiki-sheet-cat" id="tiki-sheet-col">
          <span class="tse">⚽</span><span class="tsn">-</span>
        </div>
        <div class="tiki-sheet-x">∩</div>
        <div class="tiki-sheet-cat" id="tiki-sheet-row">
          <span class="tse">🌍</span><span class="tsn">-</span>
        </div>
      </div>
      <div class="tiki-sheet-prompt" id="tiki-sheet-prompt">
        ابحث عن لاعب جمع بين <strong>الاتنين</strong>
      </div>
      <div class="tiki-ac-wrap">
        <input class="tiki-player-inp" id="tiki-player-inp"
          placeholder="ابدأ الكتابة للبحث…" autocomplete="off"
          onkeydown="tikiAcKeyNav(event)">
        <div class="tiki-ac-list" id="tiki-ac-list"></div>
      </div>
      <div class="tiki-sheet-btns">
        <button class="tiki-btn-cancel" onclick="tikiCloseSheet()">إلغاء</button>
        <button class="tiki-btn-judge" id="tiki-judge-btn" onclick="tikiSubmitAnswer()" disabled>
          <span id="tiki-j-txt">✅ تأكيد</span>
        </button>
      </div>
    </div>

    <!-- Result overlay -->
    <div class="tiki-result-ov" id="tiki-result-ov">
      <div class="tiki-res-trophy" id="tiki-res-trophy">🏆</div>
      <div class="tiki-res-title"  id="tiki-res-title">فاز الفريق!</div>
      <div class="tiki-res-sub"    id="tiki-res-sub">انتهت اللعبة</div>
      <div class="tiki-res-scores">
        <div class="tiki-res-box tiki-rbox1" id="tiki-rbox1">
          <div class="tiki-res-name" id="tiki-rn1">-</div>
          <div class="tiki-res-pts"  id="tiki-rp1">0</div>
        </div>
        <div class="tiki-res-box tiki-rbox2" id="tiki-rbox2">
          <div class="tiki-res-name" id="tiki-rn2">-</div>
          <div class="tiki-res-pts"  id="tiki-rp2">0</div>
        </div>
      </div>
      <button class="tiki-btn-close-res" onclick="tikiCloseGame()">
        ✓ إغلاق وحساب النقاط
      </button>
    </div>
  </div>

</div><!-- /#tiki-overlay -->

{% raw %}<script>
/* ════════════════════════════════════════════════════════
   XO-FOOTBALL GAME ENGINE  — 100% local data, no AI
   ════════════════════════════════════════════════════════ */

// ── DATA CACHE ──────────────────────────────────────────
let TIKI_PLAYERS   = null;   // [{n, v}]  — full 10 543 players
let TIKI_CATS_MAP  = null;   // Map<id:number, category>
let TIKI_CATS_ARR  = null;   // flat array of categories
let TIKI_VALID_PAIRS = null; // Set of "minId:maxId" strings — from playableCombos

// Category type → CSS class & emoji
const TIKI_TYPE_CSS = {
  1:'nation', 2:'club', 3:'domestic_league',
  4:'manager', 5:'individual', 6:'individual', 8:'individual'
};
const TIKI_TYPE_EMOJI = {
  1:'🌍', 2:'⚽', 3:'🏆', 4:'🧢', 5:'⭐', 6:'🏅', 8:'🎯'
};

// ── STATE ───────────────────────────────────────────────
const tikiS = {
  catIndex:null, qIndex:null, btnEl:null,
  board: Array(9).fill(null),
  colCats:[], rowCats:[],
  cellValidIds: [],
  currentTeam:1,
  gameOver:false, winLine:null,
  activeCell:null,
  pendingPts:{1:0, 2:0},
  strikes:{1:0, 2:0},
  locked:{1:false, 2:false},
  selectedPlayer:null,
  selectedPlayerKey:null,
  timerInterval:null,
  timeLeft:30,
  surrendered:false,
  acHighlight:-1,
};

const TIKI_WINS = [
  [0,1,2],[3,4,5],[6,7,8],
  [0,3,6],[1,4,7],[2,5,8],
  [0,4,8],[2,4,6]
];
const TIKI_MAX_STRIKES = 4;

// ── LOAD DATA ───────────────────────────────────────────
async function tikiLoadData() {
  if (TIKI_PLAYERS && TIKI_VALID_PAIRS) return;

  const [pRes, aRes] = await Promise.all([
    fetch('/static/box2box_players.json'),
    fetch('/static/attributes.json')
  ]);
  TIKI_PLAYERS  = await pRes.json();
  const attrs   = await aRes.json();
  const gameData = attrs.gameData;

  TIKI_CATS_ARR = gameData.categories;
  TIKI_CATS_MAP = new Map(TIKI_CATS_ARR.map(c => [c.id, c]));

  // Build valid-pair Set from playableCombos
  // playableCombos = { "catId": [otherCatId, ...], ... }
  // We treat it as symmetric: if A lists B, pair (A,B) is valid
  TIKI_VALID_PAIRS = new Set();
  const pc = gameData.playableCombos || {};
  for (const [catIdStr, others] of Object.entries(pc)) {
    const catId = Number(catIdStr);
    for (const otherId of others) {
      const key = catId < otherId ? `${catId}:${otherId}` : `${otherId}:${catId}`;
      TIKI_VALID_PAIRS.add(key);
    }
  }
  console.log(`[XO-Football] Loaded: ${TIKI_PLAYERS.length} players, ${TIKI_CATS_ARR.length} categories, ${TIKI_VALID_PAIRS.size} valid pairs`);
}

// ── BOARD GENERATION ────────────────────────────────────
function tikiCanPair(id1, id2) {
  const key = id1 < id2 ? `${id1}:${id2}` : `${id2}:${id1}`;
  return TIKI_VALID_PAIRS.has(key);
}

// Valid player names for a cell (used for surrender reveal only)
function tikiCellValidNames(colId, rowId) {
  return TIKI_PLAYERS
    .filter(p => p.v.includes(colId) && p.v.includes(rowId))
    .map(p => p.n);
}

function tikiGenerateBoard() {
  const ALLOWED_TYPES = new Set([1, 2, 3, 4, 5, 6, 8]);
  const pool = TIKI_CATS_ARR.filter(c => ALLOWED_TYPES.has(c.type));

  // Group by type for diversity enforcement
  const byType = {};
  for (const c of pool) {
    if (!byType[c.type]) byType[c.type] = [];
    byType[c.type].push(c);
  }

  // For manager categories (type 4), expand pool using relatedCategories
  // so that manager × club combos work with playableCombos
  // Resolve {{age:YYYY-MM-DD}} templates → actual age in years
  function resolveAgeTemplates(str) {
    if (!str) return str;
    return str.replace(/\{\{age:(\d{4}-\d{2}-\d{2})\}\}/g, (_, dateStr) => {
      const birth = new Date(dateStr);
      const now   = new Date();
      let age = now.getFullYear() - birth.getFullYear();
      const m = now.getMonth() - birth.getMonth();
      if (m < 0 || (m === 0 && now.getDate() < birth.getDate())) age--;
      return age;
    });
  }

  const toCat = c => {
    const resolvedSuffix      = resolveAgeTemplates(c.suffix || null);
    const resolvedHelperText  = resolveAgeTemplates(c.helperText || null);
    // Build a clean display label: if suffix has age range, append it
    const label = c.displayName || c.name;
    return {
      id:    c.id,
      label,
      type:  TIKI_TYPE_CSS[c.type] || 'individual',
      emoji: TIKI_TYPE_EMOJI[c.type] || '🏅',
      rawType: c.type,
      description: c.description || c.name,
      displayName: label,
      prefix: c.prefix || null,
      suffix: resolvedSuffix,
      helperText: resolvedHelperText,
      relatedCategories: c.relatedCategories || []
    };
  };

  // Weighted random pick ensuring diversity: at most 2 clubs, at most 2 nations,
  // at least 1 from "special" categories (awards/stats/achievements types 6,8,4,5,3)
  function pickDiverseSet(n) {
    const typeWeights = {
      1: 2,   // nations — moderate
      2: 2,   // clubs — moderate  
      3: 1.5, // domestic leagues
      4: 1.5, // managers
      5: 1,   // played with star
      6: 2,   // trophies/awards
      8: 2    // special attributes
    };

    const weighted = [];
    for (const c of pool) {
      const w = typeWeights[c.type] || 1;
      for (let i = 0; i < Math.ceil(w * 10); i++) weighted.push(c);
    }

    // Shuffle
    for (let i = weighted.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [weighted[i], weighted[j]] = [weighted[j], weighted[i]];
    }

    // Deduplicate by id, enforce: max 2 same-type (nations/clubs), at least 1 special
    const picked = [];
    const seen = new Set();
    const typeCounts = {};
    const MAX_SAME_TYPE = 2;

    for (const c of weighted) {
      if (seen.has(c.id)) continue;
      const tc = typeCounts[c.type] || 0;
      // Don't allow more than MAX_SAME_TYPE of nations (1) or clubs (2)
      if ((c.type === 1 || c.type === 2) && tc >= MAX_SAME_TYPE) continue;
      // Don't allow more than 1 of managers/played-with
      if ((c.type === 4 || c.type === 5) && tc >= 1) continue;
      seen.add(c.id);
      typeCounts[c.type] = tc + 1;
      picked.push(c);
      if (picked.length >= n) break;
    }
    return picked;
  }

  for (let attempt = 0; attempt < 600; attempt++) {
    const all6 = pickDiverseSet(6);
    if (all6.length < 6) continue;

    const cols = all6.slice(0, 3);
    const rows = all6.slice(3, 6);

    // No overlap
    const colIds = new Set(cols.map(c => c.id));
    if (rows.some(r => colIds.has(r.id))) continue;

    // All 9 pairs must be valid
    let ok = true;
    for (const r of rows) {
      for (const c of cols) {
        if (!tikiCanPair(c.id, r.id)) { ok = false; break; }
      }
      if (!ok) break;
    }
    if (!ok) continue;

    // Ensure each cell has at least 3 valid players
    let cellOk = true;
    const cellValidIds = [];
    for (let r = 0; r < 3; r++) {
      for (let c = 0; c < 3; c++) {
        const valid = tikiCellValidNames(cols[c].id, rows[r].id);
        if (valid.length < 3) { cellOk = false; break; }
        cellValidIds.push(valid);
      }
      if (!cellOk) break;
    }
    if (!cellOk) continue;

    return { cols: cols.map(toCat), rows: rows.map(toCat), cellValidIds };
  }
  return null;
}

// ── STRIKES UI ──────────────────────────────────────────
function tikiRenderStrikes() {
  [1, 2].forEach(t => {
    const used = tikiS.strikes[t];
    for (let i = 1; i <= TIKI_MAX_STRIKES; i++) {
      const dot = document.getElementById(`tiki-s${t}-${i}`);
      if (!dot) continue;
      dot.classList.toggle('used', i <= used);
    }
  });
}

// ── OPEN ────────────────────────────────────────────────
async function openTikiGame(q, catIndex, qIndex, btnEl) {
  tikiS.catIndex = catIndex; tikiS.qIndex = qIndex; tikiS.btnEl = btnEl;
  tikiS.board = Array(9).fill(null);
  tikiS.currentTeam = state.currentTurn || 1;
  tikiS.gameOver = false; tikiS.winLine = null;
  tikiS.activeCell = null; tikiS.pendingPts = {1:0, 2:0};
  tikiS.strikes = {1:0, 2:0};
  tikiS.locked  = {1:false, 2:false};
  tikiS.selectedPlayer = null;
  tikiS.selectedPlayerKey = null;
  tikiS.surrendered = false;
  tikiS.acHighlight = -1;
  tikiS.cellValidIds = [];
  clearInterval(tikiS.timerInterval); tikiS.timerInterval = null;

  document.getElementById('tiki-t1-name').textContent  = state.teams[1].name;
  document.getElementById('tiki-t2-name').textContent  = state.teams[2].name;
  document.getElementById('tiki-t1-score').textContent = '0';
  document.getElementById('tiki-t2-score').textContent = '0';
  tikiRenderStrikes();
  tikiUpdatePill();

  const ov = document.getElementById('tiki-overlay');
  ov.classList.add('tiki-open');
  document.getElementById('tiki-loading-div').style.display    = 'flex';
  document.getElementById('tiki-game-area').style.display      = 'none';
  document.getElementById('tiki-timer-bar-wrap').style.display = 'none';
  document.getElementById('tiki-result-ov').classList.remove('tiki-res-show');
  document.getElementById('tiki-input-sheet').classList.remove('tiki-sheet-open');

  try {
    await tikiLoadData();
    const board = tikiGenerateBoard();
    if (!board) throw new Error('no board generated');
    tikiS.colCats     = board.cols;
    tikiS.rowCats     = board.rows;
    tikiS.cellValidIds = board.cellValidIds;
  } catch(e) {
    console.error('board gen failed', e);
    showToast('⚠️ خطأ في تحميل البيانات', 'var(--accent2)');
    document.getElementById('tiki-overlay').classList.remove('tiki-open');
    return;
  }

  document.getElementById('tiki-loading-div').style.display    = 'none';
  document.getElementById('tiki-game-area').style.display      = 'flex';
  document.getElementById('tiki-timer-bar-wrap').style.display = 'flex';
  tikiRenderGrid();
  tikiStartTurnTimer();
}

// ── TOOLTIP singleton ───────────────────────────────────
let _tikiTT = null;
function tikiGetTooltip() {
  if (!_tikiTT) {
    _tikiTT = document.createElement('div');
    _tikiTT.className = 'tiki-tooltip';
    _tikiTT.id = 'tiki-tt';
    document.body.appendChild(_tikiTT);
  }
  return _tikiTT;
}

function tikiShowTooltip(el, cat) {
  const tt = tikiGetTooltip();

  // Build description text using prefix/suffix from attributes
  let typeLabel = '';
  const typeMap = {1:'🌍 منتخب', 2:'⚽ نادي', 3:'🏆 دوري', 4:'🧢 مدرب', 5:'⭐ لعب مع', 6:'🏅 جايزة', 8:'🎯 إنجاز'};
  typeLabel = typeMap[cat.rawType] || '';

  let mainDesc = cat.description || cat.label;
  // Build human-readable label using prefix/suffix
  const fullLabel = _tikiCatFullLabel(cat);

  const helperText = cat.helperText ? `<br><span style="color:var(--text-dim);font-size:10px;">${cat.helperText}</span>` : '';

  // Count valid players for this category
  const playerCount = TIKI_PLAYERS ? TIKI_PLAYERS.filter(p => p.v.includes(cat.id)).length : 0;

  tt.innerHTML = `
    <span class="tiki-tooltip-title">${fullLabel}</span>
    ${helperText}
    <span class="tiki-tooltip-badge">${typeLabel}</span>
    ${playerCount > 0 ? `<span class="tiki-tooltip-badge" style="margin-right:4px;background:rgba(0,212,170,.15);color:var(--accent3);">${playerCount} لاعب</span>` : ''}
  `;

  const rect = el.getBoundingClientRect();
  const ttW = 220, ttH = 90;
  let left = rect.left + rect.width / 2 - ttW / 2;
  let top  = rect.bottom + 6;
  if (left < 6) left = 6;
  if (left + ttW > window.innerWidth - 6) left = window.innerWidth - ttW - 6;
  if (top + ttH > window.innerHeight - 6) top = rect.top - ttH - 6;

  tt.style.left = left + 'px';
  tt.style.top  = top  + 'px';
  tt.style.width = ttW + 'px';
  tt.classList.add('tt-show');
}

function tikiHideTooltip() {
  const tt = document.getElementById('tiki-tt');
  if (tt) tt.classList.remove('tt-show');
}

// ── GRID ────────────────────────────────────────────────
function tikiRenderGrid() {
  const grid = document.getElementById('tiki-grid');
  grid.innerHTML = '';

  const corner = document.createElement('div');
  corner.className = 'tiki-corner'; corner.textContent = '⚽';
  grid.appendChild(corner);

  tikiS.colCats.forEach(cat => {
    const el = document.createElement('div');
    el.className = `tiki-cat-hdr ttype-${cat.type}`;
    el.innerHTML = `<span class="tiki-cat-emoji">${cat.emoji}</span><span class="tiki-cat-label">${cat.label}</span><span class="tiki-cat-q">?</span>`;
    el.addEventListener('mouseenter', () => tikiShowTooltip(el, cat));
    el.addEventListener('mouseleave', tikiHideTooltip);
    el.addEventListener('touchstart', (e) => { e.stopPropagation(); tikiShowTooltip(el, cat); }, {passive:true});
    el.addEventListener('touchend', () => setTimeout(tikiHideTooltip, 1800));
    grid.appendChild(el);
  });

  for (let r = 0; r < 3; r++) {
    const rcat = tikiS.rowCats[r];
    const rh   = document.createElement('div');
    rh.className = `tiki-cat-hdr ttype-${rcat.type}`;
    rh.innerHTML = `<span class="tiki-cat-emoji">${rcat.emoji}</span><span class="tiki-cat-label">${rcat.label}</span><span class="tiki-cat-q">?</span>`;
    rh.addEventListener('mouseenter', () => tikiShowTooltip(rh, rcat));
    rh.addEventListener('mouseleave', tikiHideTooltip);
    rh.addEventListener('touchstart', (e) => { e.stopPropagation(); tikiShowTooltip(rh, rcat); }, {passive:true});
    rh.addEventListener('touchend', () => setTimeout(tikiHideTooltip, 1800));
    grid.appendChild(rh);
    for (let c = 0; c < 3; c++) grid.appendChild(tikiMakeCell(r*3+c, r, c));
  }
}

function tikiMakeCell(idx, r, c) {
  const el = document.createElement('div');
  el.id = `tiki-cell-${idx}`;
  const cell = tikiS.board[idx];
  if (cell) {
    const mark   = cell.team===1 ? '✕' : '○';
    const cls    = cell.team===1 ? 'tiki-tk1' : 'tiki-tk2';
    const teamName = state.teams[cell.team]?.name || `فريق ${cell.team}`;
    el.className = `tiki-cell tiki-taken ${cls}`;
    if (tikiS.winLine?.includes(idx)) el.classList.add('tiki-win-cell');
    el.innerHTML = `<div class="tiki-cell-mark">${mark}</div><div class="tiki-cell-player">${cell.player}</div>`;
    // tooltip on taken cell
    const colCat = tikiS.colCats[c]; const rowCat = tikiS.rowCats[r];
    if (colCat && rowCat) {
      el.style.cursor = 'help';
      el.addEventListener('mouseenter', () => {
        const tt = tikiGetTooltip();
        const colFull = _tikiCatFullLabel(colCat);
        const rowFull = _tikiCatFullLabel(rowCat);
        tt.innerHTML = `
          <span class="tiki-tooltip-title">✅ ${cell.player}</span>
          <span style="font-size:10px;color:var(--text-dim);">لعب مع: ${colFull} × ${rowFull}</span><br>
          <span class="tiki-tooltip-badge" style="background:${cell.team===1?'rgba(79,142,247,.2)':'rgba(247,97,79,.2)'};color:${cell.team===1?'var(--team1)':'var(--team2)'};">سجّل لـ ${teamName}</span>
        `;
        const rect = el.getBoundingClientRect();
        let left = rect.left + rect.width/2 - 110;
        let top  = rect.bottom + 6;
        if (left < 6) left = 6;
        if (left + 220 > window.innerWidth - 6) left = window.innerWidth - 226;
        if (top + 80 > window.innerHeight - 6) top = rect.top - 86;
        tt.style.left = left+'px'; tt.style.top = top+'px'; tt.style.width='220px';
        tt.classList.add('tt-show');
      });
      el.addEventListener('mouseleave', tikiHideTooltip);
    }
  } else {
    el.className = 'tiki-cell';
    if (!tikiS.gameOver) el.addEventListener('click', () => tikiOpenSheet(r, c, idx));
  }
  return el;
}

function _tikiCatFullLabel(cat) {
  if (!cat) return '';
  const base = cat.label || cat.displayName || '';
  if (cat.prefix) return cat.prefix + ' ' + base;
  // suffix like "(26-17)" for age ranges — show in parentheses naturally
  if (cat.suffix) {
    // If suffix already has parens, just append; otherwise wrap it
    const s = cat.suffix.trim();
    return base + (s.startsWith('(') ? ' ' + s : ' (' + s + ')');
  }
  return base;
}

// ── HELPERS: parse dob "dd/mm/yyyy" or "yyyy" → birth year & age ──
function tikiParseDob(dobStr) {
  if (!dobStr) return { year: null, age: null, display: null };
  const parts = dobStr.trim().split('/');
  let year, month, day;
  if (parts.length === 3) {
    // dd/mm/yyyy
    day = parseInt(parts[0], 10);
    month = parseInt(parts[1], 10) - 1;
    year = parseInt(parts[2], 10);
  } else {
    year = parseInt(parts[0], 10);
    month = null; day = null;
  }
  if (!year || isNaN(year)) return { year: null, age: null, display: dobStr };
  const now = new Date();
  let age = now.getFullYear() - year;
  if (month !== null) {
    if (month > now.getMonth() || (month === now.getMonth() && day > now.getDate())) age--;
  }
  const display = month !== null
    ? `${String(day).padStart(2,'0')}/${String(month+1).padStart(2,'0')}/${year}`
    : String(year);
  return { year, age, display };
}

// Build a unique key per player instance (for board dedup & submit lookup)
function tikiPlayerKey(p) {
  // Use name + dob if available, else name + position, else just name
  if (p.a) return `${p.n}||dob:${p.a}`;
  if (p.p) return `${p.n}||pos:${p.p}`;
  return p.n;
}

// ── ARABIC PHONETIC TRANSLITERATION (local fallback) ────
const _TIKI_AR_MAP = [
  ['أ','a'],['إ','a'],['آ','a'],['ة','a'],['ى','i'],['ئ','y'],['ؤ','w'],
  ['ث','s'],['ذ','z'],['ظ','z'],['ض','d'],['ص','s'],['ط','t'],
  ['خ','kh'],['غ','gh'],['ح','h'],['ش','sh'],['ع','a'],['ق','k'],
  ['ا','a'],['ب','b'],['ت','t'],['ج','j'],['د','d'],['ر','r'],['ز','z'],
  ['س','s'],['ف','f'],['ك','k'],['ل','l'],['م','m'],['ن','n'],
  ['ه','h'],['و','o'],['ي','i'],['ء',''],['ى','i'],['ة',''],['ـ',''],
];
const _TIKI_AR_RE  = /[\u0600-\u06FF]/;
let   _tikiAcAbort = 0;

function _tikiArToPhonetic(text) {
  let out = (text || '').trim().toLowerCase();
  for (const [ar, en] of _TIKI_AR_MAP) out = out.replaceAll(ar, en);
  return out.replace(/([aeiou])\1+/g, '$1').replace(/\s+/g, ' ').trim();
}

function _tikiNormPhonetic(s) {
  // dedup consecutive consonants, map f↔v and p↔b (common Arabic phonetic swaps)
  return s.replace(/([^aeiou ])\1+/g, '$1').replace(/f/g,'v').replace(/p/g,'b');
}

function _tikiConsonants(s) { return s.split('').filter(c => !'aeiou '.includes(c)).join(''); }

function _tikiSeqScore(q, t) {
  if (!q || !t) return 0;
  if (t.includes(q)) return 1;
  let matched = 0, tPos = 0;
  for (const ch of q) {
    const idx = t.indexOf(ch, tPos);
    if (idx !== -1) { matched++; tPos = idx + 1; }
  }
  return matched / Math.max(q.length, 1);
}

function _tikiPhoneticScore(queryAr, targetName) {
  const q   = _tikiArToPhonetic(queryAr);
  const qn  = _tikiNormPhonetic(q);
  const full = targetName.toLowerCase().replace(/ /g,'');
  const tokens = targetName.toLowerCase().split(' ');
  const fullN  = _tikiNormPhonetic(full);

  if (full.includes(q))  return 1.0;
  for (const tok of tokens) {
    const tokN = _tikiNormPhonetic(tok);
    if (q.includes(tok) || tok.includes(q))   return 0.90;
    if (qn.includes(tokN) || tokN.includes(qn)) return 0.88;
  }
  const qc  = _tikiConsonants(q);
  const qcn = _tikiNormPhonetic(qc);
  if (qcn.length >= 2) {
    for (const tok of tokens) {
      const tcn = _tikiNormPhonetic(_tikiConsonants(tok));
      if (qcn === tcn || qcn.includes(tcn) || tcn.includes(qcn)) return 0.88;
    }
    if (_tikiSeqScore(qcn, _tikiNormPhonetic(_tikiConsonants(full))) >= 0.80) return 0.82;
  }
  return Math.max(...tokens.map(t => _tikiSeqScore(q, t)), _tikiSeqScore(q, full));
}

// ── AUTOCOMPLETE — searches ALL players ─────────────────
function tikiAcSearch(q) {
  const list = document.getElementById('tiki-ac-list');
  tikiS.selectedPlayer    = null;
  tikiS.selectedPlayerKey = null;
  tikiS.acHighlight       = -1;
  document.getElementById('tiki-judge-btn').disabled = true;

  if (!TIKI_PLAYERS) return;

  const trimmed = q.trim();
  if (!trimmed) { list.innerHTML = ''; list.classList.remove('open'); return; }

  if (_TIKI_AR_RE.test(trimmed)) {
    // ── Arabic input ──────────────────────────────────────
    _tikiAcAbort++;
    const myAbort = _tikiAcAbort;

    // Local phonetic search only
    const localResults = _tikiLocalArabicSearch(trimmed);
    tikiRenderAcList(list, localResults, '');

  } else {
    // ── English / Latin input — fast local search ─────────
    _tikiAcAbort++;
    const lower = trimmed.toLowerCase();
    const usedKeys = new Set(tikiS.board.filter(Boolean).map(c => c.playerKey || c.player));
    const nameCount = {};
    for (const p of TIKI_PLAYERS) nameCount[p.n] = (nameCount[p.n] || 0) + 1;

    const results = [];
    for (const p of TIKI_PLAYERS) {
      if (!p.n.toLowerCase().includes(lower)) continue;
      const key = tikiPlayerKey(p);
      if (usedKeys.has(key)) continue;
      const isDup = nameCount[p.n] > 1;
      const { year, age } = tikiParseDob(p.a);
      results.push({ name: p.n, key, dob: p.a || null, year, age, pos: p.p || null, isDup });
      if (results.length >= 40) break;
    }
    tikiRenderAcList(list, results, lower);
  }
}

function _tikiLocalArabicSearch(arabicQuery) {
  const phonetic = _tikiArToPhonetic(arabicQuery);
  if (!phonetic || phonetic.length < 2) return [];

  const usedKeys  = new Set(tikiS.board.filter(Boolean).map(c => c.playerKey || c.player));
  const nameCount = {};
  for (const p of TIKI_PLAYERS) nameCount[p.n] = (nameCount[p.n] || 0) + 1;

  const scored = [];
  for (const p of TIKI_PLAYERS) {
    const sc = _tikiPhoneticScore(arabicQuery, p.n);
    if (sc < 0.65) continue;
    const key = tikiPlayerKey(p);
    if (usedKeys.has(key)) continue;
    const isDup = nameCount[p.n] > 1;
    const { year, age } = tikiParseDob(p.a);
    scored.push({ name: p.n, key, dob: p.a || null, year, age, pos: p.p || null, isDup, score: sc });
  }
  scored.sort((a, b) => b.score - a.score);
  return scored.slice(0, 30);
}



function tikiRenderAcList(list, candidates, trimmed) {
  if (!candidates.length) {
    list.innerHTML = '<div class="tiki-ac-empty">لا يوجد لاعب بالاسم ده</div>';
    list.classList.add('open');
    return;
  }

  list.innerHTML = candidates.map(entry => {
    const safeKey  = entry.key.replace(/"/g,'&quot;');
    const safeName = entry.name.replace(/"/g,'&quot;');
    let badge = '';
    if (entry.isDup) {
      // Always show distinguishing info for duplicates
      if (entry.age !== null) {
        badge = `<span class="tiki-ac-badge">${entry.age} سنة</span>`;
      } else if (entry.year) {
        badge = `<span class="tiki-ac-badge">${entry.year}</span>`;
      } else if (entry.pos) {
        badge = `<span class="tiki-ac-badge tiki-ac-pos">${entry.pos}</span>`;
      } else {
        badge = `<span class="tiki-ac-badge" style="background:rgba(255,107,157,.15);color:var(--accent2);">غير محدد</span>`;
      }
    } else if (entry.pos) {
      badge = `<span class="tiki-ac-badge tiki-ac-pos">${entry.pos}</span>`;
    }
    return `<div class="tiki-ac-item" data-name="${safeName}" data-key="${safeKey}">${entry.name}${badge}</div>`;
  }).join('');

  list.classList.add('open');
  list.onclick = (e) => {
    const item = e.target.closest('.tiki-ac-item');
    if (item) tikiAcSelect(item.dataset.name, item.dataset.key);
  };
}

function tikiAcInputHandler(e) { tikiAcSearch(e.target.value); }

function tikiAcSelect(name, displayKey) {
  if (!name) return;
  tikiS.selectedPlayer = name;
  tikiS.selectedPlayerKey = displayKey || name;
  tikiS.acHighlight    = -1;
  const inp = document.getElementById('tiki-player-inp');
  inp.removeEventListener('input', tikiAcInputHandler);
  // Show display name (with age if duplicate) in input
  const item = document.querySelector(`.tiki-ac-item[data-name="${name.replace(/"/g,'&quot;')}"]`);
  inp.value = name;
  requestAnimationFrame(() => inp.addEventListener('input', tikiAcInputHandler));
  document.getElementById('tiki-ac-list').classList.remove('open');
  document.getElementById('tiki-judge-btn').disabled = false;
  inp.focus();
}

function tikiAcKeyNav(e) {
  const list  = document.getElementById('tiki-ac-list');
  const items = list.querySelectorAll('.tiki-ac-item');
  if (!items.length) return;

  if (e.key === 'ArrowDown') {
    e.preventDefault();
    tikiS.acHighlight = Math.min(tikiS.acHighlight + 1, items.length - 1);
  } else if (e.key === 'ArrowUp') {
    e.preventDefault();
    tikiS.acHighlight = Math.max(tikiS.acHighlight - 1, -1);
  } else if (e.key === 'Enter') {
    e.preventDefault();
    if (tikiS.acHighlight >= 0 && items[tikiS.acHighlight]) {
      const it = items[tikiS.acHighlight];
      tikiAcSelect(it.dataset.name, it.dataset.key);
    } else if (tikiS.selectedPlayer) {
      tikiSubmitAnswer();
    }
    return;
  } else if (e.key === 'Escape') {
    tikiCloseSheet(); return;
  } else { return; }

  items.forEach((el, i) => el.classList.toggle('active', i === tikiS.acHighlight));
  if (tikiS.acHighlight >= 0 && items[tikiS.acHighlight]) {
    items[tikiS.acHighlight].scrollIntoView({block:'nearest'});
  }
}

// ── SHEET ───────────────────────────────────────────────
function tikiOpenSheet(r, c, idx) {
  if (tikiS.gameOver || tikiS.board[idx]) return;
  tikiS.activeCell = {r, c, idx};
  tikiS.selectedPlayer = null;
  tikiS.selectedPlayerKey = null;
  tikiS.acHighlight    = -1;

  const col = tikiS.colCats[c];
  const row = tikiS.rowCats[r];
  const colFull = _tikiCatFullLabel(col);
  const rowFull = _tikiCatFullLabel(row);
  document.getElementById('tiki-sheet-col').innerHTML =
    `<span class="tse">${col.emoji}</span><span class="tsn">${colFull}</span>`;
  document.getElementById('tiki-sheet-row').innerHTML =
    `<span class="tse">${row.emoji}</span><span class="tsn">${rowFull}</span>`;
  document.getElementById('tiki-sheet-prompt').innerHTML =
    `ابحث عن لاعب جمع بين <strong>${colFull}</strong> و<strong>${rowFull}</strong>`;

  const inp = document.getElementById('tiki-player-inp');
  inp.value = '';
  document.getElementById('tiki-ac-list').innerHTML = '';
  document.getElementById('tiki-ac-list').classList.remove('open');
  document.getElementById('tiki-judge-btn').disabled = true;

  inp.removeEventListener('input', tikiAcInputHandler);
  inp.addEventListener('input', tikiAcInputHandler);

  document.getElementById('tiki-input-sheet').classList.add('tiki-sheet-open');
  setTimeout(() => inp.focus(), 160);
}

function tikiCloseSheet() {
  document.getElementById('tiki-input-sheet').classList.remove('tiki-sheet-open');
  document.getElementById('tiki-ac-list').classList.remove('open');
  tikiS.activeCell     = null;
  tikiS.selectedPlayer = null;
  tikiS.selectedPlayerKey = null;
}

// ── SUBMIT — validate locally against player.v ──────────
function tikiSubmitAnswer() {
  const playerName = tikiS.selectedPlayer;
  if (!playerName) { showToast('اختار لاعب من القايمة!', 'var(--accent2)'); return; }
  if (!tikiS.activeCell) return;

  const {r, c, idx} = tikiS.activeCell;
  const colId = tikiS.colCats[c].id;
  const rowId = tikiS.rowCats[r].id;

  // Must not be already used on the board (by key, to allow same-name different players)
  const selectedKey = tikiS.selectedPlayerKey || playerName;
  const usedKeys = new Set(tikiS.board.filter(Boolean).map(x => x.playerKey || x.player));
  if (usedKeys.has(selectedKey)) {
    showToast(`❌ اللاعب ده اتستخدم قبل كده!`, 'var(--accent2)');
    return;
  }

  // Find the exact player instance using the key
  let playerData = null;
  if (selectedKey.includes('||dob:')) {
    const dob = selectedKey.split('||dob:')[1];
    playerData = TIKI_PLAYERS.find(p => p.n === playerName && p.a === dob);
  } else if (selectedKey.includes('||pos:')) {
    const pos = selectedKey.split('||pos:')[1];
    playerData = TIKI_PLAYERS.find(p => p.n === playerName && p.p === pos);
  }
  // Fallback: first match by name
  if (!playerData) playerData = TIKI_PLAYERS.find(p => p.n === playerName);

  const isCorrect = playerData && playerData.v.includes(colId) && playerData.v.includes(rowId);
  tikiHandleVerdict(!!isCorrect, playerName, selectedKey, idx);
}

function tikiHandleVerdict(correct, playerName, playerKey, idx) {
  tikiCloseSheet();
  const team = tikiS.currentTeam;

  if (correct) {
    SFX.play('score');
    tikiS.board[idx] = {team, player: playerName, playerKey: playerKey || playerName};
    // Re-render cell via tikiMakeCell to include tooltip listeners
    const r = Math.floor(idx/3), c = idx%3;
    const oldEl = document.getElementById(`tiki-cell-${idx}`);
    const newEl = tikiMakeCell(idx, r, c);
    oldEl.replaceWith(newEl);
    showToast(`✅ صح! ${playerName}`, team===1?'var(--team1)':`var(--team2)`);

    const win = tikiCheckWin();
    if (win !== null)                        tikiEndGame(win, 'xo');
    else if (tikiS.board.every(c=>c!==null)) tikiEndGame(null, 'draw');
    else                                     tikiSwitchTurn();
  } else {
    // ── STRIKE ──
    tikiS.strikes[team]++;
    tikiRenderStrikes();

    if (tikiS.strikes[team] >= TIKI_MAX_STRIKES) {
      // lock هذا الفريق
      tikiS.locked = tikiS.locked || {};
      tikiS.locked[team] = true;

      const otherTeam = team === 1 ? 2 : 1;

      if (tikiS.locked[otherTeam]) {
        // الاتنين خلصوا strikes → انتهت اللعبة بدون فايز
        showToast(`🚫 كلا الفريقين خلصت سترايكاتهم!`, 'var(--accent2)');
        tikiEndGame(null, 'both-strikes');
      } else {
        // الفريق التاني لسه فيه فرص → الدور دايماً عنده
        showToast(`🚫 ${state.teams[team]?.name} خلص سترايكاته — الدور لـ ${state.teams[otherTeam]?.name} بشكل دائم`, 'var(--accent2)');
        tikiS.currentTeam = otherTeam;
        tikiUpdatePill();
        tikiStartTurnTimer();
      }
    } else {
      showToast(`❌ غلط! — ${TIKI_MAX_STRIKES - tikiS.strikes[team]} محاولات متبقية`, 'var(--accent2)');
      tikiSwitchTurn();
    }
  }
}

function tikiCheckWin() {
  for (const [a,b,c] of TIKI_WINS) {
    const ba=tikiS.board[a], bb=tikiS.board[b], bc=tikiS.board[c];
    if (ba && bb && bc && ba.team===bb.team && bb.team===bc.team) {
      tikiS.winLine = [a,b,c]; return ba.team;
    }
  }
  return null;
}

// ── SURRENDER ───────────────────────────────────────────
function tikiSurrender() {
  if (tikiS.gameOver) return;
  clearInterval(tikiS.timerInterval);
  tikiS.gameOver    = true;
  tikiS.surrendered = true;

  document.getElementById('tiki-input-sheet').classList.remove('tiki-sheet-open');
  document.getElementById('tiki-ac-list').classList.remove('open');
  document.getElementById('tiki-timer-bar-wrap').style.display = 'none';

  let pts1=0, pts2=0;
  tikiS.board.forEach(cell => {
    if (!cell) return;
    if (cell.team===1) pts1+=100; else pts2+=100;
  });
  tikiS.pendingPts = {1:pts1, 2:pts2};

  // Reveal example valid player for empty cells (from pre-computed cellValidIds)
  // usedNames grows as we pick — so no player ever appears twice across all revealed cells
  const usedNames = new Set(tikiS.board.filter(Boolean).map(x => x.player));
  tikiS.board.forEach((cell, idx) => {
    if (cell) return;
    const validList = tikiS.cellValidIds[idx] || [];
    const example   = validList.find(n => !usedNames.has(n)) || '؟';
    if (example !== '؟') usedNames.add(example);   // ← mark as used for next cells
    const el = document.getElementById(`tiki-cell-${idx}`);
    if (el) {
      el.className = 'tiki-cell tiki-surrender-reveal';
      el.innerHTML = `<div class="tiki-cell-mark" style="color:#7a7a9a;font-size:14px;">💡</div><div class="tiki-cell-player" style="color:#b0b0c8;font-size:11px;">${example}</div>`;
    }
  });

  tikiShowSurrenderBar(pts1, pts2);
}

function tikiShowSurrenderBar(pts1, pts2) {
  document.getElementById('tiki-surrender-bar')?.remove();
  const t1n = state.teams[1].name;
  const t2n = state.teams[2].name;
  const bar = document.createElement('div');
  bar.id = 'tiki-surrender-bar';
  bar.style.cssText = `
    position:absolute; bottom:0; left:0; right:0; z-index:25;
    background:rgba(10,10,20,.96); border-top:1px solid rgba(108,99,255,.3);
    backdrop-filter:blur(10px); padding:14px 16px;
    display:flex; align-items:center; justify-content:space-between; gap:12px;
    animation:tiki-fade-in .35s ease;
  `;
  bar.innerHTML = `
    <div style="display:flex;gap:16px;align-items:center;flex:1;">
      <div style="text-align:center;">
        <div style="font-size:10px;color:var(--team1);font-weight:700;">${t1n}</div>
        <div style="font-size:22px;font-weight:900;color:var(--team1);font-family:'Tajawal';">${pts1}</div>
      </div>
      <div style="font-size:11px;color:var(--text-dim);flex:1;text-align:center;line-height:1.5;">
        🏳️ استسلام<br><span style="font-size:10px;">100 نقطة × كل خانة صح</span>
      </div>
      <div style="text-align:center;">
        <div style="font-size:10px;color:var(--team2);font-weight:700;">${t2n}</div>
        <div style="font-size:22px;font-weight:900;color:var(--team2);font-family:'Tajawal';">${pts2}</div>
      </div>
    </div>
    <button onclick="tikiFinalizeSurrender()" style="
      background:linear-gradient(135deg,var(--accent3),#00b894);
      border:none; color:#0a0a0f; border-radius:12px;
      padding:12px 20px; font-family:'Cairo',sans-serif;
      font-size:14px; font-weight:900; cursor:pointer;
      box-shadow:0 4px 16px rgba(0,212,170,.4); white-space:nowrap; flex-shrink:0;
    ">✓ إغلاق وحساب النقاط</button>
  `;
  document.getElementById('tiki-game-area').appendChild(bar);
}

function tikiFinalizeSurrender() {
  const {1:pts1, 2:pts2} = tikiS.pendingPts;
  const t1n = state.teams[1].name;
  const t2n = state.teams[2].name;
  document.getElementById('tiki-t1-score').textContent = pts1;
  document.getElementById('tiki-t2-score').textContent = pts2;
  document.getElementById('tiki-rn1').textContent = t1n;
  document.getElementById('tiki-rn2').textContent = t2n;
  document.getElementById('tiki-rp1').textContent = pts1;
  document.getElementById('tiki-rp2').textContent = pts2;
  document.getElementById('tiki-res-trophy').textContent = '🏳️';
  document.getElementById('tiki-res-title').textContent  = 'استسلام!';
  document.getElementById('tiki-res-sub').textContent    = 'كل خانة صحيحة = 100 نقطة ✅';
  document.getElementById('tiki-rbox1').classList.toggle('tiki-winner', pts1 > pts2);
  document.getElementById('tiki-rbox2').classList.toggle('tiki-winner', pts2 > pts1);
  document.getElementById('tiki-surrender-bar')?.remove();
  document.getElementById('tiki-result-ov').classList.add('tiki-res-show');
}

// ── TIMER ───────────────────────────────────────────────
const TIKI_TURN_SECONDS = 30;

function tikiStartTurnTimer() {
  clearInterval(tikiS.timerInterval);
  tikiS.timeLeft = TIKI_TURN_SECONDS;
  tikiUpdateTimerUI(TIKI_TURN_SECONDS);
  tikiS.timerInterval = setInterval(() => {
    if (tikiS.gameOver) { clearInterval(tikiS.timerInterval); return; }
    tikiS.timeLeft--;
    tikiUpdateTimerUI(tikiS.timeLeft);
    if (tikiS.timeLeft <= 0) {
      clearInterval(tikiS.timerInterval);
      if (!tikiS.gameOver) {
        tikiCloseSheet();
        const team = tikiS.currentTeam;
        tikiS.strikes[team]++;
        tikiRenderStrikes();

        if (tikiS.strikes[team] >= TIKI_MAX_STRIKES) {
          tikiS.locked = tikiS.locked || {};
          tikiS.locked[team] = true;
          const otherTeam = team === 1 ? 2 : 1;

          if (tikiS.locked[otherTeam]) {
            showToast(`🚫 كلا الفريقين خلصت سترايكاتهم!`, 'var(--accent2)');
            tikiEndGame(null, 'both-strikes');
          } else {
            showToast(`⏰ ${state.teams[team]?.name} خلص سترايكاته — الدور لـ ${state.teams[otherTeam]?.name} بشكل دائم`, 'var(--accent2)');
            tikiS.currentTeam = otherTeam;
            tikiUpdatePill();
            tikiStartTurnTimer();
          }
        } else {
          showToast(`⏰ انتهى وقت ${state.teams[team]?.name}! — ${TIKI_MAX_STRIKES - tikiS.strikes[team]} محاولات متبقية`, 'var(--accent2)');
          tikiSwitchTurn();
        }
      }
    }
  }, 1000);
}

function tikiUpdateTimerUI(sec) {
  const pct   = (sec / TIKI_TURN_SECONDS) * 100;
  const fill  = document.getElementById('tiki-timer-bar-fill');
  const num   = document.getElementById('tiki-timer-num');
  const label = document.getElementById('tiki-timer-bar-team');
  if (fill) {
    fill.style.width = `${pct}%`;
    fill.className   = 'tiki-timer-bar-fill' + (sec<=5?' danger':sec<=10?' warn':'');
  }
  if (num) {
    num.textContent = sec;
    num.className   = 'tiki-timer-num' + (sec<=5?' danger':sec<=10?' warn':'');
  }
  if (label) {
    const name = state.teams[tikiS.currentTeam]?.name || `فريق ${tikiS.currentTeam}`;
    label.textContent = `دور ${name}`;
    label.style.color = tikiS.currentTeam===1 ? 'var(--team1)' : 'var(--team2)';
  }
}

function tikiSwitchTurn() {
  const next = tikiS.currentTeam === 1 ? 2 : 1;
  // لو الفريق التاني محجوب، افضل عند الفريق الحالي
  if (tikiS.locked && tikiS.locked[next]) {
    tikiUpdatePill();
    tikiStartTurnTimer();
  } else {
    tikiS.currentTeam = next;
    tikiUpdatePill();
    tikiStartTurnTimer();
  }
}

function tikiUpdatePill() {
  const pill = document.getElementById('tiki-turn-pill');
  const name = state.teams[tikiS.currentTeam]?.name || `فريق ${tikiS.currentTeam}`;
  if (pill) {
    pill.textContent = `دور ${name}`;
    pill.className   = `tiki-turn-pill tt${tikiS.currentTeam}`;
  }
}

// ── END GAME ─────────────────────────────────────────────
function tikiEndGame(winner, reason) {
  tikiS.gameOver = true;
  clearInterval(tikiS.timerInterval);
  document.getElementById('tiki-timer-bar-wrap').style.display = 'none';

  if (tikiS.winLine) {
    tikiS.winLine.forEach(i =>
      document.getElementById(`tiki-cell-${i}`)?.classList.add('tiki-win-cell'));
  }

  let pts1=0, pts2=0;
  if (winner && reason === 'xo') {
    // فاز بالـ XO فعلاً: الفايز 400 كاملين، الخاسر صفر
    if (winner===1) pts1=400;
    else            pts2=400;
  } else {
    // تعادل، استسلام، أو انتهاء strikes: 100 لكل خانة صحيحة
    tikiS.board.forEach(cell => {
      if (!cell) return;
      if (cell.team===1) pts1+=100; else pts2+=100;
    });
  }
  tikiS.pendingPts = {1:pts1, 2:pts2};

  const t1n = state.teams[1].name;
  const t2n = state.teams[2].name;
  document.getElementById('tiki-t1-score').textContent = pts1;
  document.getElementById('tiki-t2-score').textContent = pts2;
  document.getElementById('tiki-rn1').textContent = t1n;
  document.getElementById('tiki-rn2').textContent = t2n;
  document.getElementById('tiki-rp1').textContent = pts1;
  document.getElementById('tiki-rp2').textContent = pts2;

  if (winner && reason === 'xo') {
    const winName = winner===1 ? t1n : t2n;
    document.getElementById('tiki-res-trophy').textContent = '🥇';
    document.getElementById('tiki-res-title').textContent  = `${winName} فاز! 🎉`;
    document.getElementById('tiki-res-sub').textContent    = 'XO مكتملة — 400 نقطة 🏆';
    tikiFireConfetti();
  } else if (reason === 'both-strikes') {
    document.getElementById('tiki-res-trophy').textContent = '🚫';
    document.getElementById('tiki-res-title').textContent  = 'خلصت الفرص!';
    document.getElementById('tiki-res-sub').textContent    = 'كلا الفريقين خلصت سترايكاتهم — كل خانة صحيحة = 100 نقطة';
  } else if (reason === 'draw') {
    document.getElementById('tiki-res-trophy').textContent = '🤝';
    document.getElementById('tiki-res-title').textContent  = 'تعادل!';
    document.getElementById('tiki-res-sub').textContent    = 'كل خانة صحيحة = 100 نقطة';
  } else {
    document.getElementById('tiki-res-trophy').textContent = '🤝';
    document.getElementById('tiki-res-title').textContent  = 'انتهت اللعبة!';
    document.getElementById('tiki-res-sub').textContent    = 'كل خانة صحيحة = 100 نقطة';
  }
  document.getElementById('tiki-rbox1').classList.toggle('tiki-winner', (winner===1 && reason==='xo') || (reason!=='xo' && pts1>pts2));
  document.getElementById('tiki-rbox2').classList.toggle('tiki-winner', (winner===2 && reason==='xo') || (reason!=='xo' && pts2>pts1));
  setTimeout(() => document.getElementById('tiki-result-ov').classList.add('tiki-res-show'), 600);
}

// ── CLOSE ────────────────────────────────────────────────
function tikiCloseGame() {
  clearInterval(tikiS.timerInterval);
  tikiS.timerInterval = null;
  const {1:pts1, 2:pts2} = tikiS.pendingPts;

  state.scores[1] = (state.scores[1]||0) + pts1;
  state.scores[2] = (state.scores[2]||0) + pts2;
updateGameHeader();
  if (typeof saveGameState === 'function') saveGameState();
  if (tikiS.btnEl) {
    tikiS.btnEl.classList.add('done');
    const cat = state.gameData?.[tikiS.catIndex];
    if (cat?.questions?.[tikiS.qIndex]) cat.questions[tikiS.qIndex].isDone = true;
  }
  if (typeof switchTurn === 'function') switchTurn();

  document.getElementById('tiki-overlay').classList.remove('tiki-open');
  document.getElementById('tiki-result-ov').classList.remove('tiki-res-show');
  document.getElementById('tiki-input-sheet').classList.remove('tiki-sheet-open');
  document.getElementById('tiki-ac-list').classList.remove('open');
  document.getElementById('tiki-surrender-bar')?.remove();
}

// ── CONFETTI ─────────────────────────────────────────────
function tikiFireConfetti() {
  const colors = ['#6c63ff','#ff6b9d','#ffd700','#00d4aa','#f59e0b','#a78bfa'];
  const area   = document.getElementById('tiki-game-area');
  for (let i=0; i<55; i++) {
    const el = document.createElement('div');
    el.className = 'tiki-confetti-p';
    el.style.cssText = `
      left:${Math.random()*100}%;
      background:${colors[Math.floor(Math.random()*colors.length)]};
      width:${5+Math.random()*7}px; height:${5+Math.random()*7}px;
      animation-duration:${2+Math.random()*2}s;
      animation-delay:${Math.random()*.5}s;
      border-radius:${Math.random()>.5?'50%':'2px'};
    `;
    area.appendChild(el);
    setTimeout(() => el.remove(), 4500);
  }
}
</script>{% endraw %}

</body>
</html>
