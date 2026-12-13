"""Global CSS (glassmorphism, neon, animated KPI cards, sidebar)."""
import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@600;800&family=Inter:wght@300;400;600&display=swap');
:root{--cy:#00e5ff;--mg:#ff2e93;--am:#ffb800;--bg:#070b17;--glass:rgba(255,255,255,.045);--bd:rgba(0,229,255,.22)}
[data-testid="stAppViewContainer"]{background:radial-gradient(1200px 600px at 12% -10%,#16225a 0%,transparent 60%),
 radial-gradient(900px 500px at 100% 0%,#3a0f4f 0%,transparent 55%),var(--bg)}
[data-testid="stHeader"]{background:transparent}
.block-container{padding-top:1.4rem;max-width:1280px}
html,body,[class*="css"]{font-family:'Inter','Segoe UI',sans-serif}
h1,h2,h3{font-family:'Orbitron','Inter',sans-serif!important;letter-spacing:.5px}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0a1030,#120a2e);border-right:1px solid var(--bd)}
.brand{font-family:'Orbitron',sans-serif;font-weight:800;font-size:22px;background:linear-gradient(90deg,var(--cy),var(--mg));
 -webkit-background-clip:text;background-clip:text;color:transparent;margin:6px 0 2px}
.brand-sub{color:#8fa8d6;font-size:12px;margin-bottom:14px}
[data-testid="stSidebar"] [role="radiogroup"] label{background:var(--glass);border:1px solid transparent;border-radius:12px;
 padding:8px 12px;margin-bottom:6px;transition:.25s}
[data-testid="stSidebar"] [role="radiogroup"] label:hover{border-color:var(--cy);transform:translateX(4px);box-shadow:0 0 14px rgba(0,229,255,.25)}
.section-title{font-family:'Orbitron',sans-serif;font-size:18px;margin:26px 0 8px;color:#dff6ff;display:flex;align-items:center;gap:10px}
.section-title:after{content:"";flex:1;height:2px;background:repeating-linear-gradient(90deg,var(--am) 0 18px,transparent 18px 36px);opacity:.55}
.kpi-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:16px;margin:10px 0 6px}
.kpi{position:relative;overflow:hidden;background:var(--glass);border:1px solid var(--bd);border-radius:18px;padding:18px 18px 14px;
 backdrop-filter:blur(8px);animation:rise .7s both;transition:.3s}
.kpi:before{content:"";position:absolute;inset:0;background:linear-gradient(120deg,transparent 30%,rgba(255,255,255,.10) 50%,transparent 70%);
 transform:translateX(-120%);animation:shine 5s infinite}
.kpi:hover{transform:translateY(-6px);box-shadow:0 12px 34px rgba(0,0,0,.45),0 0 26px var(--accent,#00e5ff)}
.kpi .ic{font-size:26px;filter:drop-shadow(0 0 8px var(--accent,#00e5ff))}
.kpi .v{font-family:'Orbitron',sans-serif;font-size:26px;font-weight:800;color:#fff;margin-top:6px;text-shadow:0 0 18px var(--accent,#00e5ff)}
.kpi .l{color:#9fb6e0;font-size:13px;letter-spacing:.6px;text-transform:uppercase}
.kpi .s{color:var(--accent,#00e5ff);font-size:12px;margin-top:4px;opacity:.9}
.kpi:after{content:"";position:absolute;left:0;bottom:0;height:3px;width:100%;background:linear-gradient(90deg,var(--accent,#00e5ff),transparent)}
@keyframes rise{from{opacity:0;transform:translateY(24px)}to{opacity:1;transform:none}}
@keyframes shine{0%,60%{transform:translateX(-120%)}100%{transform:translateX(120%)}}
.fcards{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px;margin:14px 0}
.fcard{background:var(--glass);border:1px solid var(--bd);border-radius:20px;padding:24px;animation:rise .8s both;transition:.35s}
.fcard:hover{transform:translateY(-8px) scale(1.02);box-shadow:0 0 34px rgba(255,46,147,.35);border-color:var(--mg)}
.fcard .ic{font-size:38px;display:inline-block;animation:bob 3s ease-in-out infinite}
.fcard h4{font-family:'Orbitron',sans-serif;margin:10px 0 6px;color:#fff}
.fcard p{color:#a9bde6;font-size:14px;line-height:1.55;margin:0}
@keyframes bob{50%{transform:translateY(-8px) rotate(-4deg)}}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin:14px 0;position:relative}
.step{text-align:center;padding:16px;border-radius:16px;background:var(--glass);border:1px dashed var(--bd);animation:rise .9s both}
.step .n{width:42px;height:42px;line-height:42px;border-radius:50%;margin:0 auto 8px;font-family:'Orbitron';font-weight:800;color:#06101f;
 background:linear-gradient(135deg,var(--cy),var(--mg));box-shadow:0 0 18px var(--cy);animation:pulse 2.4s infinite}
.step b{color:#fff}.step span{display:block;color:#9fb6e0;font-size:13px;margin-top:4px}
@keyframes pulse{50%{box-shadow:0 0 34px var(--mg)}}
.note{background:rgba(0,229,255,.07);border-left:4px solid var(--cy);padding:12px 16px;border-radius:10px;color:#cfe8ff;font-size:14px}
.badge{display:inline-block;padding:6px 14px;border-radius:999px;font-weight:600;font-size:13px;margin:4px 6px 4px 0}
.bg-up{background:rgba(255,46,147,.16);color:#ff7ab8;border:1px solid #ff2e93}
.bg-dn{background:rgba(0,230,118,.14);color:#6dffb0;border:1px solid #00e676}
.bg-eq{background:rgba(255,184,0,.14);color:#ffd36b;border:1px solid #ffb800}
.bigprice{font-family:'Orbitron',sans-serif;font-size:clamp(34px,5vw,58px);font-weight:800;background:linear-gradient(90deg,#00e5ff,#ff2e93,#ffb800);
 -webkit-background-clip:text;background-clip:text;color:transparent;text-shadow:0 0 30px rgba(0,229,255,.25)}
.loader{display:flex;flex-direction:column;align-items:center;gap:14px;padding:80px 0;color:#cfe8ff}
.loader .ring{width:70px;height:70px;border-radius:50%;border:5px solid rgba(0,229,255,.2);border-top-color:var(--cy);border-right-color:var(--mg);animation:spin 1s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
@media (prefers-reduced-motion:reduce){*{animation-duration:.01ms!important;animation-iteration-count:1!important}}
</style>
"""


def inject() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def section(title: str, icon: str = "🏁") -> None:
    st.markdown(f'<div class="section-title">{icon} {title}</div>', unsafe_allow_html=True)


def note(text: str) -> None:
    st.markdown(f'<div class="note">{text}</div>', unsafe_allow_html=True)
