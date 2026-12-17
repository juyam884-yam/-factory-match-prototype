"""Factory Match V-1 public demo | wholly fictional factory records."""
from __future__ import annotations

from html import escape

import streamlit as st

from matcher import (
    DATA_PATH, VALID_UNITS, load_factories, recommend_factories,
    matched_product_term, parse_minimum_order,
)


st.set_page_config(
    page_title="Factory Match | 제조 파트너 매칭",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Visual language from the supplied *reference* brand palette.
# This is an independent prototype, not a claim to be the company's official product.
st.markdown(
    """
    <style>
    :root {
      --brand: #FFCB05;
      --ink: #161616;
      --muted: #606060;
      --canvas: #F2F2F2;
      --paper: #FFFFFF;
      --stroke: #DFDFDF;
    }
    html, body, [class*="css"], .stApp {
      font-family: 'Pretendard', 'Apple SD Gothic Neo', 'Noto Sans KR', sans-serif;
    }
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
      background: var(--canvas);
      color: var(--ink);
    }
    .block-container {max-width: 1370px !important; padding-top: .85rem !important; padding-bottom: 2.3rem !important;}
    #MainMenu, footer { visibility: hidden; }
    h1, h2, h3, p { letter-spacing: -0.025em; }
    .brandbar {
      background: var(--ink); border-radius: 12px; color: white;
      display: flex; justify-content: space-between; align-items: center;
      padding: 11px 18px; margin-bottom: 21px;
    }
    .brandname { display:flex; align-items:center; gap:12px; font-size:14px;
                 letter-spacing:0.11em; font-weight:850; color: #fff; }
    .mark {width:26px; height:26px; border-radius:5px; background:var(--brand);
           color:var(--ink); font-weight:950; display:flex; align-items:center;
           justify-content:center; letter-spacing:-0.08em; font-size:13px;}
    .brandmeta { color:#C5C5C5; font-size:11px; letter-spacing:0.12em; font-weight:650; }
    .hero-row {display:flex; justify-content:space-between; align-items:flex-end; gap:30px;
               padding:2px 2px 19px; border-bottom:1px solid #D9D9D9; margin-bottom:24px;}
    .hero-eyebrow {font-size:12px; color:#606060; font-weight:750; letter-spacing:0.15em;
                   margin-bottom:10px; text-transform:uppercase;}
    .hero-title {margin:0; line-height:1.19; font-size:clamp(29px,2.8vw,38px);
                 letter-spacing:-0.065em; font-weight:850; color:var(--ink);}
    .hero-desc {margin-top:10px; color:var(--muted); font-size:14px; line-height:1.7;}
    .hero-stats {display:flex; gap:0; white-space:nowrap; padding-bottom:5px;}
    .stat {padding:0 16px; border-left:1px solid #D9D9D9; min-width:105px;}
    .stat:first-child{border-left:0;}
    .stat-num{font-weight:850; font-size:23px; letter-spacing:-0.04em; color:var(--ink);}
    .stat-label{margin-top:2px; font-size:11px; color:var(--muted); font-weight:650;}
    .section-head {display:flex; align-items:center; gap:12px; margin-bottom:13px;}
    .section-index {background:var(--brand); color:var(--ink); border-radius:5px;
                    font-size:11px; font-weight:850; width:31px; height:28px;
                    display:flex; align-items:center; justify-content:center;}
    .section-title {font-weight:800; font-size:18px; letter-spacing:-0.04em; color:var(--ink);}
    .section-desc {font-size:12px; color:var(--muted); margin:-2px 0 15px; line-height:1.65;}
    [data-testid="stForm"] {background:#FFF; border:1px solid #DCDCDC !important;
            border-radius:13px !important; padding:19px 21px 18px !important; box-shadow:0 4px 14px rgba(0,0,0,.02);}
    [data-testid="stForm"] label {color:#252525 !important; font-size:12px !important; font-weight:650 !important;}
    [data-testid="stForm"] input {background:#F9F9F9 !important; color:var(--ink) !important;}
    [data-testid="stTextInput"] input:focus {border-color:#D4AE09 !important;}
    [data-testid="stFormSubmitButton"] button,
    [data-testid="stForm"] button[kind="primary"] {
      border:1px solid var(--brand) !important;
      background:var(--brand) !important;
      color:var(--ink) !important;
      font-weight:800 !important;
      border-radius:8px !important;
      box-shadow:none !important;
      min-height:46px !important;
      transition: background-color .18s ease, transform .18s ease;
    }
    [data-testid="stFormSubmitButton"] button:hover,
    [data-testid="stForm"] button[kind="primary"]:hover {background:#EFBD00 !important; border-color:#EFBD00 !important;}
    [data-testid="stSelectbox"] > div, [data-testid="stNumberInput"] > div {border-radius:8px;}
    .micro-copy {color:var(--muted); font-size:11px; line-height:1.65; padding:9px 1px 10px;}
    .right-panel {background:#FFF; border:1px solid var(--stroke); border-radius:13px;
                  padding:20px 22px; box-shadow:0 4px 14px rgba(0,0,0,.02); margin:0 0 13px;}
    .empty-wrap {text-align:center; background:#fff; border:1px dashed #D2D2D2;
                 border-radius:13px; padding:65px 24px 57px;}
    .empty-icon{width:52px; height:52px; line-height:52px; margin:0 auto 19px;
                background:#FFF5CB; color:#161616; border-radius:13px; font-size:25px; font-weight:800;}
    .empty-title{font-size:20px; font-weight:830; margin:0 0 10px;}
    .empty-desc{max-width:450px; margin:auto; font-size:13px; line-height:1.8; color:var(--muted);}
    .summary-rail {display:flex; justify-content:space-between; align-items:center; gap:12px;
                   padding:15px 18px; background:#FFF; border:1px solid #E0E0E0;
                   border-radius:11px; margin-bottom:12px; flex-wrap:wrap;}
    .summary-title{font-weight:790; font-size:14px; letter-spacing:-.02em;}
    .summary-sub{font-size:11px; color:#696969; margin-top:5px; line-height:1.6;}
    .summary-count{font-size:13px; font-weight:780; color:#161616; background:#FFF1B3;
                   padding:9px 12px; border-radius:7px;}
    .chiprow {display:flex; gap:6px; flex-wrap:wrap; margin-top:10px;}
    .chip {border:1px solid #E2E2E2; color:#3F3F3F; background:#F6F6F6;
           border-radius:5px; font-size:11px; font-weight:650; padding:5px 8px; display:inline-block;}
    .chip-hot {background:#FFF5D3; border-color:#F3D96B; color:#3B320C;}
    .candidate {background:#FFFFFF; border:1px solid #DDD; border-left:3px solid var(--brand);
                border-radius:12px; padding:21px 21px 19px; margin-bottom:13px; box-shadow:0 4px 14px rgba(0,0,0,.016);}
    .candidate-top {display:flex; justify-content:space-between; gap:10px; align-items:center;}
    .candidate-name{font-size:22px; font-weight:870; letter-spacing:-0.05em; color:#161616; margin:3px 0 0;}
    .candidate-id{color:#696969; font-size:10px; font-weight:740; letter-spacing:.10em;}
    .candidate-sub{font-size:12px; color:#656565; margin-top:5px; font-weight:650;}
    .candidate-status{font-size:11px; font-weight:780; padding:7px 10px; border-radius:5px;
                      background:#FFF1B3; color:#27210A; white-space:nowrap;}
    .candidate-divider{height:1px; background:#E8E8E8; margin:17px 0 15px;}
    .evidence-grid {display:grid; grid-template-columns:1fr 1fr; gap:14px 18px;}
    .evidence-label{color:#747474; font-size:11px; font-weight:700; margin-bottom:5px;}
    .evidence-value{font-size:13px; color:#1B1B1B; font-weight:750; line-height:1.6; overflow-wrap:anywhere;}
    .reason-title{font-size:12px; color:#161616; font-weight:820; margin:16px 0 7px;}
    .reason-list{padding:0; margin:0; list-style:none;}
    .reason-list li {color:#353535; font-size:12px; line-height:1.75; padding:5px 0 5px 16px;
                     position:relative; overflow-wrap:anywhere;}
    .reason-list li::before {content:'✓'; color:#287050; font-weight:900;
                             position:absolute; left:0; top:5px;}
    .verification{background:#F7F7F7; border:1px solid #E5E5E5; border-radius:8px; padding:13px 14px; margin-top:16px;}
    .verification-title{font-size:12px; font-weight:790; color:#272727; margin-bottom:4px;}
    .verification-body{font-size:11px; line-height:1.75; color:#666;}
    .notice-strip{background:#F9F9F9; border:1px solid #E3E3E3;
                  border-radius:8px; padding:11px 13px; color:#656565;
                  font-size:11px; line-height:1.7; margin:11px 0 13px;}
    .notice-strip b{color:#2D2D2D;}
    .no-match {background:#FFFFFF; border:1px solid #DFDFDF; border-radius:12px;
               padding:25px 24px; margin-bottom:10px;}
    .no-match-title {font-size:20px; font-weight:830; margin:0 0 9px; color:#181818;}
    .no-match-desc {font-size:13px; color:#565656; line-height:1.8; margin:0 0 12px;}
    .safety-note {font-size:11px; color:#747474; line-height:1.8; padding:10px 0 15px;}
    div[data-testid="stExpander"] {background:#fff; border:1px solid #DFDFDF;
                                     border-radius:10px; overflow:hidden;}
    div[data-testid="stExpander"] details summary {font-size:13px; font-weight:710;}
    .rule-desc {font-size:12px; color:#595959; line-height:1.85;}
    .footerline {border-top:1px solid #D9D9D9; padding:17px 1px 5px; margin-top:28px;
                 display:flex; justify-content:space-between; gap:18px;
                 color:#777; font-size:11px; line-height:1.6;}
    @media (max-width: 950px){
      .hero-row{display:block;}
      .hero-stats{margin-top:20px;}
      .stat:first-child{padding-left:0;}
      .stat{padding:0 16px;}
      .hero-title{font-size:33px;}
    }
    @media (max-width: 680px){
      .block-container{padding:1rem .8rem 2rem !important;}
      .brandbar{padding:12px; margin-bottom:22px;}
      .brandmeta{font-size:9px;}
      .hero-title{font-size:28px;}
      .stat{min-width:0; padding:0 12px;}
      .stat-num{font-size:19px;}
      .evidence-grid{grid-template-columns:1fr;}
      .footerline{display:block;}
    }

    /* UI V4 | Industrial editorial, compact and purposeful */
    .block-container { max-width: 1320px !important; padding-top: 4.5rem !important; padding-bottom: 2rem !important; }
    .brandbar { border-radius: 8px; padding: 11px 16px; margin-bottom: 18px; }
    .brandmeta { text-transform: uppercase; font-size: 10px; }
    .hero-v4 { display:grid; grid-template-columns: 1fr auto; align-items:end;
              gap:32px; padding:10px 2px 20px; margin-bottom:24px; border-bottom:1px solid #D6D6D6; }
    .eyebrow-v4 { font-size:11px; font-weight:850; letter-spacing:.17em; color:#606060; margin-bottom:10px; }
    .title-v4 { font-size:clamp(28px,2.5vw,38px); letter-spacing:-.065em; font-weight:870;
                line-height:1.26; margin:0; color:#161616; }
    .subtitle-v4 { margin-top:13px; color:#606060; font-size:13px; line-height:1.75; }
    .metric-block-v4 { display:grid; grid-template-columns: repeat(3,minmax(105px,1fr)); gap:0; padding-bottom:3px; }
    .metric-v4 { border-left:1px solid #D9D9D9; padding:0 14px; }
    .metric-v4:first-child {border-left:none;}
    .metric-number-v4 {font-size:22px;font-weight:900;line-height:1.2;color:#161616;letter-spacing:-.045em;}
    .metric-label-v4 {font-size:11px;color:#606060;margin-top:5px;white-space:nowrap;}
    .section-head{ margin-bottom:7px; }
    .section-title{ font-size:17px; }
    .section-desc{ margin:0 0 14px; font-size:12px; }
    [data-testid="stForm"] { border-radius:10px !important; box-shadow:none !important; padding:20px !important; }
    [data-testid="stForm"] input {background:#FBFBFB !important;}
    [data-testid="stFormSubmitButton"] button, [data-testid="stForm"] button[kind="primary"] {
        border-radius:6px !important; min-height:45px !important; }
    .micro-copy {border-left:2px solid #E1BF22; padding:9px 12px; margin:13px 0; background:rgba(255,255,255,.5);}
    .empty-wrap { border:1px solid #E2E2E2; border-radius:10px; min-height:292px;
                  padding:48px 25px 37px; }
    .empty-icon {background:transparent; border:1px solid #FFCB05; width:44px;height:44px;
                 line-height:42px;border-radius:50%; font-size:22px; margin-bottom:17px; }
    .empty-title {font-size:19px; letter-spacing:-.04em;}
    .empty-desc {font-size:12px;line-height:1.75;}
    .empty-step-v4{display:flex;justify-content:center;align-items:center;gap:9px;margin:22px auto 0;flex-wrap:wrap;}
    .empty-step-v4 span{padding:7px 10px; background:#F5F5F5; border:1px solid #EBEBEB;
                        border-radius:5px;color:#505050;font-size:11px;font-weight:680;}
    .empty-step-v4 em{color:#999;font-size:10px;font-style:normal;}
    .summary-rail {border-radius:9px; box-shadow:none; padding:14px 17px;}
    .summary-count{border-radius:5px;background:#161616;color:#FFF;font-size:12px;}
    .chip {border-radius:4px; font-size:11px;padding:5px 8px;}
    .chip-hot{background:#FFF7CF;border-color:#E8CD5D;}
    .candidate{border-radius:10px;border-left:4px solid #FFCB05;box-shadow:none;padding:23px 24px 20px;}
    .candidate-name{font-size:27px;line-height:1.1;}
    .candidate-id{font-size:10px;color:#666;}
    .candidate-status{border-radius:4px;font-size:11px;}
    .candidate-divider{margin:17px 0;}
    .evidence-grid{gap:16px 23px;}
    .evidence-label{font-size:10px; letter-spacing:.02em;}
    .evidence-value{font-size:13px;}
    .reason-title{border-top:1px solid #ECECEC;padding-top:13px;margin-top:19px;}
    .reason-list li{font-size:12px;line-height:1.6;}
    .verification{background:#F7F7F7;border-radius:5px;border:0;border-left:2px solid #999;}
    .no-match{border-radius:10px;padding:24px;box-shadow:none;}
    .no-match-title{font-size:20px;}
    .no-match-next-v4{margin-top:15px;display:flex;gap:9px;align-items:flex-start;
       background:#F8F8F8;border-left:2px solid #FFCB05;padding:12px 14px;
       font-size:12px;color:#555;line-height:1.65;}
    .notice-strip{background:transparent;border-top:1px solid #DDDDDD;border-bottom:0;
                  border-left:0;border-right:0;border-radius:0;padding:12px 0;}
    .safety-note{font-size:10px;}
    .footerline{margin-top:20px;}
    @media(max-width:1000px){.hero-v4{display:block;} .metric-block-v4{margin-top:19px;max-width:470px;}}
    @media(max-width:680px){
      .block-container{padding:4.5rem .8rem 2rem !important;}
      .hero-v4{padding-top:4px;gap:18px;}
      .title-v4{font-size:29px;}
      .metric-block-v4{grid-template-columns:repeat(3,1fr);}
      .metric-v4{padding:0 10px;}
      .metric-v4:first-child{padding-left:0;}
      .metric-number-v4{font-size:21px;}
      .metric-label-v4{font-size:10px;white-space:normal;}
      .brandmeta{display:none;}
      .empty-step-v4{gap:4px;}
      .empty-step-v4 span{font-size:10px;}
      .candidate{padding:19px 17px;}
    }


    /* V4.4 — Editorial disclosure sections, not floating white cards. */
    div[data-testid="stExpander"] {
      background: transparent !important;
      border: 0 !important;
      border-top: 1px solid #CECECE !important;
      border-bottom: 1px solid #E1E1E1 !important;
      border-radius: 0 !important;
      box-shadow: none !important;
      overflow: visible !important;
    }
    div[data-testid="stExpander"] details {
      background: transparent !important;
      border-radius: 0 !important;
      border: 0 !important;
    }
    div[data-testid="stExpander"] details > summary {
      padding: 14px 0 !important;
      background: transparent !important;
      font-size: 12px !important;
      font-weight: 740 !important;
      letter-spacing: -.01em;
    }
    div[data-testid="stExpander"] details > summary:hover {
      background: transparent !important;
      color: #7F6500 !important;
    }
    div[data-testid="stExpander"] [data-testid="stExpanderDetails"] {
      background: transparent !important;
      padding: 0 0 13px !important;
    }
    .rules-kicker, .dataset-kicker {
      font-size: 10px; font-weight: 820; letter-spacing: .15em;
      color: #777; text-transform: uppercase;
    }
    .rules-kicker {margin: 3px 0 8px;}
    .rule-row-v44 {display:flex; gap:13px; align-items:baseline;
                   border-bottom:1px solid #E3E3E3; padding:9px 0;}
    .rule-id-v44 {font-size:11px; color:#A08000; font-weight:850; flex:0 0 20px;}
    .rule-label-v44 {font-size:12px; line-height:1.65; color:#363636;}
    .rule-subtitle-v44 {font-size:11px; font-weight:770; color:#333; margin:16px 0 5px;}
    .rule-body-v44 {font-size:11px; color:#626262; line-height:1.75; margin:0;}
    .rule-footnote-v44 {font-size:11px; color:#666; line-height:1.8;
                        border-left:2px solid #CEB642; padding-left:11px; margin:14px 0 2px;}
    .dataset-head-v44 {display:flex; align-items:end; justify-content:space-between;
                       gap:16px; margin:14px 0 10px;}
    .dataset-title-v44 {font-size:20px; font-weight:850; letter-spacing:-.04em;
                        color:#191919; line-height:1.3; margin:5px 0 0;}
    .dataset-meta-v44 {font-size:11px; color:#787878; letter-spacing:.04em;
                       font-weight:650; white-space:nowrap; padding-bottom:2px;}
    .dataset-note-v44 {font-size:11px; line-height:1.7; color:#686868;
                       margin:0 0 13px;}
    @media (max-width: 680px) {
      .dataset-head-v44 {align-items:start; flex-direction:column; gap:5px;}
    }

    /* V4.5: full-width, document-like methodological reference. */
    .reference-section-v45 {display:flex; align-items:baseline; gap:13px;
       border-top:1px solid #D8D8D8; padding:21px 0 7px; margin-top:20px;}
    .reference-label-v45 {color:#6A6A6A; font-size:10px; font-weight:820;
       letter-spacing:.15em; white-space:nowrap;}
    .reference-hint-v45 {color:#646464; font-size:12px;}
    .rules-grid-v45 {display:grid; grid-template-columns:repeat(3,minmax(0,1fr));
       border-top:1px solid #E0E0E0; border-bottom:1px solid #E0E0E0; margin:12px 0 18px;}
    .rules-grid-v45 .rule-row-v44 {border:0; border-right:1px solid #DEDEDE;
       padding:14px 18px 14px 0; min-height:64px; align-items:flex-start;}
    .rules-grid-v45 .rule-row-v44:not(:first-child) {padding-left:20px;}
    .rules-grid-v45 .rule-row-v44:last-child {border-right:0;}
    .rules-grid-v45 .rule-label-v44 {font-size:12px; line-height:1.6;}
    .rules-meta-v45 {display:grid; grid-template-columns:.9fr 1.3fr;
       gap:30px; padding:1px 0 10px;}
    .rules-meta-v45 .rule-subtitle-v44 {margin:0 0 8px;}
    .rules-meta-v45 .rule-footnote-v44 {margin:0;}
    .dataset-head-v44 {margin:22px 0 10px;}
    [data-testid="stMarkdownContainer"] h2.dataset-title-v44 {
       font-size:19px !important; font-weight:850 !important;
       line-height:1.3 !important; letter-spacing:-.04em !important;
       padding:0 !important; margin:7px 0 0 !important;
    }
    /* Keep keyboard focus visible, but don't show a loud outline after mouse clicks. */
    div[data-testid="stExpander"] details > summary:focus:not(:focus-visible) {
       outline:none !important; box-shadow:none !important;
    }
    div[data-testid="stExpander"] details > summary:focus-visible {
       outline:2px solid #6B6B6B !important;
       outline-offset:2px !important; box-shadow:none !important;
    }
    div[data-testid="stExpander"]:focus-within {
       box-shadow:none !important;
    }
    @media (max-width: 760px) {
       .rules-grid-v45 {grid-template-columns:1fr;}
       .rules-grid-v45 .rule-row-v44, .rules-grid-v45 .rule-row-v44:not(:first-child) {
          border-right:0; border-bottom:1px solid #E2E2E2; padding:11px 0; min-height:0;}
       .rules-grid-v45 .rule-row-v44:last-child {border-bottom:0;}
       .rules-meta-v45 {grid-template-columns:1fr; gap:16px;}
       .reference-section-v45 {display:block;}
       .reference-hint-v45 {display:block; margin-top:7px;}
    }

    /* Gentle, first-visit-only intro motion. No movement on search reruns. */
    @keyframes factory-title-enter {
      from { opacity: 0; transform: translateY(10px); }
      to { opacity: 1; transform: translateY(0); }
    }
    @keyframes factory-subtitle-enter {
      from { opacity: 0; }
      to { opacity: 1; }
    }
    .hero-copy-v4.intro-once .title-v4 {
      animation: factory-title-enter 1050ms cubic-bezier(.22, 1, .36, 1) both;
    }
    .hero-copy-v4.intro-once .subtitle-v4 {
      animation: factory-subtitle-enter 750ms ease-out 280ms both;
    }
    @media (prefers-reduced-motion: reduce) {
      .hero-copy-v4.intro-once .title-v4,
      .hero-copy-v4.intro-once .subtitle-v4 {
        animation: none !important;
        opacity: 1 !important;
        transform: none !important;
      }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def h(value: object) -> str:
    """Escape externally supplied text before inserting it into custom HTML."""
    return escape(str(value), quote=True)


def meta_chip(value: str, emphasize: bool = False) -> str:
    style = "chip chip-hot" if emphasize else "chip"
    return f'<span class="{style}">{h(value)}</span>'


def section_heading(index: str, title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="section-head"><span class="section-index">{h(index)}</span>'
        f'<span class="section-title">{h(title)}</span></div>'
        f'<p class="section-desc">{h(subtitle)}</p>',
        unsafe_allow_html=True,
    )


def match_card(candidate, rank: int, quantity: int, unit: str, material: str = "") -> None:
    """A transparent card; sample matches are NOT verified factory capabilities."""
    f = candidate.factory
    pills = "".join([
        meta_chip(f.region),
        meta_chip(f.industry),
        meta_chip("제품 항목 확인", True),
        meta_chip("수량 조건 충족", True),
    ])
    facts = [
        ("데모 데이터상 생산품목 · 가능공정", f.products_process),
        ("최소 주문 수량 · 가상값", f.minimum_order),
        ("해외 거래 경험 · 가상값", f.export_experience),
        ("소량 시제품 · 가상값", f.prototype),
    ]
    fact_html = "".join(
        f'<div><div class="evidence-label">{h(k)}</div>'
        f'<div class="evidence-value">{h(v)}</div></div>' for k, v in facts
    )
    reasons = [
        f"샘플의 생산품목·공정에 '{candidate.matched_term}' 관련 항목이 기재되어 있습니다.",
        f"요청 {quantity:,}{unit}가 데모 데이터상 최소 주문 수량 {f.minimum_order}을 충족합니다.",
    ]
    why_html = "".join(f"<li>{h(reason)}</li>" for reason in reasons)
    material_note = (
        f"요청 소재 '{h(material)}'의 적용 가능 여부" if material
        else "소재 대응 가능 여부"
    )
    caution = (
        "이 후보는 샘플 데이터로 선별되었으며 실제 생산 가능 여부·단가·납기·품질은 검증되지 않았습니다. "
        + material_note + "도 공장 측 확인이 필요합니다."
        + (" 해외 거래 경험은 샘플에 ‘없음’으로 표시되어 있어 실제 수출·계약 대응 가능 여부를 별도 문의해야 합니다."
           if f.export_experience == "없음" else "")
    )
    st.markdown(
        f'<article class="candidate">'
        f'<div class="candidate-top">'
        f'<div><div class="candidate-id">MATCH {rank:02d} / SAMPLE CANDIDATE</div>'
        f'<div class="candidate-name">{h(f.factory_id)}</div>'
        f'<div class="candidate-sub">{h(f.region)} · {h(f.industry)}</div></div>'
        f'<span class="candidate-status">제품·수량 기준 통과</span>'
        f'</div><div class="chiprow">{pills}</div>'
        f'<div class="candidate-divider"></div>'
        f'<div class="evidence-grid">{fact_html}</div>'
        f'<div class="reason-title">추천 근거</div><ul class="reason-list">{why_html}</ul>'
        f'<div class="verification"><div class="verification-title">추가 확인 필요</div>'
        f'<div class="verification-body">{caution}</div></div>'
        f'</article>',
        unsafe_allow_html=True,
    )


# --- PUBLIC DEMO: invented fixture records only. No company data is shipped. ---
try:
    factories = load_factories(DATA_PATH)
except (FileNotFoundError, KeyError, ValueError) as exc:
    st.error(f"공개용 데모 데이터 읽기 실패: {exc}")
    st.stop()

st.markdown(
    f'<div class="brandbar">'
    f'<span class="brandname"><span class="mark">F</span>FACTORY / MATCH</span>'
    f'<span class="brandmeta">MANUFACTURING PARTNER FINDER &nbsp; · &nbsp; PROTOTYPE</span>'
    f'</div>', unsafe_allow_html=True,
)
# The introduction animates only on the first script run of this browser session.
# Subsequent Streamlit reruns (search, preset changes) show the text immediately.
intro_once = not st.session_state.get("_factory_intro_seen", False)
intro_class = " intro-once" if intro_once else ""
st.markdown(
    f'<section class="hero-v4">'
    f'<div class="hero-copy-v4{intro_class}">'
    f'<div class="eyebrow-v4">MANUFACTURING / PARTNER DISCOVERY</div>'
    f'<h1 class="title-v4">제작 조건에 맞는 제조 파트너를 찾아보세요.</h1>'
    f'<div class="subtitle-v4">해외 인디 브랜드를 위한 제조 파트너 탐색. 공개용 가상 공장 샘플에서<br>'
    f'제품 및 주문 수량 조건을 비교하고, 선정 이유와 확인이 필요한 정보를 함께 보여줍니다.</div>'
    f'</div><div class="metric-block-v4">'
    f'<div class="metric-v4"><div class="metric-number-v4">{len(factories)}개</div><div class="metric-label-v4">샘플 공장</div></div>'
    f'<div class="metric-v4"><div class="metric-number-v4">규칙</div><div class="metric-label-v4">기반 추천</div></div>'
    f'<div class="metric-v4"><div class="metric-number-v4">최대 3곳</div><div class="metric-label-v4">추천 후보</div></div>'
    f'</div></section>', unsafe_allow_html=True,
)
st.session_state["_factory_intro_seen"] = True

st.info("GitHub 공개용 데모: 화면에 표시되는 공장 4곳은 모두 가상 예시입니다. 기업 제공 실제 과제 데이터는 포함되어 있지 않습니다.", icon="ℹ️")


# The user's manually verified Streamlit state fix is incorporated.
presets = {
    "캔들 · 300개 (정상 매칭)": ("캔들", 300, "개", ""),
    "캔들 · 299개 (최소 수량 미충족)": ("캔들", 299, "개", ""),
    "파우치 · 200장 (정상 매칭)": ("파우치", 200, "장", "면"),
    "머그컵 · 200개 (정상 매칭)": ("머그컵", 200, "개", ""),
    "티셔츠 · 500장 (관련 제품 없음)": ("티셔츠", 500, "장", "면"),
}


def sync_preset() -> None:
    product, qty, unit, material = presets[st.session_state["preset_choice"]]
    st.session_state["input_product"] = product
    st.session_state["input_quantity"] = qty
    st.session_state["input_unit"] = unit
    st.session_state["input_material"] = material


if "preset_choice" not in st.session_state:
    st.session_state["preset_choice"] = next(iter(presets))
if "input_product" not in st.session_state:
    sync_preset()

left, right = st.columns([0.43, 0.57], gap="large")

with left:
    section_heading("01", "제작 요청", "제품과 주문 조건을 입력하면, 샘플 공장 목록을 대조합니다.")
    st.selectbox(
        "입력 예시 선택",
        options=list(presets),
        key="preset_choice",
        on_change=sync_preset,
        help="예시를 변경하면 제품·수량·단위·소재 입력값이 함께 갱신됩니다.",
    )
    with st.form("brand-request", border=True):
        product = st.text_input(
            "제작 제품 *", key="input_product",
            help="샘플 공장 데이터에 기재된 제품/가능공정 명칭과 비교합니다.",
        )
        c1, c2 = st.columns([1.25, 0.85], gap="small")
        with c1:
            quantity = st.number_input(
                "주문 수량 *", min_value=1, step=1, key="input_quantity",
            )
        with c2:
            unit = st.selectbox("주문 단위 *", VALID_UNITS, key="input_unit")
        material = st.text_input(
            "요청 소재 (참고용)", key="input_material",
            placeholder="예: 면, 스테인리스",
            help="공개용 데모 데이터에 소재 적합성 항목이 없어 추천에는 사용되지 않습니다.",
        )
        submitted = st.form_submit_button(
            "공장 후보 조회하기", type="primary", width="stretch",
        )
    st.markdown(
        '<div class="micro-copy">'
        '필수 입력: 제품 · 주문 수량 · 단위<br>'
        '소재는 요청사항으로 기록되며 적합성 판정에 사용되지 않습니다.'
        '</div>', unsafe_allow_html=True,
    )

with right:
    section_heading("02", "후보 검토", "선정된 이유와 아직 확인되지 않은 정보를 구분해 보여줍니다.")
    # Show the result only after clicking the submit button. Input widget edits alone
    # do not silently update the current recommendation.
    if submitted:
        st.session_state["last_search"] = {
            "product": product.strip(),
            "quantity": int(quantity),
            "unit": unit,
            "material": material.strip(),
        }

    search = st.session_state.get("last_search")
    if not search:
        st.markdown(
            '<div class="empty-wrap"><div class="empty-icon">↗</div>'
            '<div class="empty-title">검색을 시작해 보세요.</div>'
            '<div class="empty-desc">왼쪽에서 제품과 수량을 입력한 뒤 <b>공장 후보 조회하기</b>를 누르면, '
            f'가상 샘플 {len(factories)}곳의 조건을 비교합니다.</div>'
            '<div class="empty-step-v4"><span>01 · 조건 입력</span><em>→</em>'
            '<span>02 · 조건 검증</span><em>→</em><span>03 · 후보 검토</span></div>'
            '</div>', unsafe_allow_html=True,
        )
    else:
        request_pills = "".join([
            meta_chip(f'제품 · {search["product"]}', True),
            meta_chip(f'요청 · {search["quantity"]:,}{search["unit"]}'),
            meta_chip(f'소재 · {search["material"] or "미입력"}'),
        ])
        try:
            result = recommend_factories(
                factories, search["product"], search["quantity"],
                search["unit"], search["material"],
            )
        except ValueError as exc:
            st.error(str(exc))
        else:
            count = len(result.candidates)
            st.markdown(
                f'<div class="summary-rail"><div>'
                f'<div class="summary-title">마지막으로 조회한 조건</div>'
                f'<div class="chiprow">{request_pills}</div>'
                f'</div><span class="summary-count">{count}곳 후보 확인</span></div>',
                unsafe_allow_html=True,
            )
            if result.candidates:
                for rank, candidate in enumerate(result.candidates, 1):
                    match_card(candidate, rank, search["quantity"], search["unit"], search["material"])
            else:
                if result.product_matches == 0:
                    why = f'가상 공장 목록에 「{h(search["product"])}」의 생산 가능 정보가 없습니다.'
                elif result.unit_matches == 0:
                    why = '관련 제품을 찾았지만, 데모 자료에 적힌 최소 주문 수량의 단위와 요청 단위가 다릅니다.'
                else:
                    why = '관련 제품과 단위는 일치하지만, 요청 수량이 해당 공장의 최소 주문 수량보다 적습니다.'
                # Actionable next step based strictly on matching supplier records.
                if result.product_matches == 0:
                    next_step = "이 제품을 생산하는 공장 정보가 샘플에 없습니다. 현재 자료 범위에서는 다른 업체를 추천할 근거가 없습니다."
                elif result.unit_matches == 0:
                    next_step = "제품 항목은 있지만 주문 단위가 다릅니다. 실제 환산 가능 여부는 공장에 확인해야 합니다."
                else:
                    lower_bounds = sorted({
                        n for f in factories
                        if matched_product_term(f, search["product"]) is not None
                        for n, u in [parse_minimum_order(f.minimum_order)]
                        if u == search["unit"] and n > search["quantity"]
                    })
                    threshold = f"{lower_bounds[0]:,}{search['unit']}" if lower_bounds else "공장별 최소 주문 수량"
                    next_step = f"현재 샘플에서 확인된 최소 주문 기준은 {threshold}입니다. 해당 수량이 가능한지 요청 조건을 재검토해 보세요."
                st.markdown(
                    f'<section class="no-match">'
                    f'<div class="no-match-title">이번 조건에 맞는 후보가 없습니다.</div>'
                    f'<p class="no-match-desc">{why}</p>'
                    f'<div class="chiprow">{meta_chip("검증 가능한 후보 없음", True)}</div>'
                    f'<div class="no-match-next-v4"><b>다음 확인</b><span>{h(next_step)}</span></div>'
                    f'</section>',
                    unsafe_allow_html=True,
                )
                st.caption("기능 확인용 예시는 왼쪽 ‘입력 예시 선택’에서 고를 수 있습니다.")

            if not result.candidates:
                st.markdown(
                    '<div class="notice-strip"><b>샘플 데이터 범위</b><br>'
                    '가상 샘플에는 소재별 생산 가능 여부·단가·납기·실제 생산 가능 여부가 없습니다. '
                    '검색 결과가 없는 이유를 참고하고, 실제 업체 확인은 별도로 진행해야 합니다.'
                    '</div>', unsafe_allow_html=True,
                )
            st.markdown(
                '<div class="safety-note">이 화면의 추천은 공개용 가상 샘플 데이터에 기초한 규칙 기반 후보 선별입니다. '
                '최소 주문 수량·해외 거래 경험·소량 시제품 정보에는 데모 데이터상 가상값이 포함되어 있습니다.</div>',
                unsafe_allow_html=True,
            )

# Supporting method information is deliberately full width: the main workflow remains two columns.
st.markdown(
    '<div class="reference-section-v45"><span class="reference-label-v45">03 / METHODOLOGY</span>'
    '<span class="reference-hint-v45">투명한 추천 근거와 데이터 한계</span></div>',
    unsafe_allow_html=True,
)
with st.expander("추천 기준 · 선정 방법", expanded=False):
    st.markdown(
        '<div class="rules-kicker">SELECTION / 필수 비교 조건</div>'
        '<div class="rules-grid-v45">'
        '<div class="rule-row-v44"><span class="rule-id-v44">01</span>'
        '<span class="rule-label-v44">요청 제품과 공장 생산품목·공정의 연관성</span></div>'
        '<div class="rule-row-v44"><span class="rule-id-v44">02</span>'
        '<span class="rule-label-v44">주문 단위 일치 (임의 환산 없음)</span></div>'
        '<div class="rule-row-v44"><span class="rule-id-v44">03</span>'
        '<span class="rule-label-v44">데모 데이터상 최소 주문 수량 충족</span></div>'
        '</div><div class="rules-meta-v45"><div>'
        '<div class="rule-subtitle-v44">동일 조건의 후보 정렬 순서</div>'
        '<p class="rule-body-v44">해외 거래 경험 → 소량 시제품 가능 여부 → '
        '최소 주문 수량 → 공장 ID</p></div><div>'
        '<p class="rule-footnote-v44">추천은 AI 점수가 아닌 규칙 기반 선별입니다. '
        '소재 적합성·가격·납기·실제 품질은 확인할 수 없으며, '
        '해외 거래 경험·시제품 여부·최소 주문 수량은 데모 데이터상 가상값입니다.</p></div></div>',
        unsafe_allow_html=True,
    )


# Data reference: full-width, flat documentation style below the main task.
st.markdown(
    f'<section class="dataset-head-v44">'
    f'<div><div class="dataset-kicker">04 / DATA REFERENCE</div>'
    f'<h2 class="dataset-title-v44">공장 샘플 데이터</h2></div>'
    f'<div class="dataset-meta-v44">{len(factories):02d} RECORDS &nbsp; / &nbsp; 07 FIELDS</div>'
    f'</section>',
    unsafe_allow_html=True,
)
with st.expander(f"공장 샘플 전체 {len(factories)}곳 펼쳐보기", expanded=False):
    st.markdown(
        '<p class="dataset-note-v44">공개용 가상 공장 데이터를 7개 항목으로 정리했습니다. '
        '실제 업체 정보는 전혀 포함되지 않으며, 모든 공장·조건은 예시용 가상값입니다.</p>',
        unsafe_allow_html=True,
    )
    st.dataframe(
        [{
            "공장 ID": f.factory_id,
            "지역": f.region,
            "업종": f.industry,
            "주요 제품·가능 공정": f.products_process,
            "최소 주문 수량 (가상값)": f.minimum_order,
            "소량 시제품 (가상값)": f.prototype,
            "해외 거래 경험 (가상값)": f.export_experience,
        } for f in factories],
        hide_index=True,
        width="stretch",
    )

st.markdown(
    '<div class="footerline"><span>FACTORY / MATCH &nbsp; · &nbsp; V-1 TASK / UI REVISION 04.5</span>'
    '<span>Fictional demo records &nbsp; / &nbsp; Rule-based matching</span></div>',
    unsafe_allow_html=True,
)
