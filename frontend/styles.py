"""CSS e tipografia (Google Fonts) do Command Center."""

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,200..800&family=JetBrains+Mono:wght@400;500;700&family=Plus+Jakarta+Sans:wght@200;300;400;500;600&display=swap');

#MainMenu, footer {visibility: hidden;}
header[data-testid="stHeader"] {background: transparent;}
.stApp {background: radial-gradient(1200px 600px at 85% -10%, rgba(255,59,29,.10), transparent 60%),
        radial-gradient(900px 500px at -10% 110%, rgba(16,185,129,.08), transparent 60%), #0B0F0E;}
html, body, [class*="css"], .stMarkdown, p, li {font-family: 'Plus Jakarta Sans', sans-serif;}
.block-container {padding-top: 2.2rem; max-width: 1280px;}

/* Hero */
.badge {display:inline-block; font-family:'JetBrains Mono',monospace; font-weight:700; font-size:.75rem;
  letter-spacing:.18em; text-transform:uppercase; color:#FF3B1D; border:1px solid rgba(255,59,29,.45);
  background:rgba(255,59,29,.08); padding:.35rem .8rem; border-radius:999px;}
.hero-title {font-family:'Bricolage Grotesque',sans-serif; font-weight:800; font-size:4.6rem; line-height:.95;
  letter-spacing:-0.03em; margin:.9rem 0 .2rem 0; color:#F3F7F5;}
.hero-title span {color:#FF3B1D;}
.hero-sub {font-family:'Plus Jakarta Sans',sans-serif; font-weight:200; font-size:1.35rem; color:#A9B9B2;
  max-width:880px; line-height:1.5; margin-bottom:.4rem;}
.hero-sub b {font-weight:500; color:#E6EDEA;}
.micro {font-family:'JetBrains Mono',monospace; font-size:.75rem; letter-spacing:.14em; text-transform:uppercase;
  color:#6F837B; margin:1.4rem 0 .5rem 0;}

/* Cards glass */
.glass {background: linear-gradient(145deg, rgba(19,26,24,.92), rgba(19,26,24,.6)); border:1px solid #24332E;
  border-radius:16px; padding:1.1rem 1.3rem; backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);}
.status-badge {display:inline-block; font-family:'JetBrains Mono',monospace; font-weight:700; font-size:.78rem;
  letter-spacing:.08em; padding:.3rem .7rem; border-radius:8px; text-transform:uppercase;}
.sb-red {color:#FF3B1D; background:rgba(255,59,29,.12); border:1px solid rgba(255,59,29,.5);}
.sb-amber {color:#F59E0B; background:rgba(245,158,11,.12); border:1px solid rgba(245,158,11,.5);}
.sb-green {color:#10B981; background:rgba(16,185,129,.12); border:1px solid rgba(16,185,129,.5);}
.mono {font-family:'JetBrains Mono',monospace;}
.legend {font-family:'JetBrains Mono',monospace; font-size:.78rem; color:#A9B9B2; margin-top:.4rem;}
.dot {display:inline-block; width:.7rem; height:.7rem; border-radius:50%; margin-right:.4rem; vertical-align:middle;}

/* Botões */
.stButton > button, .stDownloadButton > button {
  font-family:'Plus Jakarta Sans',sans-serif; font-weight:600; width:100%; min-height:4.2rem; height:auto;
  white-space:normal; line-height:1.3; text-align:left; padding:.8rem 1.1rem; border-radius:14px;
  color:#E6EDEA; background:#131A18; border:1px solid #24332E; transition: all .18s ease;}
.stButton > button:hover, .stDownloadButton > button:hover {
  border-color:#FF3B1D; color:#fff; background:rgba(255,59,29,.10); transform: translateY(-2px);
  box-shadow:0 8px 28px rgba(255,59,29,.18);}
.stButton > button[kind="primary"] {background:linear-gradient(135deg,#FF3B1D,#C92A12); border:none; color:#fff;
  font-family:'Bricolage Grotesque',sans-serif; font-weight:800; font-size:1.1rem; letter-spacing:-0.01em;
  min-height:3.4rem; text-align:center;}
.stButton > button[kind="primary"]:hover {box-shadow:0 10px 34px rgba(255,59,29,.45); background:linear-gradient(135deg,#FF5236,#D8301A);}

/* Métricas */
[data-testid="stMetric"] {background:linear-gradient(145deg, rgba(19,26,24,.95), rgba(19,26,24,.55));
  border:1px solid #24332E; border-radius:16px; padding:1rem 1.2rem; backdrop-filter: blur(10px);}
[data-testid="stMetricLabel"] p {font-family:'JetBrains Mono',monospace; font-size:.75rem; text-transform:uppercase;
  letter-spacing:.14em; color:#6F837B;}
[data-testid="stMetricValue"] {font-family:'JetBrains Mono',monospace; font-weight:700; font-size:2.8rem; color:#F3F7F5;}
[data-testid="stMetricDelta"] {font-family:'JetBrains Mono',monospace; font-size:.78rem;}

/* Status, divider, markdown do relatório */
[data-testid="stStatus"] {background:#131A18; border:1px solid #24332E; border-radius:14px;}
[data-testid="stStatus"] code, [data-testid="stStatus"] p {font-family:'JetBrains Mono',monospace; font-size:.85rem;}
hr {border:none; height:1px; background:linear-gradient(90deg, transparent, #24332E, transparent); margin:1.6rem 0;}
.report h2 {font-family:'Bricolage Grotesque',sans-serif; font-weight:800; letter-spacing:-0.03em; color:#F3F7F5; font-size:1.5rem;}
.report code {font-family:'JetBrains Mono',monospace; color:#10B981; background:rgba(16,185,129,.08);}
section[data-testid="stSidebar"] {background:#0E1412; border-right:1px solid #24332E;}
</style>
"""
