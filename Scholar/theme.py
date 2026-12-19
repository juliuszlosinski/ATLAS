"""Wygląd aplikacji: tło, nagłówek i karty w stylu ATLAS."""

import base64

import streamlit as st

from config import ROOT

LOGO_PATH = ROOT / "assets" / "scholar_logo.svg"

CSS = """
<style>
  /* granatowy gradient i delikatna siatka, jak w ATLAS: Flashcards */
  .stApp {
    background:
      linear-gradient(rgba(59,130,246,.06) 1px, transparent 1px)
        0 0 / 48px 48px,
      linear-gradient(90deg, rgba(59,130,246,.06) 1px, transparent 1px)
        0 0 / 48px 48px,
      radial-gradient(1100px 600px at 12% -5%, #134a8c 0%, transparent 60%),
      radial-gradient(900px 520px at 105% 105%, #0f3d75 0%, transparent 55%),
      linear-gradient(160deg, #03102a 0%, #06244d 50%, #031634 100%);
    background-attachment: fixed;
  }
  [data-testid="stAppViewContainer"],
  [data-testid="stHeader"] { background: transparent; }
  [data-testid="stSidebar"] {
    background: rgba(4, 18, 42, .78); backdrop-filter: blur(8px);
    border-right: 1px solid rgba(59,130,246,.25);
  }
  [data-testid="stMainMenu"],
  [data-testid="stAppDeployButton"] { display: none; }

  /* nagłówek */
  .sc-head { display: flex; align-items: center; gap: 22px;
             margin: 4px 0 6px; }
  .sc-head img { width: 92px; border-radius: 18px;
                 box-shadow: 0 0 0 1px rgba(96,165,250,.4),
                             0 12px 40px rgba(37,99,235,.45); }
  .sc-head h1 { margin: 0; padding: 0; font-size: 42px; font-weight: 800;
                color: #F8FAFF; line-height: 1.1; }
  .sc-head h1 span { background: linear-gradient(90deg, #60A5FA, #22D3EE);
                     -webkit-background-clip: text; background-clip: text;
                     color: transparent; }
  .sc-head p { margin: 6px 0 0; color: #9DB8E0; font-size: 15.5px; }
  .sc-kicker { font: 600 12.5px Consolas, monospace; color: #22D3EE;
               letter-spacing: .06em; }

  /* plakietki i karty */
  .sc-chips { display: flex; flex-wrap: wrap; gap: 6px; margin: 4px 0 2px; }
  .sc-chip { font: 600 12px/1 Consolas, monospace; color: #BFD6F5;
             padding: 6px 10px; border-radius: 999px;
             background: rgba(37,99,235,.18);
             border: 1px solid rgba(96,165,250,.35); }
  .sc-chip.ok { color: #86EFAC; border-color: rgba(74,222,128,.5);
                background: rgba(22,101,52,.25); }
  .sc-chip.warn { color: #FDE68A; border-color: rgba(250,204,21,.5);
                  background: rgba(133,77,14,.25); }
  .sc-source { padding: 12px 14px; margin-bottom: 10px; border-radius: 12px;
               background: rgba(10,33,80,.55);
               border: 1px solid rgba(96,165,250,.25); }
  .sc-source b { color: #E6F0FF; }
  .sc-source .meta { font: 600 12px Consolas, monospace; color: #22D3EE; }
  .sc-source p { margin: 6px 0 0; color: #B6C8E4; font-size: 14px;
                 line-height: 1.5; }
</style>
"""


def logo_data_uri() -> str:
    """Logo jako adres data:, żeby dało się je wstawić w HTML."""
    encoded = base64.b64encode(LOGO_PATH.read_bytes()).decode()
    return f"data:image/svg+xml;base64,{encoded}"


def apply() -> None:
    """Wstawia style i nagłówek aplikacji."""
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(
        f"""
<div class="sc-head">
  <img src="{logo_data_uri()}" alt="">
  <div>
    <div class="sc-kicker">// ATLAS · projekt 02 · agentowy RAG</div>
    <h1>ATLAS: <span>Scholar</span></h1>
    <p>Pytania o publikacje naukowe. Odpowiedzi z cytatami i stroną PDF,
       sprawdzone przez agenta.</p>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )


def chips(labels: list[tuple[str, str]]) -> None:
    """Rząd plakietek; drugi element pary to styl: '', 'ok' albo 'warn'."""
    html = "".join(
        f'<span class="sc-chip {style}">{label}</span>'
        for label, style in labels
    )
    st.markdown(f'<div class="sc-chips">{html}</div>', unsafe_allow_html=True)
