"""SpaceChill · Fasilkom UI · Group 15 (DDP1)
Run: pip3 install streamlit  ->  streamlit run app.py   (Streamlit >= 1.40; dark theme recommended)"""
import html
from datetime import datetime, timezone, timedelta
import streamlit as st
import streamlit.components.v1 as components
import backend
import sys
from pathlib import Path

AI_KIT_PATH = Path(__file__).parent / "ai-kit"
sys.path.insert(0, str(AI_KIT_PATH))

# 1. KONFIGURASI HALAMAN & HELPER DASAR
# Mengatur judul tab browser, ikon, layout lebar, dan menyembunyikan sidebar bawaan.
st.set_page_config(page_title="SpaceChill · Fasilkom UI", page_icon="🧊", layout="wide", initial_sidebar_state="collapsed")
ss = st.session_state  # Shortcut untuk menyimpan data sementara selama sesi buka web
backend.init_db()

# md(): merapikan HTML multi-baris jadi 1 baris biar tidak salah dibaca Streamlit sebagai blok kode
def md(h): st.markdown(" ".join(l.strip() for l in h.strip().splitlines()), unsafe_allow_html=True)
# wib(): mengambil waktu sekarang dalam zona WIB (UTC+7)
def wib(): return datetime.now(timezone(timedelta(hours=7)))

# 2. MASKOT PIXEL ROBOT "CHILLY" (SVG)
# Warna utama tiap mood + animasi CSS goyang/melayang untuk ikon Chilly kecil.
MOODS = {"chill": "#35C9E8", "scan": "#35C9E8", "lockin": "#2F7CF6", "overheat": "#FF4D5E", "flex": "#35C9E8",
         "vibe": "#C084FC", "afk": "#7E8A9C", "radar": "#35C9E8", "grass": "#4ADE80"}
CH_CSS = ("@keyframes bob{50%{transform:translateY(-6%)}}@keyframes shk{25%{transform:translateX(-4%)}75%{transform:translateX(4%)}}"
          "@keyframes pump{50%{transform:scale(1.08)}}.ch-chill,.ch-vibe,.ch-scan,.ch-lockin,.ch-radar,.ch-grass{animation:bob 2.6s ease-in-out infinite}"
          ".ch-afk{animation:bob 5s ease-in-out infinite}.ch-overheat{animation:shk .3s linear infinite}.ch-flex{animation:pump 1s ease-in-out infinite}")

def chilly(mood="chill", px=40):
    """Menggambar SVG robot Chilly sesuai mood dan ukuran piksel (px) yang diminta."""
    c = MOODS[mood]
    two = '<rect x="5" y="8" width="2" height="2"/><rect x="9" y="8" width="2" height="2"/>'
    eyes = {
        "chill": two, "flex": two, "radar": two, "grass": two,
        "scan": '<rect x="5" y="8" width="2" height="2"><animate attributeName="x" values="5;6;5" dur="1.2s" repeatCount="indefinite"/></rect><rect x="9" y="8" width="2" height="2"><animate attributeName="x" values="9;10;9" dur="1.2s" repeatCount="indefinite"/></rect>',
        "lockin": '<rect x="5" y="8.5" width="2" height="1"/><rect x="9" y="8.5" width="2" height="1"/>',
        "overheat": f'<path d="M5 7.6l2 2m0-2l-2 2M9 7.6l2 2m0-2l-2 2" stroke="{c}" stroke-width=".8" fill="none"/>',
        "vibe": f'<path d="M5 9.4l1-1.6 1 1.6M9 9.4l-1-1.6 1 1.6" stroke="{c}" stroke-width=".8" fill="none"/>',
        "afk": '<rect x="5" y="9" width="2" height=".7"/><rect x="9" y="9" width="2" height=".7"/>',
    }[mood]
    extra = {
        "scan": f'<rect x="4" y="6" width="8" height=".6" fill="{c}" opacity=".6"><animate attributeName="y" values="6;10.4;6" dur="1.2s" repeatCount="indefinite"/></rect>',
        "flex": f'<rect x="0" y="5" width="2" height="3" fill="{c}"/><rect x="14" y="5" width="2" height="3" fill="{c}"/>',
        "overheat": '<rect x="3" y="0" width="1" height="2" fill="#94A3B8" opacity=".7"><animate attributeName="y" values="2;-1" dur="1s" repeatCount="indefinite"/></rect>',
        "afk": f'<text x="12" y="4" font-size="3" fill="{c}" font-family="monospace">z</text>',
        "radar": f'<circle cx="8" cy="8" r="4" fill="none" stroke="{c}" stroke-width=".4"><animate attributeName="r" values="4;9" dur="1.6s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur="1.6s" repeatCount="indefinite"/></circle>',
        "grass": '<path d="M12 4.5v-2M12 3.3l1-1M12 3.3l-1-1" stroke="#4ADE80" stroke-width=".6" fill="none"/>',
    }.get(mood, "")
    return (f'<svg class="ch ch-{mood}" viewBox="0 0 16 16" width="{px}" height="{px}" xmlns="http://www.w3.org/2000/svg" shape-rendering="crispEdges">'
            f'<rect x="7" y="1" width="2" height="2" fill="{c}"/><rect x="7.5" y="3" width="1" height="1" fill="{c}"/>'
            f'<rect x="2.5" y="4.5" width="11" height="8" rx="1" fill="#0A1626" stroke="{c}" stroke-width="1"/><rect x="4" y="6" width="8" height="5" fill="#03060C"/>'
            f'<g fill="{c}">{eyes}</g>{extra}<rect x="4" y="13.5" width="3" height="1.5" fill="{c}"/><rect x="9" y="13.5" width="3" height="1.5" fill="{c}"/></svg>')

# 3. DATA MOCK KAMPUS (RUANGAN, JADWAL SLCM, KANTIN/LOUNGE, KAMERA AI)
# # R(): pembuat dictionary data ruangan ringkas agar tidak mengetik kunci berulang-ulang.
# def R(code, b, f, o, cur, nxt, sch):
#     return dict(code=code, b=b, f=f, open=o, cur=cur, nxt=nxt, sch=[s.split(" ", 1) for s in sch.split("|")])
def R(code, b, f, o=0, cur="Free", nxt="No upcoming class", sch=""):
    return dict(
        code=code,
        b=b,
        f=f,
        open=o,
        cur=cur,
        nxt=nxt,
        sch=[s.split(" ", 1) for s in sch.split("|") if s.strip()]
    )

# ROOMS = [
#     R("A6.01", "Gedung Baru", "Floor 6", 1, "Free", "DDP 1 · 13:00", "08:00 MatDis 1|10:00 Kalkulus 1|11:30 Free|13:00 DDP 1|15:00 Free"),
#     R("A2.04", "Gedung Baru", "Floor 2", 0, "Kalkulus 1", "Free · 12:00", "08:00 DDP 1|10:00 Kalkulus 1|12:00 Free|14:00 MatDis 1"),
#     R("A6.03", "Gedung Baru", "Floor 6", 1, "Free", "MatDis 1 · 14:00", "08:00 Free|10:00 DDP 1|12:00 Free|14:00 MatDis 1"),
#     R("A3.02", "Gedung Baru", "Floor 3", 0, "MatDis 1", "Free · 11:30", "08:00 Kalkulus 1|10:00 MatDis 1|11:30 Free|13:00 DDP 1"),
#     R("Floor 01", "Gedung Lama", "Floor 1", 1, "Free", "Kalkulus 1 · 15:00", "08:00 Free|10:00 MatDis 1|13:00 Free|15:00 Kalkulus 1"),
#     R("Floor 02", "Gedung Lama", "Floor 2", 0, "DDP 1", "Free · 12:30", "08:00 MatDis 1|10:30 DDP 1|12:30 Free|14:00 Kalkulus 1"),
#     R("Auditorium", "Gedung Lama", "Floor 1", 0, "Kuliah Umum", "Free · 14:00", "09:00 Kuliah Umum|14:00 Free|16:00 Seminar"),
#     R("Lab 1101", "Labs", "Floor 11", 0, "DDP 1 (Lab)", "Free · 13:00", "08:00 DDP 1 (Lab)|11:00 DDP 1 (Lab)|13:00 Free"),
#     R("Lab 1103", "Labs", "Floor 11", 1, "Free", "DDP 1 (Lab) · 15:00", "08:00 Free|10:00 MatDis 1|12:00 Free|15:00 DDP 1 (Lab)"),
# ]
ROOMS = []
for room_name in backend.get_all_rooms():
    code = backend.get_room_code(room_name)

    if room_name.startswith("Lab"):
        building = "Labs"
        floor = "Laboratory"
    elif "Auditorium" in room_name:
        building = "Gedung Baru"
        floor = "Auditorium"
    else:
        building = "Gedung Baru"
        floor = f"Floor {code[1]}" if len(code) > 1 and code[1].isdigit() else "Other"

    room = R(
        code,
        building,
        floor
    )

    if not any(r["code"] == code for r in ROOMS):
        ROOMS.append(room)

# TAGS = [
#     "Short Queue",
#     "Open Tables",
#     "Cold AC",
#     "Busy Study Groups",
#     "Outlets Full",
#     "Group Work",
#     "Need a PC",
#     "Quiet Focus",
# ]
TAGS = [
    "Short Queue",
    "Open Tables",
    "Cold AC",
    "Busy Study Groups",
    "Outlets Full",
    "Group Work",
    "Need a PC",
    "Quiet Focus",
    "AI Vision",
]
HRS = ["09", "10", "11", "12", "13", "14", "15", "16"]
PAGES = ["Overview", "Room Directory", "Public Areas", "AI Vision"]
CAMS = {"CAM 01 · Kantin Pacil": (28, 15), "CAM 02 · Student Lounge": (18, 16), "CAM 03 · Lobby Gedung Baru": (30, 9), "CAM 04 · Lab 1101": (24, 12)}

# Nilai awal state: halaman aktif, ruangan yang di-pin (★), dan status keramaian Kantin/Lounge.
ss.setdefault("page", "Overview")
ss.setdefault("favs", set())

# Nilai awal state: data mock keramaian tiap area publik (persen, tag, reaksi, jam, ping) - Update baru
ss.setdefault("areas", {
    "Kantin Pacil": {
        "pct": 56,
        "tags": ["Group Work", "Need a PC"],
        "react": [24, 6, 3],
        "hrs": [35, 42, 55, 70, 85, 65, 45, 30],
        "pings": [["now", "Moderately busy"]]
    },
    "Student Lounge 1": {
        "pct": 45,
        "tags": ["Quiet Focus", "Cold AC"],
        "react": [12, 18, 4],
        "hrs": [20, 30, 45, 55, 60, 45, 35, 25],
        "pings": [["now", "Some seats available"]]
    },
    "Student Lounge 5": {
        "pct": 72,
        "tags": ["Group Work", "Cold AC"],
        "react": [8, 15, 9],
        "hrs": [30, 45, 60, 75, 80, 65, 50, 35],
        "pings": [["now", "Getting crowded"]]
    }
})

# Memuat laporan terakhir dari database saat aplikasi dibuka
for area_name, area_data in ss.areas.items():
    latest = backend.get_latest_report(area_name)

    if latest:
        area_data["pct"] = latest["occupancy"]
        area_data["tags"] = latest["tags"]

    # Memuat kembali pesan laporan terbaru untuk setiap area
    recent = backend.get_recent_reports(area_name, limit=4)
    saved_pings = []

    for report in recent:
        if report["message"].strip():
            report_time = datetime.fromisoformat(report["created_at"])
            minutes_ago = max(
                0,
                int((wib() - report_time).total_seconds() // 60)
            )

            if minutes_ago < 1:
                time_label = "now"
            elif minutes_ago < 60:
                time_label = f"{minutes_ago}m"
            else:
                time_label = f"{minutes_ago // 60}h"

            saved_pings.append([time_label, report["message"]])

    if saved_pings:
        area_data["pings"] = saved_pings

# 4. GLOBAL CSS (TEMA APPLE OBSIDIAN, FONT SF PRO, GLASS SEARCH BAR, LAYOUT)
CSS = """
:root{--cy:#35C9E8;--bl:#2F7CF6;--mu:#7E8A9C;color-scheme:dark}

/* Background obsidian gelap + pendaran warna + grid radar tipis */
.stApp{position:relative;background:radial-gradient(60% 40% at 50% -8%,rgba(47,124,246,.38),transparent 70%),radial-gradient(40% 35% at 95% 0%,rgba(53,201,232,.26),transparent 70%),radial-gradient(45% 40% at 0% 100%,rgba(20,60,160,.42),transparent 70%),radial-gradient(35% 30% at 100% 100%,rgba(190,30,60,.16),transparent 70%),linear-gradient(rgba(53,201,232,.028) 1px,transparent 1px) 0 0/56px 56px,linear-gradient(90deg,rgba(53,201,232,.028) 1px,transparent 1px) 0 0/56px 56px,radial-gradient(rgba(255,255,255,.035) 1px,transparent 1.2px) 0 0/28px 28px,#05080F;background-attachment:fixed;color:#E2E8F0}
.stApp::before{content:"";position:fixed;inset:-10%;pointer-events:none;z-index:0;background:radial-gradient(35% 30% at 28% 30%,rgba(139,92,246,.2),transparent 70%),radial-gradient(30% 28% at 78% 66%,rgba(255,77,157,.13),transparent 70%),radial-gradient(28% 24% at 62% 12%,rgba(53,201,232,.16),transparent 70%);animation:aura 20s ease-in-out infinite alternate}
@keyframes aura{to{transform:translate3d(4%,3%,0) scale(1.08)}}

/* Pastikan semua konten Streamlit duduk DI ATAS kanvas background (z-index: 1 vs 0) */
#sc-bg-cv{position:fixed!important;inset:0;width:100vw;height:100vh;pointer-events:none;z-index:0!important}
[data-testid="stAppViewContainer"],[data-testid="stMain"],[data-testid="stHeader"]{background:transparent!important;position:relative;z-index:1}
#MainMenu,footer,[data-testid="stToolbar"],[data-testid="stDecoration"],[data-testid="InputInstructions"],iframe[height="0"]{display:none!important}
[data-testid="stElementContainer"]:has(iframe[height="0"]){display:none!important}
.block-container,[data-testid="stMainBlockContainer"]{max-width:1240px;padding:.9rem 1.4rem 5rem!important}
::selection{background:#35C9E8;color:#04070E}

/* Paksa font Apple SF Pro di seluruh halaman & pop-up modal, kecuali ikon Material & kode mono */
:where(html,body,.stApp,[role="dialog"]),:where(.stApp,[role="dialog"]) *:where(:not([data-testid="stIconMaterial"],[class*="material" i],.mono-code)){font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text",sans-serif!important}
.h1,.bn,.sec,.an,.big,.kv,.stt,[data-testid="stModalTitle"]{font-family:-apple-system,BlinkMacSystemFont,"SF Pro Display",sans-serif!important;letter-spacing:-.03em}
.mono-code{font-family:"SF Mono",ui-monospace,monospace!important}
.stApp p,.stApp label,[role="dialog"] p,[role="dialog"] label,[data-testid="stModalTitle"]{color:#E2E8F0}

/* Kartu kaca (glassmorphism) universal */
.glass{background:linear-gradient(180deg,rgba(255,255,255,.075),rgba(255,255,255,.032));border:1px solid rgba(255,255,255,.11);border-radius:20px;box-shadow:inset 0 1px 0 rgba(255,255,255,.2),0 18px 46px rgba(0,0,0,.35);backdrop-filter:blur(22px) saturate(160%);-webkit-backdrop-filter:blur(22px) saturate(160%);transition:transform .32s cubic-bezier(.34,1.56,.64,1),border-color .28s,box-shadow .28s}
.glass:hover{transform:translateY(-3px);border-color:rgba(53,201,232,.38)}

/* Brand logo pojok kiri atas & garis pemisah navbar */
/* Garis gradien neon tipis di tepi paling atas layar */
.top-bar-line{position:fixed;top:0;left:0;right:0;height:2px;z-index:999;pointer-events:none;background:linear-gradient(90deg,rgba(47,124,246,.22),#2F7CF6 28%,#35C9E8 62%,#E11D48 88%,transparent 98%)}

/* Brand logo pojok kiri atas & garis pemisah navbar */
.brand{display:flex;align-items:center;gap:12px}
.sq{width:42px;height:42px;border-radius:12px;display:grid;place-items:center;background:linear-gradient(155deg,rgba(53,201,232,.2),rgba(18,32,54,.92) 55%,#091220);border:1px solid rgba(92,225,255,.35);box-shadow:inset 0 1px 0 rgba(255,255,255,.24),0 6px 18px rgba(0,0,0,.38)}
.bn{font-weight:700;font-size:1.25rem;line-height:1.1;color:#fff}.bs{font-size:.76rem;color:#8B98AA;margin-top:2px}
.hr{height:1px;margin:.85rem 0 1.35rem;background:linear-gradient(90deg,transparent,rgba(255,255,255,.11) 12%,rgba(255,255,255,.11) 88%,transparent)}

/* 4 pil navigasi khusus di Top Navbar (terpisah lega, aktif biru glowing, nonaktif kaca gelap) */
.st-key-topnav div[data-testid="stButton"] button{min-height:44px!important;padding:.45rem 1.2rem!important;white-space:nowrap!important;font-size:.92rem!important;font-weight:500!important;border-radius:999px!important;background:rgba(15,23,38,.72)!important;border:1px solid rgba(255,255,255,.14)!important;color:#E2E8F0!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.12)!important}
.st-key-topnav div[data-testid="stButton"] button:hover{border-color:rgba(92,225,255,.45)!important;color:#fff!important}
.st-key-topnav div[data-testid="stButton"] button[kind="primary"],.st-key-topnav div[data-testid="stButton"] button[data-testid="stBaseButton-primary"]{background:linear-gradient(180deg,rgba(46,98,198,.86),rgba(28,62,138,.94))!important;border:1px solid rgba(86,186,255,.78)!important;color:#fff!important;font-weight:600!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.28),0 0 24px rgba(47,124,246,.52)!important}
/* Hero kiri: posisi lebih naik + animasi teks berputar tanpa tabrakan/terpotong */
.hero-left{padding-top:.45rem}
.radar{display:inline-flex;align-items:center;gap:10px;padding:6px 15px 6px 8px;border-radius:999px;font-size:.8rem;color:#CBD5E1;margin-bottom:.95rem;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.12);box-shadow:inset 0 1px 0 rgba(255,255,255,.18)}.radar b{color:#5EEAD4}.radar svg{background:rgba(53,201,232,.12);border-radius:8px;padding:3px}
.h1{font-size:clamp(2.25rem,4.3vw,3.45rem);line-height:1.16;font-weight:700;color:#fff;margin:0}
.slot{display:block;height:1.22em;overflow:hidden;margin:.02em 0}
.rot{display:flex;flex-direction:column;animation:rot 9s cubic-bezier(.7,0,.2,1) infinite}
.rot i{display:block;font-style:normal;height:1.22em;line-height:1.22em;white-space:nowrap;background:linear-gradient(90deg,#5CE1FF,#2F7CF6);-webkit-background-clip:text;background-clip:text;color:transparent}
@keyframes rot{0%,26%{transform:translateY(0)}33%,59%{transform:translateY(-1.22em)}66%,92%{transform:translateY(-2.44em)}100%{transform:translateY(-3.66em)}}
.sub{max-width:455px;text-wrap:pretty;line-height:1.5;margin:.85rem 0 1rem;color:#A9B4C4;font-size:.98rem}.s1{color:#E2E8F0;font-weight:500}.sub b{color:#fff}
.chips{display:flex;flex-wrap:nowrap;gap:6px;white-space:nowrap;margin-top:.85rem}.chips span{font-size:.73rem;font-weight:600;color:#CBD5E1;padding:.35rem .68rem;border-radius:999px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.1)}

/* Bagian bawah homepage: header ringkas & 3 kartu KPI ring */
.sub-hd{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin:.35rem 0 .7rem;padding:0 2px}
.sub-hd b{font-size:.72rem;letter-spacing:.1em;color:#94A3B8}.sub-hd i{font-style:normal;font-size:.76rem;color:var(--mu)}
.k2{display:flex;justify-content:space-between;align-items:center;padding:18px 22px;height:100%}
.k2 .kv{font-size:2.35rem;font-weight:700;color:#fff;line-height:1;margin:6px 0 8px}
.kl{font-size:.78rem;color:var(--mu);margin:0}
.ktag{display:inline-block;font-size:.66rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;padding:2px 8px;border-radius:999px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.1)}

/* Judul halaman sekunder */
.sec{font-size:1.5rem;font-weight:700;color:#fff;margin:1.2rem 0 .8rem;display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}.sec span{font-size:.82rem;font-weight:500;color:var(--mu);letter-spacing:0}.big2{font-size:2.2rem;margin-top:.2rem}

/* Kotak Spotlight Search & Apple Liquid Glass Search Bar */
.st-key-spot{border-radius:18px;padding:.95rem 1.2rem;gap:.75rem;background:linear-gradient(180deg,rgba(255,255,255,.07),rgba(255,255,255,.03));border:1px solid rgba(255,255,255,.1);box-shadow:inset 0 1px 0 rgba(255,255,255,.2);backdrop-filter:blur(22px);margin-bottom:1rem}
.sh{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:.4rem}
.stt{font-size:1.1rem;font-weight:700;color:#fff;display:flex;align-items:center;gap:10px}
.live{font-size:.62rem;font-weight:700;color:var(--cy);padding:.18rem .5rem;border-radius:999px;background:rgba(53,201,232,.12);border:1px solid rgba(53,201,232,.4);letter-spacing:.06em}
.cpill{font-size:.78rem;font-weight:600;color:#BFF3FF;padding:.35rem .8rem;border-radius:999px;background:rgba(53,201,232,.1);border:1px solid rgba(53,201,232,.3)}

/* FIX Apple Liquid Glass Search Bar (menarget stTextInputRootElement agar menimpa kotak abu-abu Streamlit) */
.st-key-spot [data-testid="stTextInput"] [data-testid="stTextInputRootElement"]{position:relative!important;min-height:44px!important;border-radius:999px!important;border:1px solid rgba(255,255,255,.17)!important;background:linear-gradient(135deg,rgba(255,255,255,.095) 0%,rgba(255,255,255,.025) 100%)!important;backdrop-filter:blur(24px) saturate(185%)!important;-webkit-backdrop-filter:blur(24px) saturate(185%)!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.28),inset 0 -1px 0 rgba(255,255,255,.05),0 8px 24px rgba(0,0,0,.32)!important;padding:0 .75rem 0 .45rem!important;transition:transform .28s cubic-bezier(.34,1.56,.64,1),border-color .24s,box-shadow .28s,background .24s!important}
.st-key-spot [data-testid="stTextInput"] [data-testid="stTextInputRootElement"]::before{content:"";position:absolute;left:16px;top:50%;transform:translateY(-50%);width:15px;height:15px;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%2394A3B8' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='11' cy='11' r='8'/%3E%3Cline x1='21' y1='21' x2='16.65' y2='16.65'/%3E%3C/svg%3E") no-repeat center/contain;pointer-events:none;z-index:3;transition:transform .25s,filter .25s}
.st-key-spot [data-testid="stTextInput"] [data-testid="stTextInputRootElement"]:hover{background:linear-gradient(135deg,rgba(255,255,255,.14),rgba(53,201,232,.08))!important;border-color:rgba(92,225,255,.48)!important;transform:translateY(-1.5px)!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.36),0 12px 28px rgba(40,86,166,.28)!important}
.st-key-spot [data-testid="stTextInput"] [data-testid="stTextInputRootElement"]:focus-within{background:linear-gradient(135deg,rgba(20,34,60,.74),rgba(10,18,34,.88))!important;border-color:#5CE1FF!important;transform:translateY(-1.5px) scale(1.01)!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.38),0 0 0 3.5px rgba(53,201,232,.24),0 14px 32px rgba(40,86,166,.42)!important}
.st-key-spot [data-testid="stTextInput"] [data-testid="stTextInputRootElement"]:focus-within::before{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%235CE1FF' stroke-width='2.5' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='11' cy='11' r='8'/%3E%3Cline x1='21' y1='21' x2='16.65' y2='16.65'/%3E%3C/svg%3E");transform:translateY(-50%) scale(1.12);filter:drop-shadow(0 0 6px rgba(92,225,255,.75))}
.st-key-spot [data-testid="stTextInput"] [data-testid="stTextInputRootElement"]>div,.st-key-spot [data-testid="stTextInput"] [data-baseweb="base-input"],.st-key-spot [data-testid="stTextInput"] [data-baseweb="input"]{background:transparent!important;border:0!important;box-shadow:none!important}
.st-key-spot [data-testid="stTextInput"] input{background:transparent!important;color:#fff!important;padding-left:2.2rem!important;font-size:.92rem!important;font-weight:500!important;caret-color:#5CE1FF!important}
.st-key-spot [data-testid="stTextInput"] input::placeholder{color:rgba(168,182,202,.78)!important;font-weight:400!important}

/* Pil navigasi & filter (menyembunyikan bulatan radio bawaan Streamlit dengan !important) */
div[role="radiogroup"]{gap:6px!important;flex-wrap:wrap}
div[role="radiogroup"] label{background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.11);border-radius:999px;padding:.38rem .95rem;cursor:pointer;transition:all .25s cubic-bezier(.34,1.56,.64,1)}
div[role="radiogroup"] label>div:first-child{display:none!important}
div[role="radiogroup"] label p{font-size:.85rem;font-weight:600;margin:0}
div[role="radiogroup"] label:hover{transform:translateY(-1px);border-color:rgba(53,201,232,.48)}
div[role="radiogroup"] label:has(input:checked){background:linear-gradient(180deg,rgba(53,201,232,.28),rgba(47,124,246,.22));border-color:rgba(53,201,232,.62);box-shadow:0 0 18px rgba(53,201,232,.25)}

/* Tombol kaca & tombol biru utama */
div[data-testid="stButton"] button{border-radius:999px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);color:#E2E8F0;font-weight:600;box-shadow:inset 0 1px 0 rgba(255,255,255,.18);transition:all .28s cubic-bezier(.34,1.56,.64,1)}
div[data-testid="stButton"] button:hover{transform:translateY(-1px);border-color:rgba(53,201,232,.55);color:#fff}
div[data-testid="stButton"] button:active{transform:scale(.93)}
div[data-testid="stButton"] button[kind="primary"],div[data-testid="stButton"] button[data-testid="stBaseButton-primary"]{background:linear-gradient(180deg,#3D8BFF,#2F7CF6);border:0;color:#fff;box-shadow:0 0 28px rgba(47,124,246,.52),inset 0 1px 0 rgba(255,255,255,.35)}

/* Kartu Room Directory & Public Areas (Kantin/Lounge) */
.rc{padding:16px 18px;margin-top:.4rem}.rt{display:flex;justify-content:space-between;align-items:center}.rcode{font-size:1.05rem;font-weight:700;color:#fff}.rm{font-size:.78rem;color:var(--mu);margin:4px 0 10px}
.rn{font-size:.84rem;color:#E2E8F0;margin-top:3px}.rn span{display:inline-block;width:38px;color:var(--mu);font-size:.72rem}
.pill{font-size:.7rem;font-weight:700;padding:.22rem .6rem;border-radius:999px}.pill.open{color:#6EE7B7;background:rgba(16,185,129,.14);border:1px solid rgba(16,185,129,.45);box-shadow:0 0 14px rgba(16,185,129,.3)}.pill.busy{color:#FDA4AF;background:rgba(244,63,94,.12);border:1px solid rgba(244,63,94,.4)}
.dh{display:flex;gap:10px;align-items:center}.tr{display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid rgba(255,255,255,.08);font-size:.85rem}
.lb{font-size:.74rem;font-weight:600;color:var(--mu);margin:14px 0 6px}.empty{padding:28px;text-align:center;color:var(--mu)}
.area{padding:20px 22px;margin-bottom:.5rem;background-image:radial-gradient(80% 110px at 50% 0,var(--cg),transparent),linear-gradient(180deg,rgba(255,255,255,.075),rgba(255,255,255,.035));border-color:var(--cb);box-shadow:inset 0 1px 0 rgba(255,255,255,.2),0 0 44px var(--cg),0 18px 50px rgba(0,0,0,.35)}
.a-quiet{--c:#35C9E8;--cg:rgba(53,201,232,.16);--cb:rgba(53,201,232,.4)}.a-mod{--c:#FFB020;--cg:rgba(255,176,32,.18);--cb:rgba(255,176,32,.42)}.a-full{--c:#FF3B5C;--cg:rgba(255,59,92,.22);--cb:rgba(255,59,92,.5)}
.ah{display:flex;justify-content:space-between;align-items:center}.an{font-size:1.15rem;font-weight:700;color:#fff}.big{font-size:2.6rem;font-weight:700;color:var(--c);line-height:1.1}.vd{display:block;font-size:.92rem;font-weight:600;color:#E2E8F0;letter-spacing:0}
.ob{height:9px;border-radius:9px;background:rgba(255,255,255,.1);margin:14px 0 10px;overflow:hidden}.ob i{display:block;height:100%;border-radius:9px;background:linear-gradient(90deg,var(--c),#fff3,var(--c));background-size:200% 100%;animation:fl 3s linear infinite}@keyframes fl{to{background-position:-200% 0}}
.tg{display:inline-block;font-size:.74rem;font-weight:600;padding:.25rem .65rem;margin:0 6px 6px 0;border-radius:999px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.12);color:#E2E8F0}
.pt{display:flex;gap:6px;height:92px}.col{flex:1;display:flex;flex-direction:column}.bw{flex:1;display:flex;align-items:flex-end}.bw .bar{width:100%;border-radius:5px 5px 2px 2px;background:rgba(255,255,255,.14)}.bw .bar.now{background:linear-gradient(180deg,var(--c),rgba(255,255,255,.2));box-shadow:0 0 16px var(--c)}
.col em{font-style:normal;font-size:.6rem;text-align:center;color:var(--mu);margin-top:4px}.pg{font-size:.82rem;color:#CBD5E1;padding:5px 0}.pg b{display:inline-block;min-width:42px;color:var(--c);font-size:.74rem}
[role="dialog"]{background:rgba(10,16,28,.95)!important;border:1px solid rgba(255,255,255,.12)!important;border-radius:22px!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.2),0 30px 90px rgba(0,0,0,.6)!important}
@media(max-width:640px){.block-container{padding:.8rem .8rem 3rem}.chips{gap:4px}.chips span{font-size:.62rem;padding:.3rem .45rem}.big{font-size:2.1rem}.sec{font-size:1.25rem}.big2{font-size:1.7rem}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
/* ================= POLISH AI VISION WIDGETS (APPLE OBSIDIAN GLASS) ================= */

/* Hapus ikon rantai bawaan Streamlit di samping judul & bulatan merah radio Photo/Video */
[data-testid="stHeaderActionElements"]{display:none!important}
[data-testid="stRadio"] label>div:first-child{display:none!important}

/* Label kecil di atas widget (Monitored area, Input type, Input snapshot) */
[data-testid="stSelectbox"] label p,[data-testid="stFileUploader"] label p,[data-testid="stRadio"]>label p{font-size:.82rem!important;font-weight:600!important;letter-spacing:.01em;color:#CBD5E1!important}

/* 1. Kotak "Monitored area" (Kantin Pacil) & Multiselect -> Apple Frosted Glass (React Aria Streamlit baru & BaseWeb lama) */
div[data-baseweb="select"],
[data-testid="stSelectbox"] div[role="group"],
[data-testid="stMultiSelect"] div[role="group"] {
    min-height: 44px !important;
    border-radius: 14px !important;
    background: linear-gradient(135deg, rgba(255,255,255,.085) 0%, rgba(255,255,255,.025) 100%) !important;
    backdrop-filter: blur(22px) saturate(175%) !important;
    -webkit-backdrop-filter: blur(22px) saturate(175%) !important;
    border: 1px solid rgba(255,255,255,.16) !important;
    box-shadow: inset 0 1px 0 rgba(255,255,255,.22), inset 0 -1px 0 rgba(255,255,255,.04), 0 8px 24px rgba(0,0,0,.3) !important;
    padding: 2px 6px !important;
    transition: border-color .22s, box-shadow .25s, transform .25s, background .24s !important;
}
div[data-baseweb="select"]:hover,
[data-testid="stSelectbox"] div[role="group"]:hover,
[data-testid="stSelectbox"] div[role="group"][data-hovered],
[data-testid="stMultiSelect"] div[role="group"]:hover,
[data-testid="stMultiSelect"] div[role="group"][data-hovered] {
    background: linear-gradient(135deg, rgba(255,255,255,.135) 0%, rgba(53,201,232,.075) 100%) !important;
    border-color: rgba(92,225,255,.52) !important;
    transform: translateY(-1.5px) !important;
    box-shadow: inset 0 1px 0 rgba(255,255,255,.32), 0 12px 28px rgba(40,86,166,.26) !important;
}
div[data-baseweb="select"]:focus-within,
[data-testid="stSelectbox"] div[role="group"]:focus-within,
[data-testid="stSelectbox"] div[role="group"][data-focus-within],
[data-testid="stSelectbox"] .react-aria-ComboBox[data-open] > div[role="group"],
[data-testid="stMultiSelect"] div[role="group"]:focus-within,
[data-testid="stMultiSelect"] div[role="group"][data-focus-within],
[data-testid="stMultiSelect"] .react-aria-ComboBox[d    ata-open] > div[role="group"] {
    background: linear-gradient(135deg, rgba(20,34,60,.74), rgba(10,18,34,.88)) !important;
    border-color: #5CE1FF !important;
    transform: translateY(-1.5px) !important;
    box-shadow: inset 0 1px 0 rgba(255,255,255,.36), 0 0 0 3px rgba(53,201,232,.24), 0 14px 32px rgba(40,86,166,.38) !important;
}
div[data-baseweb="select"] *:not([data-baseweb="tag"]):not([data-baseweb="tag"] *),
[data-testid="stSelectbox"] div[role="group"] *,
[data-testid="stMultiSelect"] div[role="group"] *:not([data-tag]):not([data-tag] *) {
    background: transparent !important;
    background-color: transparent !important;
    border: none !important;
    border-color: transparent !important;
    box-shadow: none !important;
    outline: none !important;
}
div[data-baseweb="select"] span,
div[data-baseweb="select"] input,
div[data-baseweb="select"] div,
[data-testid="stSelectbox"] div[role="group"] input,
[data-testid="stMultiSelect"] div[role="group"] input {
    color: #F8FAFC !important;
}
div[data-baseweb="select"] input:not([readonly]),
[data-testid="stSelectbox"] div[role="group"] input:not([readonly]),
[data-testid="stMultiSelect"] div[role="group"] input:not([readonly]) {
    caret-color: #5CE1FF !important;
}
div[data-baseweb="select"] svg,
[data-testid="stSelectbox"] div[role="group"] > button,
[data-testid="stMultiSelect"] div[role="group"] > button {
    color: #94A3B8 !important;
    fill: #94A3B8 !important;
    transition: color .2s, fill .2s !important;
}
[data-testid="stSelectbox"] div[role="group"]:hover > button,
[data-testid="stSelectbox"] .react-aria-ComboBox[data-open] > div[role="group"] > button,
[data-testid="stMultiSelect"] div[role="group"]:hover > button {
    color: #5CE1FF !important;
    fill: #5CE1FF !important;
}
span[data-baseweb="tag"],
[data-testid="stMultiSelect"] [data-tag] {
    background: rgba(53,201,232,.18) !important;
    border: 1px solid rgba(92,225,255,.4) !important;
    border-radius: 999px !important;
    color: #F8FAFC !important;
}
/* Popover daftar pilihan (Kantin Pacil, Student Lounge 1, 5) -> Obsidian Glass */
div[data-baseweb="popover"] > div,
[data-testid="stSelectboxVirtualDropdown"],
[data-testid="stMultiSelectDropdown"],
ul[role="listbox"] {
    background: rgba(9, 15, 28, .94) !important;
    backdrop-filter: blur(24px) saturate(170%) !important;
    -webkit-backdrop-filter: blur(24px) saturate(170%) !important;
    border: 1px solid rgba(92,225,255,.28) !important;
    border-radius: 14px !important;
    box-shadow: inset 0 1px 0 rgba(255,255,255,.16), 0 20px 50px rgba(0,0,0,.65) !important;
    padding: 4px !important;
}
[data-testid="stSelectboxVirtualDropdown"] *,
[data-testid="stMultiSelectDropdown"] * {
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", sans-serif !important;
}
[data-testid="stSelectboxVirtualDropdown"] [role="listbox"],
[data-testid="stMultiSelectDropdown"] [role="listbox"] {
    background: transparent !important;
}
[data-testid="stSelectboxVirtualDropdown"] li,
ul[role="listbox"] li[role="option"],
[data-testid="stSelectboxVirtualDropdown"] [role="option"],
[data-testid="stMultiSelectDropdown"] [role="option"] {
    background: transparent !important;
    border-radius: 10px !important;
    color: #E2E8F0 !important;
}
[data-testid="stSelectboxVirtualDropdown"] [role="option"] [data-item-hl],
[data-testid="stMultiSelectDropdown"] [role="option"] [data-item-hl] {
    background: transparent !important;
    border-radius: 10px !important;
    color: #E2E8F0 !important;
    transition: background .18s ease, color .18s ease !important;
}
[data-testid="stSelectboxVirtualDropdown"] li:hover,
[data-testid="stSelectboxVirtualDropdown"] li[aria-selected="true"],
ul[role="listbox"] li[role="option"]:hover,
ul[role="listbox"] li[aria-selected="true"],
[data-testid="stSelectboxVirtualDropdown"] [role="option"]:hover [data-item-hl],
[data-testid="stSelectboxVirtualDropdown"] [role="option"][data-hovered] [data-item-hl],
[data-testid="stSelectboxVirtualDropdown"] [role="option"][data-focused] [data-item-hl],
[data-testid="stSelectboxVirtualDropdown"] [role="option"][data-selected] [data-item-hl],
[data-testid="stSelectboxVirtualDropdown"] [role="option"][aria-selected="true"] [data-item-hl],
[data-testid="stMultiSelectDropdown"] [role="option"]:hover [data-item-hl],
[data-testid="stMultiSelectDropdown"] [role="option"][data-hovered] [data-item-hl],
[data-testid="stMultiSelectDropdown"] [role="option"][data-focused] [data-item-hl] {
    background: linear-gradient(90deg, rgba(53,201,232,.24), rgba(47,124,246,.18)) !important;
    color: #fff !important;
}
/* 2. Kotak "Detection settings" (Expander) -> Kaca Tipis Senada */
[data-testid="stExpander"] details{border-radius:15px!important;border:1px solid rgba(255,255,255,.12)!important;background:linear-gradient(180deg,rgba(255,255,255,.055),rgba(255,255,255,.02))!important;backdrop-filter:blur(18px)!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.16)!important;overflow:hidden;transition:border-color .24s ease}
[data-testid="stExpander"] details:hover{border-color:rgba(92,225,255,.38)!important}
[data-testid="stExpander"] summary{padding:.75rem 1rem!important;color:#E2E8F0!important;font-weight:600!important}

/* 3. Kotak "Input snapshot" -> Obsidian AI Dropzone */
[data-testid="stFileUploaderDropzone"]{border-radius:18px!important;padding:1.25rem 1.4rem!important;border:1.5px dashed rgba(92,225,255,.34)!important;background:radial-gradient(65% 120% at 50% 0%,rgba(53,201,232,.11),transparent 70%),linear-gradient(180deg,rgba(255,255,255,.055),rgba(255,255,255,.02))!important;backdrop-filter:blur(22px) saturate(165%)!important;-webkit-backdrop-filter:blur(22px) saturate(165%)!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.2),0 14px 36px rgba(0,0,0,.32)!important;transition:transform .28s cubic-bezier(.34,1.56,.64,1),border-color .25s,box-shadow .28s!important}
[data-testid="stFileUploaderDropzone"]:hover{transform:translateY(-2px);border-color:#5CE1FF!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.28),0 0 28px rgba(53,201,232,.2),0 18px 40px rgba(0,0,0,.4)!important}
[data-testid="stFileUploaderDropzoneInstructions"] span,[data-testid="stFileUploaderDropzoneInstructions"] small{color:#94A3B8!important;font-family:"SF Mono",ui-monospace,monospace!important;font-size:.78rem!important}

/* Tombol Upload di dalam dropzone jadi pil kaca cyan */
[data-testid="stFileUploaderDropzone"] button{border-radius:999px!important;padding:.45rem 1.15rem!important;background:linear-gradient(180deg,rgba(53,201,232,.24),rgba(47,124,246,.2))!important;border:1px solid rgba(92,225,255,.5)!important;color:#F8FAFC!important;font-weight:600!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.28),0 0 16px rgba(53,201,232,.18)!important}
[data-testid="stFileUploaderDropzone"] button:hover{background:linear-gradient(180deg,#3D8BFF,#2F7CF6)!important;border-color:#5CE1FF!important;box-shadow:0 0 22px rgba(47,124,246,.5)!important}
/* Custom Footer Global */
[data-testid="stMarkdownContainer"]:has(.sc-footer) {
    margin-bottom: 0 !important;
}
.sc-footer {
    margin-top: 2.5rem;
    margin-bottom: 1rem;
    padding: 18px 22px;
    border-radius: 18px;
    background: linear-gradient(180deg, rgba(255,255,255,.055), rgba(255,255,255,.02));
    border: 1px solid rgba(255,255,255,.1);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
    font-size: .8rem;
    color: #94A3B8;
}
.sc-footer-brand {
    display: flex;
    align-items: center;
    gap: 10px;
}
.sc-footer-brand b {
    color: #F8FAFC;
    font-size: .88rem;
}
.sc-footer-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
}
.sc-footer-pill {
    font-size: .72rem;
    padding: 3px 9px;
    border-radius: 999px;
    background: rgba(255,255,255,.06);
    border: 1px solid rgba(255,255,255,.1);
    color: #CBD5E1;
}
"""

# 5. WIDGET HTML/JS INTERAKTIF (JAM WIB, PLAYGROUND, COMMAND DECK, AI VISION, BACKGROUND)

# FIX Jam WIB: white-space:nowrap + flex center biar selalu 1 baris rapi dan tidak terpotong.
CLOCK = '''<style>html,body{margin:0;padding:0;height:100%;display:flex;align-items:center;justify-content:flex-end;overflow:hidden;background:transparent}.c{display:inline-flex;align-items:center;gap:9px;white-space:nowrap;font:600 .86rem -apple-system,BlinkMacSystemFont,"SF Pro Text",sans-serif;color:#F8FAFC;padding:.58rem 1.15rem;border-radius:999px;background:rgba(14,22,36,.74);border:1px solid rgba(255,255,255,.14);box-shadow:inset 0 1px 0 rgba(255,255,255,.14)}i{flex:none;width:8px;height:8px;border-radius:50%;background:#22C55E;box-shadow:0 0 10px #22C55E}</style><div class="c"><i></i><span id="t"></span> WIB · __N__ Open</div><script>function f(){var d=new Date(Date.now()+(new Date().getTimezoneOffset()+420)*60000);document.getElementById("t").textContent=["Sun","Mon","Tue","Wed","Thu","Fri","Sat"][d.getDay()]+" · "+d.toTimeString().slice(0,5)}f();setInterval(f,1000)</script>'''

# FIX Background Interaktif: aura cahaya + pixel sparkle mengikuti pointer, TANPA emoji saat diklik,
# dan ditempel di belakang konten (.stApp.prepend) agar tidak menutupi kartu.
BG = """<script>function bg(){if(matchMedia('(prefers-reduced-motion:reduce)').matches)return;
const app=document.querySelector('.stApp')||document.body;
const old=document.getElementById('sc-bg-cv');if(old)old.remove();
const cv=document.createElement('canvas');cv.id='sc-bg-cv';cv.style.cssText='position:fixed;inset:0;width:100vw;height:100vh;pointer-events:none;z-index:0';
app.prepend(cv);
const x=cv.getContext('2d'),dpr=Math.min(2,devicePixelRatio||1),C=['#35C9E8','#2F7CF6','#A78BFA','#5EEAD4','#F472B6'],rc=a=>a[Math.random()*a.length|0];
let W,H,mx=.5,my=.4,sx=.5,sy=.4,T=0;
function rs(){W=innerWidth;H=innerHeight;cv.width=W*dpr;cv.height=H*dpr;x.setTransform(dpr,0,0,dpr,0,0)}rs();addEventListener('resize',rs);
const O=[[.2,.25,C[2],.9],[.8,.2,C[0],.85],[.72,.8,C[4],.65],[.25,.85,C[1],.8]].map((o,i)=>({a:o[0],b:o[1],c:o[2],k:o[3],p:i*1.7}));
const S=[...Array(28)].map(()=>({x:Math.random()*W,y:Math.random()*H,z:.3+Math.random()*.8,c:rc(C),t:Math.random()*6,r:5+Math.random()*7})),F=[];
addEventListener('mousemove',e=>{mx=e.clientX/W;my=e.clientY/H;if(Math.random()<.32&&F.length<90)F.push({x:e.clientX,y:e.clientY,vx:(Math.random()-.5)*1.1,vy:-.35-Math.random()*.65,l:.95,c:rc(C),sz:2+Math.random()*2})},{passive:true});
function L(){T+=.007;sx+=(mx-sx)*.05;sy+=(my-sy)*.05;x.clearRect(0,0,W,H);x.globalCompositeOperation='lighter';
O.forEach(o=>{const px=(o.a+Math.sin(T+o.p)*.06)*W+(sx-.5)*125*o.k,py=(o.b+Math.cos(T*.8+o.p)*.06)*H+(sy-.5)*125*o.k,r=Math.max(W,H)*.31,g=x.createRadialGradient(px,py,0,px,py,r);g.addColorStop(0,o.c+'33');g.addColorStop(1,o.c+'00');x.fillStyle=g;x.fillRect(px-r,py-r,2*r,2*r)});
x.globalCompositeOperation='source-over';
S.forEach(s=>{s.t+=.012;s.y-=.12*s.z;if(s.y<-20){s.y=H+20;s.x=Math.random()*W}const px=s.x-(sx-.5)*60*s.z+Math.sin(s.t)*8,py=s.y-(sy-.5)*40*s.z;x.globalAlpha=.16+.24*Math.pow(Math.sin(s.t*2),2);x.fillStyle=s.c;x.fillRect(px-.75,py-s.r/2,1.5,s.r);x.fillRect(px-s.r/2,py-.75,s.r,1.5)});
F.forEach(f=>{f.x+=f.vx;f.y+=f.vy;f.vy+=.02;f.l-=.02;x.globalAlpha=Math.max(0,Math.min(.75,f.l));x.fillStyle=f.c;x.fillRect(f.x-f.sz/2,f.y-f.sz/2,f.sz,f.sz)});
x.globalAlpha=1;for(let i=F.length-1;i>=0;i--)if(F[i].l<=0)F.splice(i,1);requestAnimationFrame(L)}L()}
try{const P=window.parent;if(!P.__scbg_clean){P.__scbg_clean=1;const s=P.document.createElement('script');s.textContent='('+bg.toString()+')()';P.document.body.appendChild(s)}}catch(e){}</script>"""

# Chilly Playground: kotak interaktif maskot Chilly di sisi kanan Hero
PLAY = """<style>*{box-sizing:border-box}body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text",sans-serif;color:#E2E8F0;user-select:none}svg{overflow:visible}
.p{position:relative;border-radius:26px;padding:14px;background:linear-gradient(180deg,rgba(255,255,255,.07),rgba(255,255,255,.025));border:1px solid rgba(255,255,255,.1);box-shadow:inset 0 1px 0 rgba(255,255,255,.2);overflow:hidden}
.p::before{content:"";position:absolute;inset:0;background:radial-gradient(55% 45% at 50% 42%,rgba(53,201,232,.2),transparent 70%),radial-gradient(40% 30% at 88% 92%,rgba(255,77,157,.14),transparent 70%)}
.st{position:relative;height:305px}.rg{position:absolute;left:50%;top:48%;width:200px;height:200px;border-radius:50%;border:1px solid rgba(53,201,232,.3);animation:pl 3.6s ease-out infinite}
@keyframes pl{0%{transform:translate(-50%,-50%) scale(.6);opacity:.9}100%{transform:translate(-50%,-50%) scale(1.25);opacity:0}}
#ch{position:absolute;left:50%;top:48%;transform:translate(-50%,-50%);cursor:pointer;filter:drop-shadow(0 0 24px var(--c,#35C9E8))}#ch:hover svg{animation:wg .5s}@keyframes wg{25%{transform:rotate(-6deg)}75%{transform:rotate(6deg)}}
.fl{animation:fy 2.8s ease-in-out infinite}@keyframes fy{50%{transform:translateY(-5px)}}.e{transform-box:fill-box;transform-origin:center;animation:bl 4.6s infinite}@keyframes bl{0%,94%,100%{transform:scaleY(1)}97%{transform:scaleY(.1)}}
.nd{position:absolute;padding:7px 12px;border-radius:14px;cursor:pointer;background:rgba(10,18,32,.74);border:1px solid rgba(255,255,255,.12);box-shadow:inset 0 1px 0 rgba(255,255,255,.18);animation:fy 4s ease-in-out infinite;transition:border-color .2s,transform .3s cubic-bezier(.34,1.56,.64,1)}.nd:hover{border-color:#35C9E8;transform:scale(1.08)}
.nd b{font-size:12px;display:block}.nd small{font:10px "SF Mono",ui-monospace,monospace;color:#7E8A9C}.nd i{display:inline-block;width:6px;height:6px;border-radius:50%;margin-right:6px}
.isl{position:relative;display:flex;gap:8px;align-items:center;justify-content:center;width:fit-content;max-width:100%;margin:4px auto 10px;padding:7px 14px;border-radius:999px;font:600 12.5px -apple-system,sans-serif;background:rgba(5,10,20,.82);border:1px solid rgba(255,255,255,.14)}.isl i{flex:none;width:7px;height:7px;border-radius:50%;background:#4ADE80;box-shadow:0 0 8px #4ADE80}
.dk{position:relative;display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:10px 12px;border-radius:16px;background:rgba(5,10,20,.55);border:1px solid rgba(255,255,255,.08)}.dk span{font-size:11px;color:#7E8A9C;margin-right:4px}
.dk button{cursor:pointer;font:600 11px -apple-system,sans-serif;color:#CBD5E1;padding:5px 11px;border-radius:999px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.12);transition:transform .3s cubic-bezier(.34,1.56,.64,1)}.dk button:hover{transform:translateY(-2px);border-color:#35C9E8}.dk button:active{transform:scale(.9)}.dk button.on{background:linear-gradient(180deg,#3D8BFF,#2F7CF6);border-color:#2F7CF6;color:#fff;box-shadow:0 0 18px rgba(47,124,246,.6)}
.pa{position:absolute;pointer-events:none;font-size:18px;z-index:5}
@media(max-width:480px){.st{height:275px}#cs{width:112px;height:112px}.nd small{display:none}.nd{padding:5px 9px}.rg{width:160px;height:160px}}</style>
<div class="p"><div class="st" id="st"><div class="rg"></div><div class="rg" style="animation-delay:1.2s"></div><div class="rg" style="animation-delay:2.4s"></div><div id="ch"></div>
<div class="nd" style="left:5%;top:3%" data-m="scan" data-t="A6.01 is free and the AC is cold."><b><i style="background:#4ADE80"></i>A6.01</b><small>Floor 06 · Free</small></div>
<div class="nd" style="right:3%;top:2%" data-m="vibe" data-t="Kantin at 56%: safe to pull up."><b><i style="background:#FFB020"></i>Kantin</b><small>56% Crowd</small></div>
<div class="nd" style="left:0;top:40%" data-m="lockin" data-t="Lab 1101 has 46 PCs open. Lock in."><b><i style="background:#22D3EE"></i>Lab 1101</b><small>46 PCs Open</small></div>
<div class="nd" style="right:0;top:38%" data-m="overheat" data-t="Lounge at 92%. Cooked. Find another spot."><b><i style="background:#FF3B5C"></i>Lounge</b><small>92% Peak</small></div>
<div class="nd" style="left:6%;bottom:2%" data-m="flex" data-t="SLCM synced. Timetable looking clean."><b><i style="background:#35C9E8"></i>SLCM</b><small>Timetable</small></div>
<div class="nd" style="right:4%;bottom:0" data-m="radar" data-t="AI cams online. YOLOv8 counting heads."><b><i style="background:#35C9E8"></i>AI Cam</b><small>YOLOv8 HUD</small></div></div>
<div class="isl"><i></i><span id="msg"></span> ▾</div><div class="dk" id="dk"><span>Chilly can:</span></div></div>
<script>const M={
chill:{c:'#35C9E8',m:'M50 76q10 8 20 0',em:'🧊✨',acc:''},
scan:{c:'#35C9E8',m:'M52 76h16',em:'🔍📡',acc:'<rect x="29" y="40" width="62" height="3" rx="1.5" fill="#35C9E8" opacity=".8"><animate attributeName="y" values="40;80;40" dur="1.3s" repeatCount="indefinite"/></rect>'},
lockin:{c:'#2F7CF6',m:'M52 76h16',em:'🎧📚',acc:'<path d="M20 54q0-38 40-38t40 38" fill="none" stroke="#2F7CF6" stroke-width="5"/><rect x="9" y="50" width="13" height="26" rx="6" fill="#2F7CF6"/><rect x="98" y="50" width="13" height="26" rx="6" fill="#2F7CF6"/>'},
overheat:{c:'#FF4D5E',m:'M50 79q10-9 20 0',em:'🔥🥵',acc:'<path d="M98 42q5 9 0 13-5-4 0-13z" fill="#7DD3FC"/><circle cx="40" cy="14" r="4" fill="#94A3B8" opacity=".6"><animate attributeName="cy" values="18;-6" dur="1s" repeatCount="indefinite"/></circle><circle cx="78" cy="14" r="3" fill="#94A3B8" opacity=".5"><animate attributeName="cy" values="16;-8" dur="1.4s" repeatCount="indefinite"/></circle>'},
flex:{c:'#35C9E8',m:'M48 75q12 12 24 0',em:'💪😎',acc:'<path d="M26 48h68v14q0 9-9 9H70q-6 0-6-8h-8q0 8-6 8H35q-9 0-9-9z" fill="#05070C" stroke="#35C9E8" stroke-width="2.5"/><rect x="2" y="60" width="14" height="22" rx="7" fill="#35C9E8"/><rect x="104" y="60" width="14" height="22" rx="7" fill="#35C9E8"/>'},
vibe:{c:'#C084FC',m:'M50 74q10 11 20 0',em:'🎶✨',acc:'<circle cx="35" cy="71" r="5" fill="#FF7AB6" opacity=".75"/><circle cx="85" cy="71" r="5" fill="#FF7AB6" opacity=".75"/>'},
afk:{c:'#7E8A9C',m:'M54 78h12',em:'💤😴',acc:'<text x="94" y="26" font-size="16" fill="#94A3B8" font-weight="700">z<animate attributeName="y" values="26;6" dur="2s" repeatCount="indefinite"/></text>'},
radar:{c:'#35C9E8',m:'M52 76q8 5 16 0',em:'📡🔍',acc:'<circle cx="60" cy="60" r="30" fill="none" stroke="#35C9E8" stroke-width="2"><animate attributeName="r" values="30;66" dur="1.5s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur="1.5s" repeatCount="indefinite"/></circle>'},
grass:{c:'#4ADE80',m:'M50 76q10 8 20 0',em:'🌱🦋',acc:'<path d="M60 24V8M60 16l10-8M60 16L50 8" stroke="#4ADE80" stroke-width="3.5" fill="none" stroke-linecap="round"/>'}};
const Q=['ok bet.','stop it, that tickles','lowkey A6.01 is the best spot','main character energy only','no thoughts, head empty, rooms free','skill issue (not mine)'];
const A=[['scan rooms','scan','Scanning all floors… A6.01 is wide open!'],['lock in','lockin','Lock-in mode on. Phone face down, notifs muted.'],['overheat','overheat','Too many deadlines at once… cooling down.'],['flex','flex','DDP 1 quiz done. Absolutely flexing.'],['vibe check','vibe','Vibe check passed. Kantin is mid, Lounge is cooked.'],['afk','afk','Power nap between DDP1 & Calculus. brb.'],['radar pulse','radar','Radar pulse sent. 4 chill spots detected.'],['touch grass','grass','Touching grass outside Gedung Baru. Back in 5.']];
const ch=document.getElementById('ch'),msg=document.getElementById('msg'),stg=document.getElementById('st'),dk=document.getElementById('dk');let tm,ck=0,ct;
function eyes(m){const s='stroke-width="3.5" fill="none" stroke-linecap="round"';
if(m=='overheat')return '<path d="M40 52l10 10m0-10L40 62M70 52l10 10m0-10L70 62" stroke="#FF4D5E" '+s+'/>';
if(m=='vibe')return '<path d="M40 62q5-11 10 0M70 62q5-11 10 0" stroke="#C084FC" '+s+'/>';
if(m=='afk')return '<path d="M40 57q5 6 10 0M70 57q5 6 10 0" stroke="#7E8A9C" '+s+'/>';
const h=m=='lockin'?5:15;return '<rect class="e" x="41" y="'+(59-h/2)+'" width="9" height="'+h+'" rx="4.5"/><rect class="e" x="70" y="'+(59-h/2)+'" width="9" height="'+h+'" rx="4.5"/>'}
function svg(m){const k=M[m],c=k.c;return '<svg id="cs" viewBox="0 0 120 120" width="144" height="144"><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#16345A"/><stop offset="1" stop-color="#091422"/></linearGradient></defs><g class="fl"><path d="M60 24V12" stroke="'+c+'" stroke-width="3" stroke-linecap="round"/><circle cx="60" cy="9" r="5" fill="#FF5C8A"><animate attributeName="r" values="5;6.5;5" dur="1.2s" repeatCount="indefinite"/></circle><rect x="16" y="24" width="88" height="74" rx="28" fill="url(#g)" stroke="'+c+'" stroke-width="3"/><rect x="29" y="38" width="62" height="46" rx="18" fill="#03060C"/><g id="ey" fill="'+c+'">'+eyes(m)+'</g><path d="'+k.m+'" stroke="'+c+'" stroke-width="3" fill="none" stroke-linecap="round"/>'+k.acc+'</g></svg>'}
function pop(m){const r=ch.getBoundingClientRect(),o=stg.getBoundingClientRect(),em=Array.from(M[m].em);for(let i=0;i<7;i++){const e=document.createElement('span');e.className='pa';e.textContent=em[i%em.length];e.style.left=(r.left-o.left+r.width/2)+'px';e.style.top=(r.top-o.top+r.height/2)+'px';stg.appendChild(e);const a=Math.random()*6.28,d=55+Math.random()*75;e.animate([{transform:'translate(0,0) scale(.5)',opacity:1},{transform:'translate('+Math.cos(a)*d+'px,'+(Math.sin(a)*d-35)+'px) scale(1.2) rotate('+(Math.random()*50-25)+'deg)',opacity:0}],{duration:950,easing:'cubic-bezier(.2,.8,.3,1)'}).onfinish=()=>e.remove()}}
function set(m,t,b){ch.innerHTML=svg(m);ch.style.setProperty('--c',M[m].c);msg.textContent=t;dk.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));ch.animate([{transform:'translate(-50%,-50%) scale(1)'},{transform:'translate(-50%,-50%) scale(1.16,.86)'},{transform:'translate(-50%,-50%) scale(.94,1.06)'},{transform:'translate(-50%,-50%) scale(1)'}],{duration:420});pop(m);clearTimeout(tm);if(m!='chill')tm=setTimeout(()=>set('chill','Chilly is chilling. Poke me or pick a move.'),7000)}
function party(){set('vibe','PARTY MODE: Chilly is unhinged ✨');let n=0;const iv=setInterval(()=>{pop('vibe');pop('flex');if(++n>5)clearInterval(iv)},260)}
dk.insertAdjacentHTML('beforeend',A.map(a=>'<button>'+a[0]+'</button>').join(''));dk.querySelectorAll('button').forEach((b,i)=>b.onclick=()=>set(A[i][1],A[i][2],b));
document.querySelectorAll('.nd').forEach(n=>n.onclick=()=>set(n.dataset.m,n.dataset.t));
ch.onclick=()=>{ck++;clearTimeout(ct);ct=setTimeout(()=>ck=0,1000);if(ck>=5){ck=0;party();return}const k=Object.keys(M);set(k[Math.random()*k.length|0],Q[Math.random()*Q.length|0])};
document.addEventListener('mousemove',e=>{const g=document.getElementById('ey');if(!g)return;const r=ch.getBoundingClientRect(),cl=v=>Math.max(-1,Math.min(1,v/160));g.setAttribute('transform','translate('+cl(e.clientX-r.left-r.width/2)*4+' '+cl(e.clientY-r.top-r.height/2)*3+')')});
function fit(){try{frameElement.style.height=document.querySelector('.p').offsetHeight+4+'px'}catch(e){}}
dk.querySelector('button').click();addEventListener('resize',fit);setTimeout(fit,150);fit();</script>"""

# Command Deck: radar interaktif 8 ruangan + slider jam + filter kebutuhan + tombol check-in
DECK = """<style>*{box-sizing:border-box}body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text",sans-serif;color:#E2E8F0}
.p{border-radius:24px;padding:18px;background:linear-gradient(180deg,rgba(255,255,255,.07),rgba(255,255,255,.025));border:1px solid rgba(255,255,255,.11);box-shadow:inset 0 1px 0 rgba(255,255,255,.2)}
.hd{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}.ti{display:flex;align-items:center;gap:10px;font:700 15px -apple-system,"SF Pro Display",sans-serif}.ti i{width:9px;height:9px;border-radius:50%;background:#22D3EE;box-shadow:0 0 10px #22D3EE}
.bd{font:700 10px "SF Mono",ui-monospace,monospace;padding:3px 8px;border-radius:7px;color:#5EEAD4;background:rgba(34,211,238,.12);border:1px solid rgba(34,211,238,.4)}
.tb{display:flex;gap:4px;padding:4px;border-radius:999px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.08)}
button{cursor:pointer;font:600 12px -apple-system,sans-serif;color:#94A3B8;padding:6px 13px;border-radius:999px;background:none;border:1px solid transparent;transition:transform .3s cubic-bezier(.34,1.56,.64,1)}button:hover{color:#fff}button:active{transform:scale(.92)}button.on{background:linear-gradient(180deg,#3D8BFF,#2F7CF6);color:#fff;box-shadow:0 0 16px rgba(47,124,246,.5)}
.tl{display:flex;gap:14px;align-items:center;flex-wrap:wrap;margin-top:12px;padding:10px 14px;border-radius:16px;background:rgba(5,10,20,.55);border:1px solid rgba(255,255,255,.08)}.tl small{display:block;font-size:9px;color:#7E8A9C;letter-spacing:.08em}.tl .t{font:700 15px "SF Mono",ui-monospace,monospace;color:#5EEAD4}
.sl{flex:1;min-width:200px}input[type=range]{width:100%;accent-color:#22D3EE}.lb{display:flex;justify-content:space-between;font:9px "SF Mono",ui-monospace,monospace;color:#7E8A9C}
.cp{display:flex;gap:6px;flex-wrap:wrap}.cp button{border-color:rgba(255,255,255,.1)}.cp button.on{background:rgba(34,211,238,.15);border-color:#22D3EE;color:#5EEAD4;box-shadow:none}
.g{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-top:12px}.c{position:relative;cursor:pointer;padding:12px 14px;border-radius:16px;background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.1);transition:transform .3s cubic-bezier(.34,1.56,.64,1),opacity .3s,border-color .2s}.c:hover{transform:translateY(-3px) rotate(-.5deg)}.c.s{border-color:#22D3EE;background:rgba(34,211,238,.09);box-shadow:0 0 20px rgba(34,211,238,.22)}.c.x{opacity:.25}
.c small{display:block;font-size:10px;color:#7E8A9C}.c b{display:block;font:700 15px -apple-system,sans-serif;margin:3px 0 2px}.d{position:absolute;right:12px;top:12px;width:8px;height:8px;border-radius:50%}
.pb{height:4px;border-radius:4px;background:rgba(255,255,255,.1);margin:8px 0;overflow:hidden}.pb i{display:block;height:100%;border-radius:4px;transition:width .5s}.c em{font-style:normal;font-size:10px;font-weight:600;padding:2px 8px;border-radius:7px;background:rgba(255,255,255,.07)}
.tk{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin-top:12px;padding:10px 14px;border-radius:16px;background:rgba(34,211,238,.07);border:1px solid rgba(34,211,238,.22)}.tk .m{flex:1;min-width:180px}.tk b{display:block;font-size:13px}.tk small{font-size:11px;color:#94A3B8}.tk button.bp{background:linear-gradient(180deg,#3D8BFF,#2F7CF6);color:#fff}.tk button.bo{color:#5EEAD4;border-color:#22D3EE}
.rw{grid-column:1/-1;display:flex;gap:12px;align-items:center;font-size:13px}.rw b{width:110px;margin:0}.rw .pb{flex:1;margin:0}.hw{grid-column:1/-1;font-size:13px;color:#CBD5E1;padding:4px 2px}
@media(max-width:640px){.g{grid-template-columns:repeat(2,1fr)}}
/*CH*/</style>
<div class="p"><div class="hd"><div class="ti"><i></i>SpaceChill Command Deck<span class="bd" id="bd"></span></div><div class="tb" id="tb"></div></div>
<div class="tl"><div><small>CAMPUS TIMELINE</small><div class="t" id="tt"></div></div><div class="sl"><input type="range" id="sl" step=".25"><div class="lb" id="lb"></div></div><div class="cp" id="cp"></div></div>
<div class="g" id="g"></div>
<div class="tk">__CH__<div class="m"><b id="k1"></b><small id="k2"></small></div><button class="bp" id="ci"></button><button class="bo" id="bs">Best Spot</button></div></div>
<script>const R=[
{c:'Room A6.01',z:'Gedung Baru · F06',b:[[13,15]],t:'Cold AC · Outlets',k:'q'},
{c:'Room A2.51',z:'Gedung Baru · F02',b:[[14,16]],t:'Quiet Study Zone',k:'q'},
{c:'Audit A2.01',z:'Gedung Baru · F02',b:[],t:'Spacious · 120 Cap',k:'g'},
{c:'Lab 1101/1103',z:'Gedung Lama · F01',b:[[12.5,14]],t:'46 PCs · Near Kantin',k:'p'},
{c:'Kantin Pacil',z:'Public Zone',p:1,t:'Short Queue',k:'e'},
{c:'Student Lounge',z:'Public Zone',p:2,t:'Cold AC',k:'e'},
{c:'Room A3.06',z:'Gedung Baru · F03',b:[[9,13.5]],t:'Reported / Active',k:'g'},
{c:'Lab A1.01',z:'Gedung Baru · F01',b:[[9,14]],t:'Reported / Active',k:'p'}];
const CI={},$=i=>document.getElementById(i),d0=new Date(Date.now()+(new Date().getTimezoneOffset()+420)*60000),t0=Math.round((d0.getHours()+d0.getMinutes()/60)*4)/4;let tab=0,f='',sel=0,t=t0;
const F=h=>{h=(h+24)%24;const H=Math.floor(h),M=Math.round((h-H)*60);return String(H).padStart(2,'0')+':'+String(M).padStart(2,'0')},U=d=>{const h=Math.floor(d),m=Math.round((d-h)*60);return h?h+'h'+(m?' '+m+'m':''):m+'m'};
function S(r){if(r.p){const w=Math.exp(-Math.pow(t-12.5,2)/4),p=Math.min(98,Math.round(r.p==1?25+55*w:60+60*w));return{p,o:p<75,x:p+'% '+(p<40?'Quiet':p<75?'Moderate':'Full')}}
if(r.b.some(a=>t>=a[0]&&t<a[1]))return{p:90,o:false,x:'Occupied · In Use'};
const n=r.b.map(a=>a[0]).filter(s=>s>t).sort((a,b)=>a-b)[0];return n?{p:12+Math.max(0,3-(n-t))*6,o:true,d:n-t,x:'Free for '+U(n-t)}:{p:10,o:true,d:99,x:'Free all afternoon'}}
function draw(){const L=R.map(S),g=$('g');$('bd').textContent=L.filter(s=>s.o).length+' OPEN SPOTS';$('tt').textContent=F(t)+' WIB'+(t==t0?' · NOW':'');
$('tb').innerHTML=['Live Pulse','Building Radar','How It Works'].map((n,i)=>'<button class="'+(i==tab?'on':'')+'" data-tab="'+i+'">'+n+'</button>').join('');
$('cp').innerHTML=[['','All'],['q','Quiet Focus'],['g','Group Work'],['p','Need a PC'],['e','Eat & Chill']].map(a=>'<button class="'+(a[0]==f?'on':'')+'" data-k="'+a[0]+'">'+a[1]+'</button>').join('');
if(tab==0)g.innerHTML=R.map((r,i)=>{const s=L[i],c=s.p<40?'#22D3EE':s.p<75?'#FFB020':'#FF3B5C';return '<div class="c'+(i==sel?' s':'')+(f&&r.k!=f?' x':'')+'" data-i="'+i+'"><span class="d" style="background:'+c+'"></span><small>'+r.z+'</small><b>'+r.c+'</b><small>'+s.x+(CI[i]?' · +'+CI[i]+' here':'')+'</small><div class="pb"><i style="width:'+s.p+'%;background:'+c+'"></i></div><em>'+r.t+'</em></div>'}).join('');
else if(tab==1){const Z={};R.forEach((r,i)=>{const k=r.z.split(' · ')[0];Z[k]=Z[k]||[0,0];Z[k][1]++;if(L[i].o)Z[k][0]++});g.innerHTML=Object.keys(Z).map(k=>'<div class="rw"><b>'+k+'</b><div class="pb"><i style="width:'+Z[k][0]/Z[k][1]*100+'%;background:#22D3EE"></i></div><span>'+Z[k][0]+'/'+Z[k][1]+' free</span></div>').join('')}
else g.innerHTML=['1 · SLCM timetables tell us which rooms are booked.','2 · Student pings show how packed Kantin and Lounge feel right now.','3 · YOLOv8 cams count heads so the numbers stay honest.'].map(x=>'<div class="hw">'+x+'</div>').join('');
const s=L[sel],r=R[sel];$('k1').textContent=r.c+' — '+(s.o?'Open & ready':'Busy right now')+(CI[sel]?' ('+CI[sel]+' checked in)':'');$('k2').textContent=s.x+' · Next 16:00 · SLCM Timetable · Verified open.';$('ci').textContent='+ Check-In · '+r.c.split(' ').pop().split('/')[0];
try{frameElement.style.height=document.querySelector('.p').offsetHeight+4+'px'}catch(e){}}
const sl=$('sl');sl.min=t0-2;sl.max=t0+2;sl.value=t0;sl.oninput=()=>{t=+sl.value;draw()};$('lb').innerHTML=[-2,-1,0,1,2].map(k=>'<span>'+F(t0+k)+'</span>').join('');
document.addEventListener('click',e=>{const x=e.target.closest('button,.c');if(!x)return;
if(x.dataset.tab!=null)tab=+x.dataset.tab;else if(x.dataset.k!=null)f=x.dataset.k;else if(x.classList.contains('c'))sel=+x.dataset.i;
else if(x.id=='ci'){CI[sel]=(CI[sel]||0)+1;x.animate([{transform:'scale(1)'},{transform:'scale(1.15)'},{transform:'scale(1)'}],{duration:350})}
else if(x.id=='bs'){const L=R.map(S);let b=-1,bd=-1;L.forEach((s,i)=>{if(R[i].b&&s.o&&s.d>bd){bd=s.d;b=i}});if(b>=0)sel=b}
draw()});draw();addEventListener('resize',draw);</script>"""

# AI Vision HUD: simulasi kamera deteksi orang (YOLOv8) + panel telemetri FPS & headcount
VIS = """<style>*{box-sizing:border-box}body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text",sans-serif;color:#E2E8F0}
.w{display:flex;gap:14px}.v{position:relative;flex:2;aspect-ratio:16/9;border-radius:18px;overflow:hidden;border:1px solid rgba(53,201,232,.35);box-shadow:0 0 40px rgba(53,201,232,.12),inset 0 1px 0 rgba(255,255,255,.2);background:#02050A}
canvas{width:100%;height:100%;display:block}
.live,.cnt{position:absolute;top:10px;font:700 11px "SF Mono",ui-monospace,monospace;padding:4px 10px;border-radius:999px}.live{left:12px;background:rgba(255,59,92,.18);border:1px solid rgba(255,59,92,.5)}.cnt{right:12px;background:rgba(0,0,0,.55);border:1px solid rgba(53,201,232,.4)}
.live i{display:inline-block;width:7px;height:7px;border-radius:50%;background:#FF3B5C;margin-right:6px;animation:p 1.2s infinite}@keyframes p{50%{opacity:.25}}
.t{flex:1;min-width:210px;padding:16px;border-radius:18px;background:linear-gradient(180deg,rgba(255,255,255,.07),rgba(255,255,255,.03));border:1px solid rgba(255,255,255,.1);box-shadow:inset 0 1px 0 rgba(255,255,255,.2)}
.t h4{margin:0 0 10px;font:700 15px -apple-system,"SF Pro Display",sans-serif;letter-spacing:-.02em}
.r{display:flex;justify-content:space-between;gap:8px;padding:7px 0;border-bottom:1px solid rgba(255,255,255,.07);font-size:13px;color:#A9B4C4}.r b{font:600 12px "SF Mono",ui-monospace,monospace;color:#fff;text-align:right}
.bar{height:8px;border-radius:9px;background:rgba(255,255,255,.1);margin-top:12px;overflow:hidden}.bar i{display:block;height:100%;width:0;background:linear-gradient(90deg,#35C9E8,#2F7CF6);transition:width .5s}
@media(max-width:640px){.w{flex-direction:column}.t{min-width:0}}</style>
<div class="w"><div class="v"><canvas id="c" width="640" height="360"></canvas><span class="live"><i></i>LIVE</span><span class="cnt" id="cn"></span></div>
<div class="t"><h4>Inference Telemetry</h4><div class="r">Model<b>YOLOv8n</b></div><div class="r">Camera<b>__CAM__</b></div><div class="r">FPS<b id="fp"></b></div><div class="r">Latency<b id="lt"></b></div><div class="r">Confidence ≥<b>__TH__</b></div><div class="r">Headcount<b id="hc"></b></div><div class="bar"><i id="bf"></i></div></div></div>
<script>const CAP=__CAP__,N=__N__,TH=__TH__,W=640,H=360,x=document.getElementById('c').getContext('2d');let k=0;
const P=[...Array(N)].map(()=>({x:60+Math.random()*520,y:130+Math.random()*190,vx:(Math.random()-.5)*.6,vy:(Math.random()-.5)*.3,s:.8+Math.random()*.5,c:.55+Math.random()*.43}));
function fr(){x.fillStyle='#050B14';x.fillRect(0,0,W,H);const g=x.createLinearGradient(0,100,0,H);g.addColorStop(0,'#0B1A2C');g.addColorStop(1,'#050B14');x.fillStyle=g;x.fillRect(0,100,W,H);
x.strokeStyle='rgba(53,201,232,.12)';x.lineWidth=1;for(let i=-8;i<=8;i++){x.beginPath();x.moveTo(W/2+i*20,100);x.lineTo(W/2+i*110,H);x.stroke()}for(let j=0;j<6;j++){const y=100+j*j*8+j*10;x.beginPath();x.moveTo(0,y);x.lineTo(W,y);x.stroke()}
k=0;P.forEach(p=>{p.x+=p.vx;p.y+=p.vy;if(p.x<40||p.x>W-60)p.vx*=-1;if(p.y<130||p.y>H-20)p.vy*=-1;p.c=Math.min(.99,Math.max(.4,p.c+(Math.random()-.5)*.02));
const sc=p.s*p.y/200,w=26*sc,h=62*sc;x.fillStyle='#16324F';x.beginPath();x.arc(p.x,p.y-h+8*sc,8*sc,0,7);x.fill();x.fillRect(p.x-w/2,p.y-h+16*sc,w,h-16*sc);
if(p.c>=TH){k++;x.strokeStyle='#35C9E8';x.lineWidth=1.5;x.strokeRect(p.x-w/2-4,p.y-h-4,w+8,h+10);x.fillStyle='#35C9E8';x.fillRect(p.x-w/2-4,p.y-h-18,66,14);x.fillStyle='#02050A';x.font='bold 10px ui-monospace,monospace';x.fillText('person '+p.c.toFixed(2),p.x-w/2-1,p.y-h-7)}});
document.getElementById('cn').textContent='count '+k+' / '+CAP}
function tl(){document.getElementById('fp').textContent=(28+Math.random()*3).toFixed(1);document.getElementById('lt').textContent=(11+Math.random()*4).toFixed(0)+' ms';document.getElementById('hc').textContent=k+' / '+CAP+' ('+Math.round(k/CAP*100)+'%)';document.getElementById('bf').style.width=Math.min(100,k/CAP*100)+'%'}
fr();tl();setInterval(fr,50);setInterval(tl,600);</script>"""

# 6. CALLBACK TOMBOL & MODAL POP-UP (@st.dialog)
def go(p): ss.page = p                      # Pindah halaman saat tombol CTA diklik
def toggle_fav(c): ss.favs = ss.favs ^ {c}  # Tambah/hapus ruangan dari daftar pin (★)
# def bump(n, i): ss.areas[n]["react"][i] += 1  # Tambah angka reaksi (Worth it / Cold AC / Skip)
# def bump(n, i):
#     # Urutan reaction sesuai tombol di aplikasi
#     reaction_types = ["worth_it", "cold_ac", "skip"]
#     # Simpan reaction ke database
#     backend.add_reaction(n, reaction_types[i])
#     # Perbarui angka reaction di tampilan
#     ss.areas[n]["react"][i] += 1
def bump(n, i):
    reaction_types = ["worth_it", "cold_ac", "skip"]
    backend.add_reaction(n, reaction_types[i])

# @st.dialog("Room Details")
# def room_dialog(code):
#     """Pop-up rincian jadwal SLCM 1 hari penuh ketika tombol Details diklik."""
#     r = next(x for x in ROOMS if x["code"] == code)
#     s = "open" if r["open"] else "busy"
#     rows = "".join(f'<div class="tr"><span class="mono-code">{t}</span><span class="mono-code">{c}</span></div>' for t, c in r["sch"])
#     md(f'<div class="dh"><span class="mono-code rcode">{r["code"]}</span><span class="pill {s}">{"Open now" if r["open"] else "In class"}</span></div><div class="rm">{r["b"]} · {r["f"]}</div><div class="lb">Today · SLCM timetable</div>{rows}')
#     a, b = st.columns(2)
#     a.button("Unpin ★" if code in ss.favs else "Pin ★", key="dpin", on_click=toggle_fav, args=(code,), use_container_width=True)
#     b.button("Close", key="dclose", use_container_width=True)

@st.dialog("Room Details")
def room_dialog(code):
    """Pop-up jadwal ruangan berdasarkan data SLCM di database."""

    r = next(x for x in ROOMS if x["code"] == code)
    status = backend.get_room_status(code)
    schedules = backend.get_room_daily_schedule(code)

    s = "open" if status["status"] == "Available" else "busy"

    rows = ""

    
    
    for item in schedules:
        is_current = (
            status["status"] == "Occupied"
            and item["course_name"] == status["course"]
            and item["class_name"] == status["class"]
        )

        marker = ' <strong>· NOW</strong>' if is_current else ''

        rows += (
            f'<div class="tr">'
            f'<span class="mono-code">{item["start_time"]}–{item["end_time"]}</span>'
            f'<span>{item["course_name"]} · {item["class_name"]}{marker}</span>'
            f'</div>'
        )



    if not rows:
        rows = '<div class="tr">Tidak ada jadwal kuliah hari ini.</div>'

    md(
        f'<div class="dh">'
        f'<span class="mono-code rcode">{r["code"]}</span>'
        f'<span class="pill {s}">'
        f'{"Open now" if status["status"] == "Available" else "In class"}'
        f'</span></div>'
        f'<div class="rm">{r["b"]} · {r["f"]}</div>'
        f'<div class="lb">'
        f'{"Kelas selesai pukul " + status["end_time"] if status["status"] == "Occupied" else "Ruangan sedang tidak digunakan."}'
        f'</div>'
        f'<div class="lb">Today · SLCM timetable</div>'
        f'{rows}'
    )

    a, b = st.columns(2)

    a.button(
        "Unpin ★" if code in ss.favs else "Pin ★",
        key="dpin",
        on_click=toggle_fav,
        args=(code,),
        use_container_width=True
    )

    b.button("Close", key="dclose", use_container_width=True)


# @st.dialog("Report Live Condition")
# def report_dialog(name):
#     """Pop-up laporan keramaian 2 detik untuk memperbarui kartu Kantin/Lounge secara langsung."""
#     a = ss.areas[name]
#     pct = st.slider(f"How packed is {name} right now?", 0, 100, a["pct"])
#     tags = st.multiselect("Campus tags", TAGS, default=a["tags"])
#     ping = st.text_input("Short ping (optional)", max_chars=60, placeholder="e.g. Meja kosong di sisi kiri")
#     if st.button("Send 2-second report", type="primary", use_container_width=True):
#         a["pct"], a["tags"] = pct, tags
#         if ping.strip(): a["pings"] = ([["now", ping.strip()]] + a["pings"])[:4]
#         st.rerun()
# yg diatas diganti dengan yg dibawah inih
@st.dialog("Report Live Condition")
def report_dialog(name):
    """Menyimpan laporan kondisi area ke database."""
    a = ss.areas[name]
    pct = st.slider(
        f"How packed is {name} right now?",
        0, 100, a["pct"]
    )
    tags = st.multiselect(
        "Campus tags",
        TAGS,
        default=a["tags"]
    )
    ping = st.text_input(
        "Short ping (optional)",
        max_chars=60,
        placeholder="e.g. Meja kosong di sisi kiri"
    )
    if st.button(
        "Send 2-second report",
        type="primary",
        use_container_width=True
    ):
        # Simpan laporan ke database SQLite
        backend.add_report(
            area_name=name,
            occupancy=pct,
            tags=tags,
            message=ping.strip()
        )
        # Perbarui tampilan aplikasi
        a["pct"], a["tags"] = pct, tags

        if ping.strip():
            a["pings"] = (
                [["now", ping.strip()]] + a["pings"]
            )[:4]
        st.success("Report successfully saved!")
        st.rerun()


# 7. KOMPONEN KARTU & 4 HALAMAN UTAMA
def ring_card(tag, val, sub, pct, col):
    """Membuat 1 kartu ringkasan KPI dengan grafik cincin persentase (SVG)."""
    return (f'<div class="glass k2"><div><span class="ktag" style="color:{col}">{tag}</span><div class="kv">{val}</div><div class="kl">{sub}</div></div>'
            f'<svg viewBox="0 0 64 64" width="66" height="66"><circle cx="32" cy="32" r="26" fill="none" stroke="rgba(255,255,255,.09)" stroke-width="6"/>'
            f'<circle cx="32" cy="32" r="26" fill="none" stroke="{col}" stroke-width="6" stroke-linecap="round" stroke-dasharray="{pct * 1.634:.1f} 163.4" transform="rotate(-90 32 32)"/>'
            f'<text x="32" y="36" text-anchor="middle" font-size="12" font-weight="700" fill="#fff">{pct}%</text></svg></div>')

def page_overview():
    """Halaman 1: Split Hero (kiri lebih naik, kanan Chilly Playground) + Command Deck + 3 KPI Ring rapat."""
    open_n = sum(r["open"] for r in ROOMS)
    kantin_pct = ss.areas["Kantin Pacil"]["pct"]

    # vertical_alignment="top" bikin tulisan "Find your spot to..." naik rapi sejajar bagian atas Playground
    L, Rr = st.columns([1, 1.05], gap="large", vertical_alignment="top")
    with L:
        md(f'<div class="hero-left"><div class="radar">{chilly("chill", 20)}<span>Fasilkom UI Radar · <b>{open_n} rooms free</b> · Kantin {kantin_pct}%</span></div>'
           '<div class="h1">Find your spot to<span class="slot"><span class="rot"><i>lock in at Pacil</i><i>grab lunch fast</i><i>chill in peace</i><i>lock in at Pacil</i></span></span>in real time.</div>'
           '<p class="sub"><span class="s1">Gatekeeping empty rooms? Not on our watch.</span><br><b>SpaceChill</b> pairs SLCM schedules, live student pings, and AI cams to show where Fasilkom is actually free.</p></div>')
        b1, b2, _ = st.columns([1.3, 1, .35])
        b1.button("Find an Open Room ↗", type="primary", on_click=go, args=("Room Directory",), use_container_width=True)
        b2.button("Kantin & Lounge", on_click=go, args=("Public Areas",), use_container_width=True)
        md('<div class="chips"><span>01 SLCM Rooms</span><span>02 Crowd Pings</span><span>03 YOLOv8 Vision</span></div>')
    with Rr:
        components.html(PLAY, height=485)

    # Command Deck: tinggi disesuaikan (465px) agar tidak ada jarak kosong besar di bawahnya
    components.html(DECK.replace("/*CH*/", CH_CSS).replace("__CH__", chilly("chill", 32)), height=465)

    # Ringkasan KPI dinamis tepat di bawah Command Deck
    mod_n = sum(40 <= a["pct"] < 75 for a in ss.areas.values())
    busy_n = sum(not r["open"] for r in ROOMS) + sum(a["pct"] >= 75 for a in ss.areas.values())
    tot = len(ROOMS) + len(ss.areas)
    md('<div class="sub-hd"><b>LIVE CAMPUS SNAPSHOT</b><i>Synced with SLCM rooms & live crowd pings</i></div>')
    cards = [
        ("Available", f"{open_n:02d}", f"{open_n} classrooms & labs open", round(open_n / tot * 100), "#22D3EE"),
        ("Moderate", f"{mod_n:02d}", "Public zones with open tables", round(mod_n / tot * 100), "#FFB020"),
        ("Occupied / Full", f"{busy_n:02d}", f"{len(ROOMS) - open_n} active classes · {sum(a['pct'] >= 75 for a in ss.areas.values())} full zone", round(busy_n / tot * 100), "#FF3B5C"),
    ]
    for c, k in zip(st.columns(3, gap="medium"), cards):
        with c: md(ring_card(*k))

# def page_rooms():
#     """Halaman 2: Spotlight Apple Glass Search Bar + filter gedung/toggle + grid 3 kolom ruangan."""
#     with st.container(key="spot"):
#         md(f'<div class="sh"><div class="stt">Spotlight Room Search<span class="live">LIVE FILTER</span></div><div class="cpill">{sum(r["open"] for r in ROOMS)} chill spots open right now ✦</div></div>')
#         c1, c2 = st.columns([1.5, 1.6], vertical_alignment="center")
#         q = c1.text_input("search", placeholder="Type room, floor, or course (A6.01, Lab, DDP 1)...", label_visibility="collapsed", key="q")
#         f = c2.radio("filter", ["All Spaces", "Gedung Baru", "Gedung Lama", "Labs Only"], horizontal=True, label_visibility="collapsed", key="flt")
#         t1, t2, _ = st.columns([1, 1.3, 2])
#         av = t1.toggle("Available only")
#         pf = t2.toggle("Pinned favorites only (★)")

#     key = {"Gedung Baru": "Gedung Baru", "Gedung Lama": "Gedung Lama", "Labs Only": "Labs"}.get(f)
#     rs = [r for r in ROOMS if (not key or r["b"] == key) and (not av or r["open"]) and (not pf or r["code"] in ss.favs)
#           and q.lower().strip() in " ".join([r["code"], r["b"], r["f"], r["cur"], r["nxt"]] + [c for _, c in r["sch"]]).lower()]
#     if not rs: md('<div class="glass empty">No room matches yet. Clear a filter or try "Lab" or "DDP 1".</div>')
#     for i in range(0, len(rs), 3):
#         for c, r in zip(st.columns(3), rs[i:i + 3]):
#             with c:
#                 s = "open" if r["open"] else "busy"
#                 md(f'<div class="glass rc"><div class="rt"><span class="mono-code rcode">{r["code"]}</span><span class="pill {s}">{"Open" if r["open"] else "In class"}</span></div>'
#                    f'<div class="rm">{r["b"]} · {r["f"]}</div><div class="rn"><span>Now</span>{r["cur"]}</div><div class="rn"><span>Next</span>{r["nxt"]}</div></div>')
#                 a, b = st.columns([1, 2.2])
#                 a.button("★" if r["code"] in ss.favs else "☆", key="f" + r["code"], on_click=toggle_fav, args=(r["code"],), use_container_width=True)
#                 if b.button("Details", key="d" + r["code"], use_container_width=True): room_dialog(r["code"])

# ganti dulu yg bagian page_rooms

def page_rooms():
    """Halaman 2: Room Directory dengan status dari database SLCM."""

    # Ambil status terbaru setiap ruangan dari database
    room_views = []

    for r in ROOMS:
        status = backend.get_room_status(r["code"])
        next_class = backend.get_next_class(r["code"])

        room_views.append({
            **r,
            "open": status["status"] == "Available",
            "cur": status["course"] if status["course"] else "Free",
            "nxt": (
                f'{next_class["course"]} · {next_class["start_time"]}'
                if next_class else "No more classes today"
            ),
            "end_time": status["end_time"]
        })


    with st.container(key="spot"):
        md(f'<div class="sh"><div class="stt">Spotlight Room Search<span class="live">LIVE FILTER</span></div><div class="cpill">{sum(r["open"] for r in room_views)} chill spots open right now ✦</div></div>')

        c1, c2 = st.columns([1.5, 1.6], vertical_alignment="center")
        q = c1.text_input(
            "search",
            placeholder="Type room, floor, or course (A6.01, Lab, DDP 1)...",
            label_visibility="collapsed",
            key="q"
        )

        f = c2.radio(
            "filter",
            ["All Spaces", "Gedung Baru", "Gedung Lama", "Labs Only"],
            horizontal=True,
            label_visibility="collapsed",
            key="flt"
        )

        t1, t2, _ = st.columns([1, 1.3, 2])
        av = t1.toggle("Available only")
        pf = t2.toggle("Pinned favorites only (★)")

    key = {
        "Gedung Baru": "Gedung Baru",
        "Gedung Lama": "Gedung Lama",
        "Labs Only": "Labs"
    }.get(f)

    rs = [
        r for r in room_views
        if (not key or r["b"] == key)
        and (not av or r["open"])
        and (not pf or r["code"] in ss.favs)
        and q.lower().strip() in " ".join(
            [r["code"], r["b"], r["f"], r["cur"], r["nxt"]]
            + [c for _, c in r["sch"]]
        ).lower()
    ]

    if not rs:
        md('<div class="glass empty">No room matches yet. Clear a filter or try "Lab" or "DDP 1".</div>')

    for i in range(0, len(rs), 3):
        for c, r in zip(st.columns(3), rs[i:i + 3]):
            with c:
                s = "open" if r["open"] else "busy"

                md(
                    f'<div class="glass rc"><div class="rt">'
                    f'<span class="mono-code rcode">{r["code"]}</span>'
                    f'<span class="pill {s}">{"Open" if r["open"] else "In class"}</span>'
                    f'</div>'
                    f'<div class="rm">{r["b"]} · {r["f"]}</div>'
                    f'<div class="rn"><span>Now</span>{r["cur"]}</div>'
                    f'<div class="rn"><span>Next</span>{r["nxt"]}</div></div>'
                )

                a, b = st.columns([1, 2.2])

                a.button(
                    "★" if r["code"] in ss.favs else "☆",
                    key="f" + r["code"],
                    on_click=toggle_fav,
                    args=(r["code"],),
                    use_container_width=True
                )

                if b.button("Details", key="d" + r["code"], use_container_width=True):
                    room_dialog(r["code"])


def area_card(n, a):
    """Kartu Kantin Pacil & Student Lounge."""

    # Ambil laporan terbaru dari database
    latest_report = backend.get_latest_report(n)

    if latest_report:
        p = latest_report["occupancy"]
        current_tags = latest_report["tags"]
    else:
        p = a["pct"]
        current_tags = a["tags"]
    k = "quiet" if p < 40 else "mod" if p < 75 else "full"
    v = {"quiet": "Ghost town, claim your throne", "mod": "Safe to pull up", "full": "Cooked, find another spot"}[k]
    m = {"quiet": "afk", "mod": "chill", "full": "overheat"}[k]
    now = min(max(wib().hour - 9, 0), 7)
    bars = "".join(f'<div class="col"><div class="bw"><div class="bar{" now" if i == now else ""}" style="height:{p if i == now else h}%"></div></div><em>{"Now" if i == now else HRS[i]}</em></div>' for i, h in enumerate(a["hrs"]))
    tags = "".join(
    f'<span class="tg">{html.escape(t)}</span>'
    for t in current_tags
)
    # Ambil laporan terbaru langsung dari database
    recent_reports = backend.get_recent_reports(n, limit=4)
    pings = "".join(
        f'<div class="pg"><b class="mono-code">{report["created_at"][11:16]}</b>'
        f'{html.escape(report["message"])}</div>'
        for report in recent_reports
        if report["message"].strip()
    )
    # Ambil jumlah reaction langsung dari database
    reaction_counts = backend.get_reaction_counts(n)
    md(f'<div class="glass area a-{k}"><div class="ah"><div><div class="an">{n}</div><div class="big">{p}%<span class="vd">· {v}</span></div></div>{chilly(m, 56)}</div>'
       f'<div class="ob"><i style="width:{p}%"></i></div><div class="tgs">{tags}</div><div class="lb">Popular times</div><div class="pt">{bars}</div>'
       f'<div class="lb">Recent student pings</div>{pings}</div>')
    # cols = st.columns(3)
    # for i, lab in enumerate(["🔥 Worth it", "❄️ Cold AC", "💀 Skip"]):
    #     cols[i].button(f'{lab} · {a["react"][i]}', key=f"re{n}{i}", on_click=bump, args=(n, i), use_container_width=True)
    # diganti ama yg dibawah ini
    cols = st.columns(3)
    reaction_types = ["worth_it", "cold_ac", "skip"]
    labels = ["🔥 Worth it", "❄️ Cold AC", "💀 Skip"]
    for i, lab in enumerate(labels):
        count = reaction_counts[reaction_types[i]]
        cols[i].button(
            f"{lab} · {count}",
            key=f"re{n}{i}",
            on_click=bump,
            args=(n, i),
            use_container_width=True
        )
    
    if st.button(f"Report Live Condition · {n}", key=f"rp{n}", type="primary", use_container_width=True): report_dialog(n)

# Halaman 3: Kartu Kantin Pacil & Student Lounge dengan grafik Popular Times, Recent Pings, & tombol reaksi - Update baru
def page_public():
    """Display all three monitored public areas."""
    md(
        '<div class="sec big2">'
        'Canteen & Lounge.'
        '<span>live crowd, student pings, zero guessing</span>'
        '</div>'
    )

    areas = list(ss.areas.items())

    for i in range(0, len(areas), 2):
        cols = st.columns(2, gap="large")

        for col, (name, data) in zip(cols, areas[i:i + 2]):
            with col:
                area_card(name, data)

# Halaman 4: Simulasi modul AI Vision (YOLOv8) dengan kamera deteksi orang, panel telemetri FPS & headcount - Update baru
def page_vision():
    """Display the actual YOLOv8 AI Vision module."""
    from ai_page import render_ai_page

    render_ai_page()
def render_footer():
    """Menampilkan footer global di bagian bawah setiap halaman."""
    tahun = wib().year
    md(
        f'<div class="sc-footer">'
        f'<div class="sc-footer-brand">{chilly("chill", 24)}'
        f'<div><b>SpaceChill · Fasilkom UI</b><br>'
        f'<span>© {tahun} Group 15 (DDP1) · Real-time Campus Space Radar</span></div></div>'
        f'<div class="sc-footer-meta">'
        f'<span class="sc-footer-pill">SLCM Schedules</span>'
        f'<span class="sc-footer-pill">Live Pings · SQLite</span>'
        f'<span class="sc-footer-pill">YOLOv8 Vision</span>'
        f'</div>'
        f'</div>'
    )

# 8. KERANGKA UTAMA APLIKASI (INJEKSI CSS, BACKGROUND, NAVBAR, & ROUTER HALAMAN)
md("<style>" + CSS + CH_CSS + "</style>")
components.html(BG, height=0)               # Jalankan background interaktif di belakang layar

# Top Navbar: rasio [1.2, 2.7, 1.5] memberi ruang cukup agar pil Jam WIB tidak pernah turun baris
# Top Navbar: garis gradien atas + logo squircle Chilly + 4 pil tombol terpisah + pil jam hijau
md('<div class="top-bar-line"></div>')
with st.container(key="topnav"):
    c_brand, n1, n2, n3, n4, c_clk = st.columns([1.65, 0.88, 0.88, 1.08, 0.88, 1.75], gap="medium", vertical_alignment="center")
    logo_svg = '<svg viewBox="0 0 16 16" width="22" height="22" shape-rendering="crispEdges"><rect x="7" y="1" width="2" height="2" fill="#E11D48"/><rect x="2.5" y="4" width="11" height="8" rx="1" fill="#071222" stroke="#35C9E8" stroke-width="1.2"/><rect x="5" y="6.5" width="2" height="2" fill="#FFF"/><rect x="9" y="6.5" width="2" height="2" fill="#FFF"/><rect x="7.2" y="9" width="1.6" height="1.2" fill="#35C9E8"/><rect x="4.5" y="12.6" width="2.5" height="1.4" fill="#2563EB"/><rect x="9" y="12.6" width="2.5" height="1.4" fill="#2563EB"/></svg>'
    with c_brand:
        md(f'<div class="brand"><div class="sq">{logo_svg}</div><div><div class="bn">SpaceChill</div><div class="bs">Fasilkom UI · Group 15</div></div></div>')
    for col, (lbl, target) in zip([n1, n2, n3, n4], [("Overview", "Overview"), ("Directory", "Room Directory"), ("Public Areas", "Public Areas"), ("AI Vision", "AI Vision")]):
        col.button(lbl, key=f"nav_{lbl}", type="primary" if ss.page == target else "secondary", on_click=go, args=(target,), use_container_width=True)
    with c_clk:
        components.html(CLOCK.replace("__N__", f"{sum(r['open'] for r in ROOMS):02d}"), height=48)
md('<div class="hr"></div>')
# Router: panggil fungsi halaman sesuai pilihan tab yang sedang aktif di navbar
{"Overview": page_overview, "Room Directory": page_rooms, "Public Areas": page_public, "AI Vision": page_vision}[ss.page]()
render_footer()
