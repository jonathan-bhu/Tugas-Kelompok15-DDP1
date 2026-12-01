import json
import streamlit as st
import streamlit.components.v1 as components
from datetime import datetime
from zoneinfo import ZoneInfo
import json
import streamlit as st
import streamlit.components.v1 as components

wib_now = datetime.now(ZoneInfo("Asia/Jakarta"))
wib_day = wib_now.strftime("%a")        # contoh: Tue
wib_time = wib_now.strftime("%H:%M")    # contoh: 18:11

# ================= 1. PAGE CONFIG =================
st.set_page_config(
    page_title="SpaceChill — Fasilkom UI Campus Companion",
    page_icon="◼",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ================= 2. UI STATE & MOCK DATA (SEMENTARA) =================
# [INTEGRASI TIM]: Nanti bagian mock data ini disambungkan ke database.py & vision.py
if "page" not in st.session_state:
    st.session_state.page = "OVERVIEW"
if "pinned_rooms" not in st.session_state:
    st.session_state.pinned_rooms = ["A6.01"]
if "spotlight_input" not in st.session_state:
    st.session_state.spotlight_input = ""
if "ai_target_area" not in st.session_state:
    st.session_state.ai_target_area = "KANTIN PACIL"
if "notif_seq" not in st.session_state:
    st.session_state.notif_seq = 0
if "active_notif" not in st.session_state:
    st.session_state.active_notif = None
if "last_undo" not in st.session_state:
    st.session_state.last_undo = None

if "mock_rooms" not in st.session_state:
    st.session_state.mock_rooms = {
        "A6.01": {
            "building": "GEDUNG BARU", "floor": "FLOOR 06", "room_type": "Classroom",
            "status": "AVAILABLE", "free_until": "Free for 1h 45m · Next 16:00",
            "source": "SLCM Timetable · Verified open",
            "facilities": ["Cold AC", "Power Outlets", "Projector", "Cap. 60"],
            "schedule": [("08:00–09:40", "Anaperancis C"), ("10:00–11:40", "Anaperancis A"), ("16:00–16:50", "Calculus 1 G")]
        },
        "A3.06": {
            "building": "GEDUNG BARU", "floor": "FLOOR 03", "room_type": "Classroom",
            "status": "OCCUPIED", "free_until": "Ends in 25m · Free at 15:40",
            "source": "Active Class: DDP 1 I (14:00–15:40)",
            "facilities": ["Cold AC", "Wide Whiteboard", "Projector", "Cap. 55"],
            "schedule": [("10:00–11:40", "Calculus 1 H"), ("13:00–14:40", "Calculus 1 B"), ("14:00–15:40", "DDP 1 I")]
        },
        "A2.01": {
            "building": "GEDUNG BARU", "floor": "FLOOR 02", "room_type": "Auditorium",
            "status": "AVAILABLE", "free_until": "Free all afternoon",
            "source": "SLCM Timetable · Open block",
            "facilities": ["Central AC", "Audio System", "Tiered Seating", "Cap. 120"],
            "schedule": [("10:00–11:40", "Computer Networks A & B"), ("13:00–14:40", "Operating Systems A & B")]
        },
        "Lab A1.01": {
            "building": "GEDUNG BARU", "floor": "FLOOR 01", "room_type": "Computer Lab",
            "status": "OCCUPIED", "free_until": "Ends in 40m · Free at 16:40",
            "source": "Active Lab: DDP 1 G (15:00–16:40)",
            "facilities": ["40+ Workstations", "Fast LAN", "Cold AC"],
            "schedule": [("08:00–09:40", "APAP A"), ("13:00–14:40", "DDP 1 B"), ("15:00–16:40", "DDP 1 G")]
        },
        "A2.51": {
            "building": "GEDUNG BARU", "floor": "FLOOR 02", "room_type": "Classroom",
            "status": "AVAILABLE", "free_until": "Free for 2h 10m",
            "source": "SLCM Timetable · Open block",
            "facilities": ["Cold AC", "Wall Outlets", "Projector", "Cap. 50"],
            "schedule": [("08:00–09:40", "Business Tech A"), ("10:00–11:40", "Calculus 1 E"), ("13:00–14:40", "Calculus 1 C")]
        },
        "Lab 1101/1103": {
            "building": "GEDUNG LAMA", "floor": "FLOOR 01", "room_type": "PC Lab (46 PC)",
            "status": "AVAILABLE", "free_until": "Free for 1h 15m",
            "source": "SLCM Timetable · Verified open",
            "facilities": ["46 PCs", "UI-Connect Wi-Fi", "Near Kantin"],
            "schedule": [("13:00–14:40", "DDP 1 E"), ("16:00–17:00", "DDP 1 C")]
        },
    }

if "mock_public" not in st.session_state:
    st.session_state.mock_public = {
        "KANTIN PACIL": {
            "category": "Canteen · Crowd Monitoring",
            "status": "MODERATE",
            "occupancy": 56,
            "note": "Several tables open along the west wing. Queue under 5 mins.",
            "vibe_tags": ["Short Queue", "Open Tables"],
            "updated": "2m ago",
            "hourly": [("09h", 28), ("11h", 65), ("12h", 94), ("14h", 56), ("16h", 48), ("17h", 25)],
            "now_slot": "16h",
            "pings": [
                ("2m ago", "Tagged Short Queue · West wing tables open"),
                ("11m ago", "Crowd eased down to 56% after lunch rush"),
            ]
        },
        "STUDENT LOUNGE": {
            "category": "Student Area · Live Report",
            "status": "FULL",
            "occupancy": 92,
            "note": "High density. Only isolated single seats remaining near glass wall.",
            "vibe_tags": ["Cold AC", "Busy Study Groups", "Outlets Full"],
            "updated": "6m ago",
            "hourly": [("09h", 35), ("11h", 72), ("12h", 80), ("14h", 88), ("16h", 92), ("17h", 58)],
            "now_slot": "16h",
            "pings": [
                ("6m ago", "Reported Full · Several DDP1 groups working"),
                ("18m ago", "Tagged Cold AC · Center power strips full"),
            ]
        }
    }

def push_notif(title: str, subtitle: str, tone: str = "cyan", icon: str = "check"):
    st.session_state.notif_seq += 1
    st.session_state.active_notif = {
        "seq": st.session_state.notif_seq,
        "title": title,
        "subtitle": subtitle,
        "tone": tone,
        "icon": icon,
    }

def set_page(target: str):
    st.session_state.page = target

def set_search_query(val: str):
    st.session_state.spotlight_input = val

def set_ai_target(area: str):
    st.session_state.ai_target_area = area
    push_notif(f"Camera Switched · {area.title()}", "AI Vision feed locked to selected zone", tone="cyan", icon="radar")

def toggle_pin(code: str):
    if code in st.session_state.pinned_rooms:
        st.session_state.pinned_rooms.remove(code)
        push_notif(f"{code} Unpinned", "Removed from top favorites", tone="amber", icon="star")
    else:
        st.session_state.pinned_rooms.insert(0, code)
        push_notif(f"{code} Pinned to Top", "Quick access saved in Directory", tone="cyan", icon="star")

def undo_last_change():
    undo = st.session_state.last_undo
    if not undo:
        return
    code = undo["code"]
    prev_status = undo["prev_status"]
    prev_source = undo["prev_source"]
    st.session_state.mock_rooms[code]["status"] = prev_status
    st.session_state.mock_rooms[code]["source"] = prev_source
    st.session_state.last_undo = None
    push_notif(f"Reverted · {code}", f"Restored back to {prev_status.title()}", tone="cyan", icon="undo")

def render_room_type_badge(room_type: str) -> str:
    rt = room_type.lower()
    if "lab" in rt:
        color, bg, border = "#5CE1FF", "rgba(53, 201, 232, 0.13)", "rgba(53, 201, 232, 0.34)"
        svg = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>'
    elif "auditorium" in rt:
        color, bg, border = "#C084FC", "rgba(192, 132, 252, 0.14)", "rgba(192, 132, 252, 0.36)"
        svg = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>'
    else:
        color, bg, border = "#93C5FD", "rgba(47, 124, 246, 0.16)", "rgba(96, 165, 250, 0.35)"
        svg = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="12" rx="2"/><path d="M7 20h10"/><path d="M9 16v4"/><path d="M15 16v4"/></svg>'
    return f'<span class="type-pill" style="color:{color}; background:{bg}; border-color:{border};">{svg}{room_type}</span>'

ruang_kelas = st.session_state.mock_rooms
area_umum = st.session_state.mock_public

cls_available = sum(1 for r in ruang_kelas.values() if r["status"] == "AVAILABLE")
cls_occupied = sum(1 for r in ruang_kelas.values() if r["status"] == "OCCUPIED")
pub_available = sum(1 for a in area_umum.values() if a["status"] == "AVAILABLE")
pub_moderate = sum(1 for a in area_umum.values() if a["status"] == "MODERATE")
pub_full = sum(1 for a in area_umum.values() if a["status"] == "FULL")

total_spaces = len(ruang_kelas) + len(area_umum)
total_available = cls_available + pub_available
total_moderate = pub_moderate
total_occupied = cls_occupied + pub_full

active_nav_key = {
    "OVERVIEW": "nav_overview",
    "DIRECTORY": "nav_directory",
    "PUBLIC AREAS": "nav_public",
    "AI VISION": "nav_ai",
}[st.session_state.page]

active_ai_zone_key = "zone_kantin" if st.session_state.ai_target_area == "KANTIN PACIL" else "zone_lounge"

# Build synced NOW payload for Homepage Interactive Deck
def _room_now_item(code, label_name, vibes, default_tag):
    r = ruang_kelas[code]
    is_free = (r["status"] == "AVAILABLE")
    return {
        "id": code,
        "loc": f"{r['building'].title()} · {r['floor'].replace('FLOOR ', 'F')}",
        "name": label_name,
        "meta": r["free_until"].split("·")[0].strip() if is_free else "Occupied · In Use",
        "pct": 16 if is_free else 88,
        "color": "#35C9E8" if is_free else "#FF453A",
        "dot": "dot-free" if is_free else "dot-full",
        "tag": default_tag if is_free else "Reported / Active",
        "vibes": vibes if is_free else "all",
        "title": f"{label_name} — {'Open & ready for study' if is_free else 'Currently occupied'}",
        "desc": f"{r['free_until']} · {r['source']}.",
    }

def _pub_now_item(key_name, short_id, display_name, vibes):
    p = area_umum[key_name]
    st_val = p["status"]
    dot = "dot-free" if st_val == "AVAILABLE" else ("dot-mod" if st_val == "MODERATE" else "dot-full")
    col = "#35C9E8" if st_val == "AVAILABLE" else ("#FF9F0A" if st_val == "MODERATE" else "#FF453A")
    return {
        "id": short_id,
        "loc": "Public Zone",
        "name": display_name,
        "meta": f"{p['occupancy']}% {st_val.title()}",
        "pct": p["occupancy"],
        "color": col,
        "dot": dot,
        "tag": p["vibe_tags"][0] if p["vibe_tags"] else "Live Report",
        "vibes": vibes,
        "title": f"{display_name} — {st_val.title()} ({p['occupancy']}%)",
        "desc": p["note"],
    }

now_synced_items = [
    _room_now_item("A6.01", "Room A6.01", "all focus group", "Cold AC · Outlets"),
    _room_now_item("A2.51", "Room A2.51", "all focus", "Quiet Study Zone"),
    _room_now_item("A2.01", "Audit A2.01", "all group", "Spacious · 120 Cap"),
    _room_now_item("Lab 1101/1103", "Lab 1101/1103", "all focus lab", "46 PCs · Near Kantin"),
    _pub_now_item("KANTIN PACIL", "Kantin", "Kantin Pacil", "all public group"),
    _pub_now_item("STUDENT LOUNGE", "Lounge", "Student Lounge", "all public"),
    _room_now_item("A3.06", "Room A3.06", "all focus group", "Classroom · F03"),
    _room_now_item("Lab A1.01", "Lab A1.01", "all lab", "40+ PCs · F01"),
]
now_synced_json = json.dumps(now_synced_items)

# ================= 3. APPLE-GRADE OBSIDIAN TECH CSS =================
st.markdown(f"""
<style>
:root {{
    --obsidian: #060910;
    --surface: rgba(20, 25, 38, 0.78);
    --midnight: #1B2940;
    --royal: #2856A6;
    --cyan: #35C9E8;
    --crimson: #C43249;
    --amber: #FF9F0A;
    --ice: #F5F7FA;
    --steel: #8E98A8;
    --hairline: rgba(255, 255, 255, 0.09);
    --hairline-hover: rgba(53, 201, 232, 0.45);
    --sf-display: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Helvetica Neue", Arial, sans-serif;
    --sf-text: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Helvetica Neue", Arial, sans-serif;
    --sf-mono: "SF Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    --spring: cubic-bezier(0.34, 1.56, 0.64, 1);
}}

[data-testid="stSidebar"], [data-testid="collapsedControl"], #MainMenu, footer {{
    display: none !important;
}}
header[data-testid="stHeader"] {{
    background: transparent !important;
    height: 0px !important;
}}
.block-container {{
    padding-top: 1.15rem !important;
    padding-bottom: 3.5rem !important;
    max-width: 1180px !important;
    animation: appleFadeUp 0.36s cubic-bezier(0.16, 1, 0.3, 1);
}}
@keyframes appleFadeUp {{
    from {{ opacity: 0; transform: translateY(7px); }}
    to {{ opacity: 1; transform: translateY(0); }}
}}

.stApp {{
    background-color: var(--obsidian) !important;
    background-image:
        radial-gradient(ellipse 68% 42% at 50% -6%, rgba(40, 86, 166, 0.34) 0%, transparent 68%),
        radial-gradient(circle at 86% 24%, rgba(53, 201, 232, 0.1) 0%, transparent 40%),
        radial-gradient(circle at 14% 72%, rgba(196, 50, 73, 0.06) 0%, transparent 42%) !important;
    color: var(--ice) !important;
    font-family: var(--sf-text) !important;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
}}

/* Preserve Material Symbols icon font so upload/arrows never duplicate */
.stApp p, .stApp label, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp input, .stApp button {{
    font-family: var(--sf-text);
}}
.stApp p, .stApp label, .stApp li {{
    color: var(--ice);
}}
[data-testid="stIconMaterial"], .material-symbols-rounded, .material-icons {{
    font-family: "Material Symbols Rounded", "Material Symbols Outlined", "Material Icons" !important;
}}

/* ================= APPLE DYNAMIC ISLAND NOTIFICATION ================= */
.di-anchor {{
    position: fixed;
    top: 16px;
    left: 50%;
    transform: translateX(-50%);
    z-index: 999999;
    pointer-events: none;
}}
.di-pill {{
    position: relative;
    overflow: hidden;
    display: flex;
    align-items: center;
    gap: 12px;
    min-width: 310px;
    max-width: 440px;
    padding: 11px 18px 13px 13px;
    border-radius: 999px;
    background: rgba(8, 10, 16, 0.92);
    backdrop-filter: blur(28px) saturate(190%);
    -webkit-backdrop-filter: blur(28px) saturate(190%);
    border: 1px solid rgba(255, 255, 255, 0.16);
    box-shadow:
        inset 0 1px 0 rgba(255, 255, 255, 0.22),
        0 20px 50px rgba(0, 0, 0, 0.68),
        0 0 28px rgba(53, 201, 232, 0.18);
    animation: diMorph 4.1s cubic-bezier(0.22, 1, 0.36, 1) forwards;
}}
@keyframes diMorph {{
    0%   {{ opacity: 0; transform: translateY(-28px) scale(0.76); filter: blur(6px); }}
    10%  {{ opacity: 1; transform: translateY(2px) scale(1.03); filter: blur(0px); }}
    15%  {{ opacity: 1; transform: translateY(0px) scale(1); }}
    84%  {{ opacity: 1; transform: translateY(0px) scale(1); filter: blur(0px); }}
    100% {{ opacity: 0; transform: translateY(-24px) scale(0.84); filter: blur(4px); }}
}}
.di-icon {{
    width: 34px;
    height: 34px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}}
.di-title {{
    font-family: var(--sf-display);
    font-size: 0.88rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: #FFFFFF;
    line-height: 1.2;
}}
.di-sub {{
    font-size: 0.74rem;
    color: #9AA6B8;
    margin-top: 1px;
}}
.di-progress {{
    position: absolute;
    left: 22px;
    right: 22px;
    bottom: 0;
    height: 2.5px;
    border-radius: 999px;
    transform-origin: left center;
    animation: diDrain 3.5s linear 0.35s forwards;
}}
@keyframes diDrain {{
    from {{ transform: scaleX(1); }}
    to   {{ transform: scaleX(0); }}
}}

.makara-bar {{
    height: 2px;
    width: 100%;
    background: linear-gradient(90deg, transparent 0%, #2856A6 20%, #35C9E8 72%, #C43249 86%, transparent 100%);
    margin-bottom: 1.15rem;
    opacity: 0.85;
}}

/* Brand Header */
.brand-wrap {{
    display: flex;
    align-items: center;
    gap: 11px;
}}
.brand-squircle {{
    width: 36px;
    height: 36px;
    border-radius: 10px;
    background: linear-gradient(145deg, #2856A6 0%, #101A2F 100%);
    border: 1px solid rgba(255, 255, 255, 0.18);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.28), 0 6px 18px rgba(40, 86, 166, 0.35);
    display: flex;
    align-items: center;
    justify-content: center;
}}
.brand-title {{
    font-family: var(--sf-display);
    font-weight: 700;
    font-size: 1.18rem;
    letter-spacing: -0.025em;
    color: var(--ice);
    line-height: 1.1;
}}
.brand-meta {{
    font-size: 0.72rem;
    font-weight: 500;
    color: var(--steel);
    margin-top: 1px;
}}

.live-pill {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 0.44rem 0.9rem;
    background: rgba(22, 28, 42, 0.75);
    backdrop-filter: blur(18px);
    border: 1px solid var(--hairline);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.08);
    border-radius: 999px;
    font-size: 0.76rem;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
    color: var(--ice);
    float: right;
}}
.live-dot {{
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #30D158;
    box-shadow: 0 0 10px rgba(48, 209, 88, 0.85);
    animation: pulseLive 2.2s infinite;
}}
@keyframes pulseLive {{
    0%, 100% {{ opacity: 1; transform: scale(1); }}
    50% {{ opacity: 0.45; transform: scale(0.84); }}
}}

/* ================= TACTILE APPLE-STYLE INTERACTIVE BUTTONS ================= */
div[class*="st-key-nav_"] button {{
    position: relative !important;
    overflow: hidden !important;
    background: rgba(255, 255, 255, 0.04) !important;
    backdrop-filter: blur(16px) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 999px !important;
    color: var(--steel) !important;
    font-weight: 500 !important;
    font-size: 0.82rem !important;
    padding: 0.48rem 0.75rem !important;
    width: 100% !important;
    transition: transform 0.28s var(--spring), background 0.2s ease, color 0.2s ease, border-color 0.2s ease, box-shadow 0.25s ease !important;
}}
div[class*="st-key-nav_"] button:hover {{
    color: var(--ice) !important;
    background: rgba(255, 255, 255, 0.1) !important;
    border-color: rgba(255, 255, 255, 0.22) !important;
    transform: translateY(-2px) scale(1.02) !important;
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.16) !important;
}}
div[class*="st-key-nav_"] button:active {{
    transform: scale(0.93) translateY(1px) !important;
    transition-duration: 0.08s !important;
}}
div.st-key-{active_nav_key} button {{
    color: #FFFFFF !important;
    font-weight: 600 !important;
    background: linear-gradient(180deg, rgba(40, 86, 166, 0.92) 0%, rgba(27, 56, 118, 0.95) 100%) !important;
    border: 1px solid rgba(53, 201, 232, 0.55) !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.28), 0 6px 22px rgba(40, 86, 166, 0.52) !important;
}}

/* Interactive Undo Pill Button */
div.st-key-undo_last_btn button {{
    background: rgba(53, 201, 232, 0.14) !important;
    border: 1px solid rgba(53, 201, 232, 0.45) !important;
    border-radius: 999px !important;
    color: #5CE1FF !important;
    font-size: 0.76rem !important;
    font-weight: 600 !important;
    padding: 0.4rem 0.9rem !important;
    width: 100% !important;
    transition: transform 0.28s var(--spring), background 0.2s ease, box-shadow 0.22s ease !important;
}}
div.st-key-undo_last_btn button:hover {{
    background: rgba(53, 201, 232, 0.26) !important;
    color: #FFFFFF !important;
    transform: translateY(-2px) scale(1.03) !important;
    box-shadow: 0 6px 18px rgba(53, 201, 232, 0.3) !important;
}}
div.st-key-undo_last_btn button:active {{
    transform: scale(0.92) !important;
}}

/* Primary Glossy Tactile Pill Buttons */
div[class*="st-key-cta_primary"] button,
div[class*="st-key-btn_"] button {{
    position: relative !important;
    overflow: hidden !important;
    background: linear-gradient(180deg, #2F7CF6 0%, #1F57C3 100%) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(125, 211, 252, 0.45) !important;
    border-radius: 999px !important;
    font-weight: 600 !important;
    font-size: 0.86rem !important;
    padding: 0.58rem 1.2rem !important;
    width: 100% !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.36), 0 8px 24px rgba(31, 87, 195, 0.4) !important;
    transition: transform 0.3s var(--spring), box-shadow 0.25s ease, filter 0.2s ease !important;
}}
div[class*="st-key-cta_primary"] button::after,
div[class*="st-key-btn_"] button::after {{
    content: "";
    position: absolute;
    top: -50%;
    left: -75%;
    width: 50%;
    height: 200%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.28), transparent);
    transform: rotate(25deg);
    transition: left 0.55s ease;
    pointer-events: none;
}}
div[class*="st-key-cta_primary"] button:hover,
div[class*="st-key-btn_"] button:hover {{
    transform: translateY(-2.5px) scale(1.02) !important;
    filter: brightness(1.08);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.45), 0 12px 30px rgba(53, 201, 232, 0.36) !important;
}}
div[class*="st-key-cta_primary"] button:hover::after,
div[class*="st-key-btn_"] button:hover::after {{
    left: 130%;
}}
div[class*="st-key-cta_primary"] button:active,
div[class*="st-key-btn_"] button:active {{
    transform: scale(0.94) translateY(1px) !important;
    box-shadow: inset 0 2px 6px rgba(0, 0, 0, 0.35), 0 0 0 4px rgba(53, 201, 232, 0.22) !important;
    transition-duration: 0.08s !important;
}}

/* Secondary Frosted Glass Capsule Buttons */
div[class*="st-key-cta_secondary"] button,
div[class*="st-key-det_"] button,
div[class*="st-key-pin_"] button {{
    position: relative !important;
    overflow: hidden !important;
    background: rgba(255, 255, 255, 0.06) !important;
    backdrop-filter: blur(18px) !important;
    color: var(--ice) !important;
    border: 1px solid rgba(255, 255, 255, 0.14) !important;
    border-radius: 999px !important;
    font-weight: 600 !important;
    font-size: 0.83rem !important;
    padding: 0.54rem 0.9rem !important;
    width: 100% !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.12) !important;
    transition: transform 0.3s var(--spring), background 0.2s ease, border-color 0.2s ease, box-shadow 0.25s ease !important;
}}
div[class*="st-key-cta_secondary"] button:hover,
div[class*="st-key-det_"] button:hover,
div[class*="st-key-pin_"] button:hover {{
    background: rgba(53, 201, 232, 0.14) !important;
    border-color: rgba(53, 201, 232, 0.55) !important;
    color: #FFFFFF !important;
    transform: translateY(-2px) scale(1.03) !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.22), 0 8px 22px rgba(53, 201, 232, 0.22) !important;
}}
div[class*="st-key-cta_secondary"] button:active,
div[class*="st-key-det_"] button:active,
div[class*="st-key-pin_"] button:active {{
    transform: scale(0.92) translateY(1px) !important;
    transition-duration: 0.08s !important;
}}

/* Quick-Jump Interactive Search Suggestion Chips */
div[class*="st-key-qj_"] button {{
    background: rgba(53, 201, 232, 0.08) !important;
    border: 1px solid rgba(53, 201, 232, 0.26) !important;
    border-radius: 999px !important;
    color: #93C5FD !important;
    font-size: 0.74rem !important;
    font-weight: 600 !important;
    padding: 0.28rem 0.65rem !important;
    width: 100% !important;
    transition: transform 0.25s var(--spring), background 0.2s ease, color 0.2s ease, border-color 0.2s ease !important;
}}
div[class*="st-key-qj_"] button:hover {{
    background: rgba(53, 201, 232, 0.22) !important;
    border-color: #35C9E8 !important;
    color: #FFFFFF !important;
    transform: translateY(-2px) scale(1.04) !important;
}}
div[class*="st-key-qj_"] button:active {{
    transform: scale(0.92) !important;
}}

/* Interactive Camera Zone Selector Cards (AI Vision) */
div[class*="st-key-zone_"] button {{
    background: rgba(20, 26, 40, 0.82) !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 18px !important;
    color: #A0AAB8 !important;
    font-weight: 600 !important;
    font-size: 0.86rem !important;
    padding: 0.82rem 1.1rem !important;
    width: 100% !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.08) !important;
    transition: transform 0.28s var(--spring), border-color 0.2s ease, background 0.2s ease, box-shadow 0.25s ease !important;
}}
div[class*="st-key-zone_"] button:hover {{
    border-color: rgba(53, 201, 232, 0.5) !important;
    background: rgba(27, 41, 64, 0.72) !important;
    color: #FFFFFF !important;
    transform: translateY(-2px) scale(1.015) !important;
}}
div[class*="st-key-zone_"] button:active {{
    transform: scale(0.95) !important;
}}
div.st-key-{active_ai_zone_key} button {{
    background: linear-gradient(155deg, rgba(47, 124, 246, 0.36) 0%, rgba(27, 41, 64, 0.94) 100%) !important;
    border: 1px solid #35C9E8 !important;
    color: #FFFFFF !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.28), 0 0 22px rgba(53, 201, 232, 0.26) !important;
}}

/* Unified Glowing Blue Active State for st.pills */
[data-testid="stButtonGroup"] {{
    gap: 8px !important;
}}
[data-testid="stButtonGroup"] button {{
    background: rgba(255, 255, 255, 0.05) !important;
    border: 1px solid rgba(255, 255, 255, 0.13) !important;
    border-radius: 999px !important;
    color: #A0AAB8 !important;
    font-weight: 600 !important;
    font-size: 0.82rem !important;
    padding: 0.42rem 1rem !important;
    transition: transform 0.28s var(--spring), background 0.2s ease, border-color 0.2s ease, color 0.2s ease, box-shadow 0.22s ease !important;
}}
[data-testid="stButtonGroup"] button:hover {{
    background: rgba(255, 255, 255, 0.11) !important;
    border-color: rgba(53, 201, 232, 0.5) !important;
    color: #FFFFFF !important;
    transform: translateY(-1.5px) !important;
}}
[data-testid="stButtonGroup"] button:active {{
    transform: scale(0.93) !important;
}}
[data-testid="stButtonGroup"] button[aria-pressed="true"],
[data-testid="stButtonGroup"] button[aria-checked="true"],
[data-testid="stButtonGroup"] button[kind="pillsActive"],
[data-testid="stBaseButton-pillsActive"] {{
    background: linear-gradient(180deg, #2F7CF6 0%, #1F57C3 100%) !important;
    border: 1px solid #7DD3FC !important;
    color: #FFFFFF !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.36), 0 0 18px rgba(47, 124, 246, 0.55) !important;
}}

/* ================= KILL DEFAULT RED FOCUS BORDER & BROWN INPUTS ================= */
[data-testid="stTextInput"] [data-baseweb="input"] {{
    background: linear-gradient(180deg, rgba(9, 14, 26, 0.92) 0%, rgba(14, 21, 36, 0.92) 100%) !important;
    border: 1px solid rgba(53, 201, 232, 0.28) !important;
    border-radius: 16px !important;
    padding: 0.22rem 0.55rem !important;
    box-shadow: inset 0 2px 6px rgba(0, 0, 0, 0.45), 0 4px 16px rgba(0, 0, 0, 0.25) !important;
    transition: border-color 0.22s ease, box-shadow 0.25s ease, transform 0.22s var(--spring) !important;
}}
[data-testid="stTextInput"] [data-baseweb="input"]:hover {{
    border-color: rgba(53, 201, 232, 0.58) !important;
    box-shadow: inset 0 2px 6px rgba(0, 0, 0, 0.4), 0 8px 22px rgba(40, 86, 166, 0.28) !important;
}}
[data-testid="stTextInput"] [data-baseweb="input"]:focus-within {{
    border-color: #35C9E8 !important;
    box-shadow: 0 0 0 3.5px rgba(53, 201, 232, 0.26), 0 12px 28px rgba(40, 86, 166, 0.36) !important;
    transform: translateY(-1px) !important;
}}
[data-testid="stTextInput"] [data-baseweb="base-input"] {{
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
}}
[data-testid="stTextInput"] input {{
    background: transparent !important;
    color: #FFFFFF !important;
    font-size: 0.95rem !important;
    caret-color: #35C9E8 !important;
}}
[data-testid="stTextInput"] input::placeholder {{
    color: #7B899E !important;
}}

/* Override Default Red Slider Accent -> Apple Blue / Cyan */
[data-testid="stSlider"] [role="slider"] {{
    background-color: #35C9E8 !important;
    border: 2px solid #FFFFFF !important;
    box-shadow: 0 0 12px rgba(53, 201, 232, 0.7) !important;
}}
[data-testid="stSlider"] div[data-baseweb="slider"] > div > div > div:first-child {{
    background: linear-gradient(90deg, #2856A6, #35C9E8) !important;
}}
[data-testid="stSliderThumbValue"] {{
    color: #5CE1FF !important;
    font-family: var(--sf-mono) !important;
    font-weight: 600 !important;
}}

/* Spotlight Header Inside Real Container */
.spotlight-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.7rem;
}}
.spotlight-label {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-size: 0.86rem;
    font-weight: 600;
    color: #FFFFFF;
}}
.match-badge {{
    font-family: var(--sf-mono);
    font-size: 0.7rem;
    font-weight: 600;
    color: #5CE1FF;
    background: rgba(53, 201, 232, 0.12);
    border: 1px solid rgba(53, 201, 232, 0.3);
    border-radius: 999px;
    padding: 2px 10px;
    margin-left: 8px;
}}

/* Dimensional Room Type Pill Badge */
.type-pill {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 0.73rem;
    font-weight: 600;
    letter-spacing: -0.005em;
    padding: 0.24rem 0.68rem;
    border-radius: 999px;
    border: 1px solid transparent;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.14);
    margin: 0.28rem 0 0.55rem 0;
}}
.mini-fac {{
    display: inline-block;
    font-size: 0.68rem;
    font-weight: 500;
    color: #9AA6B8;
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 7px;
    padding: 2px 7px;
    margin-right: 4px;
    margin-bottom: 4px;
}}

/* ================= EDITORIAL APPLE HERO WITH KINETIC ROTATING PHRASE ================= */
.hero-center {{
    text-align: center;
    max-width: 1050px;
    margin: 0.25rem auto 1.15rem auto;
}}
.companion-pill {{
    display: inline-flex;
    align-items: center;
    gap: 10px;
    padding: 0.36rem 1rem 0.36rem 0.46rem;
    border-radius: 999px;
    background: rgba(20, 26, 40, 0.88);
    backdrop-filter: blur(18px);
    border: 1px solid rgba(53, 201, 232, 0.28);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.14), 0 8px 26px rgba(0, 0, 0, 0.4);
    margin-bottom: 1rem;
}}
.mini-mascot-badge {{
    width: 26px;
    height: 26px;
    border-radius: 50%;
    background: linear-gradient(135deg, #1B2940, #2856A6);
    border: 1px solid rgba(53, 201, 232, 0.55);
    display: flex;
    align-items: center;
    justify-content: center;
}}
.companion-text {{
    font-size: 0.8rem;
    font-weight: 500;
    color: #D5DCE6;
}}
.companion-text strong {{
    color: var(--cyan);
    font-weight: 600;
}}

.hero-title {{
    font-family: var(--sf-display);
    font-weight: 700;
    font-size: clamp(2.3rem, 4.6vw, 3.6rem);
    letter-spacing: -0.042em;
    line-height: 1.08;
    color: #FFFFFF;
    margin: 0;
}}
.rotate-slot {{
    display: inline-block;
    height: 1.16em;
    overflow: hidden;
    vertical-align: bottom;
}}
.rotate-words {{
    display: flex;
    flex-direction: column;
    animation: heroCycle 9s cubic-bezier(0.76, 0, 0.24, 1) infinite;
}}
.rotate-words span {{
    height: 1.16em;
    line-height: 1.12;
    background: linear-gradient(90deg, #FFFFFF 0%, #7DD3FC 45%, #35C9E8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}}
@keyframes heroCycle {{
    0%, 26%   {{ transform: translateY(0%); }}
    33%, 59%  {{ transform: translateY(-33.33%); }}
    66%, 92%  {{ transform: translateY(-66.66%); }}
    100%      {{ transform: translateY(0%); }}
}}

.hero-sub {{
    font-family: var(--sf-text) !important;
    font-size: 0.98rem;
    font-weight: 400;
    line-height: 1.6;
    letter-spacing: -0.014em;
    color: var(--steel);
    margin: 0.85rem auto 0 auto;
    max-width: 100%;
}}
.hero-sub strong {{
    font-family: var(--sf-display) !important;
    color: #FFFFFF;
    font-weight: 600;
}}
.pillar-strip {{
    display: flex;
    justify-content: center;
    flex-wrap: wrap;
    gap: 10px;
    margin-top: 1rem;
}}
.pillar-chip {{
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 0.34rem 0.82rem;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.045);
    border: 1px solid rgba(255, 255, 255, 0.1);
    font-size: 0.76rem;
    font-weight: 500;
    color: #CBD5E1;
}}
.pillar-num {{
    font-family: var(--sf-mono);
    font-size: 0.68rem;
    font-weight: 700;
    color: #5CE1FF;
}}

.page-eyebrow {{
    font-size: 0.78rem;
    font-weight: 600;
    color: var(--cyan);
    margin-bottom: 0.35rem;
}}
.page-heading {{
    font-family: var(--sf-display);
    font-weight: 700;
    font-size: clamp(2rem, 3.6vw, 2.85rem);
    letter-spacing: -0.038em;
    line-height: 1.08;
    color: #FFFFFF;
    margin: 0;
}}
.page-sub {{
    font-size: 1rem;
    color: var(--steel);
    margin-top: 0.45rem;
}}
.section-label {{
    font-size: 0.78rem;
    font-weight: 600;
    color: var(--steel);
}}

/* Apple Activity Ring KPI Cards */
.kpi-card {{
    background: linear-gradient(155deg, rgba(22, 28, 44, 0.88) 0%, rgba(12, 16, 28, 0.92) 100%);
    backdrop-filter: blur(20px);
    border: 1px solid var(--hairline);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.09), 0 12px 26px rgba(0, 0, 0, 0.28);
    border-radius: 22px;
    padding: 1.3rem 1.45rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 14px;
    transition: transform 0.3s var(--spring), border-color 0.2s ease, box-shadow 0.25s ease;
}}
.kpi-card:hover {{
    transform: translateY(-5px) scale(1.015);
    border-color: var(--hairline-hover);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.16), 0 18px 36px rgba(40, 86, 166, 0.24);
}}
.kpi-label {{
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--steel);
    margin-bottom: 0.35rem;
}}
.kpi-value {{
    font-family: var(--sf-display);
    font-weight: 700;
    font-size: 2.55rem;
    letter-spacing: -0.04em;
    font-variant-numeric: tabular-nums;
    line-height: 1;
    color: #FFFFFF;
}}
.kpi-meta {{
    font-size: 0.8rem;
    color: var(--steel);
    margin-top: 0.45rem;
}}
.ring-box {{
    position: relative;
    width: 62px;
    height: 62px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
}}
.ring-pct {{
    position: absolute;
    font-family: var(--sf-mono);
    font-size: 0.74rem;
    font-weight: 600;
    color: #FFFFFF;
}}

.dir-name {{
    font-family: var(--sf-display);
    font-weight: 600;
    font-size: 1.15rem;
    letter-spacing: -0.02em;
    color: #FFFFFF;
}}
.dir-sub {{
    font-size: 0.78rem;
    color: var(--steel);
    margin-top: 2px;
}}
.mono-code {{
    font-family: var(--sf-mono);
    font-variant-numeric: tabular-nums;
}}

.tag {{
    font-size: 0.72rem;
    font-weight: 600;
    padding: 0.28rem 0.74rem;
    border-radius: 999px;
    display: inline-flex;
    align-items: center;
    gap: 6px;
}}
.tag-available {{
    background: rgba(53, 201, 232, 0.14);
    color: #5CE1FF;
    border: 1px solid rgba(53, 201, 232, 0.35);
}}
.tag-moderate {{
    background: rgba(255, 159, 10, 0.14);
    color: #FFB340;
    border: 1px solid rgba(255, 159, 10, 0.35);
}}
.tag-occupied {{
    background: rgba(196, 50, 73, 0.18);
    color: #FF6B81;
    border: 1px solid rgba(196, 50, 73, 0.42);
}}
.pin-badge {{
    font-size: 0.68rem;
    font-weight: 600;
    color: #FDE047;
    background: rgba(250, 204, 21, 0.12);
    border: 1px solid rgba(250, 204, 21, 0.35);
    border-radius: 999px;
    padding: 0.16rem 0.52rem;
    margin-left: 6px;
}}

/* Mini Floor Radar Strip */
.radar-strip {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    background: var(--surface);
    backdrop-filter: blur(18px);
    border: 1px solid var(--hairline);
    border-radius: 18px;
    padding: 0.85rem 1rem;
    margin-bottom: 1.1rem;
}}
.radar-pill {{
    font-size: 0.76rem;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
    padding: 0.36rem 0.78rem;
    border-radius: 999px;
    display: inline-flex;
    align-items: center;
    gap: 6px;
}}
.radar-free {{
    background: rgba(53, 201, 232, 0.12);
    border: 1px solid rgba(53, 201, 232, 0.32);
    color: #5CE1FF;
}}
.radar-busy {{
    background: rgba(196, 50, 73, 0.14);
    border: 1px solid rgba(196, 50, 73, 0.32);
    color: #FF6B81;
}}

/* Popular Times Chart */
.pop-panel {{
    background: rgba(6, 9, 16, 0.62);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 16px;
    padding: 0.9rem 1rem 0.7rem 1rem;
    margin: 0.95rem 0;
}}
.pop-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.75rem;
}}
.pop-title {{
    font-size: 0.75rem;
    font-weight: 600;
    color: var(--steel);
}}
.pop-sub {{
    font-size: 0.72rem;
    color: #5CE1FF;
    font-weight: 500;
}}
.pop-bars {{
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    align-items: end;
    gap: 10px;
    height: 82px;
    padding-top: 10px;
}}
.pop-col {{
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: flex-end;
    height: 100%;
    gap: 6px;
}}
.pop-bar {{
    width: 22px;
    border-radius: 8px 8px 4px 4px;
}}
.pop-lbl {{
    font-size: 0.68rem;
    font-variant-numeric: tabular-nums;
    color: var(--steel);
}}
.pop-lbl-now {{
    font-size: 0.68rem;
    font-weight: 700;
    color: #FFFFFF;
}}

/* Live Student Pings Activity Feed */
.feed-box {{
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 14px;
    padding: 0.75rem 0.9rem;
    margin-bottom: 1rem;
}}
.feed-title {{
    font-size: 0.72rem;
    font-weight: 600;
    color: var(--steel);
    margin-bottom: 0.5rem;
    display: flex;
    align-items: center;
    gap: 6px;
}}
.feed-item {{
    display: flex;
    gap: 10px;
    align-items: baseline;
    font-size: 0.8rem;
    padding: 0.32rem 0;
    border-top: 1px solid rgba(255, 255, 255, 0.05);
}}
.feed-item:first-of-type {{
    border-top: none;
    padding-top: 0;
}}
.feed-time {{
    font-family: var(--sf-mono);
    font-size: 0.7rem;
    color: #5CE1FF;
    white-space: nowrap;
}}
.feed-msg {{
    color: #D5DCE6;
    line-height: 1.35;
}}

.vibe-chip {{
    display: inline-block;
    font-size: 0.73rem;
    font-weight: 500;
    color: #BAE6FD;
    background: rgba(40, 86, 166, 0.24);
    border: 1px solid rgba(53, 201, 232, 0.26);
    border-radius: 999px;
    padding: 0.22rem 0.68rem;
    margin-right: 6px;
    margin-bottom: 6px;
}}

.occ-hero {{
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    margin-top: 0.55rem;
    margin-bottom: 0.45rem;
}}
.occ-big {{
    font-family: var(--sf-display);
    font-size: 2.35rem;
    font-weight: 700;
    letter-spacing: -0.04em;
    font-variant-numeric: tabular-nums;
    line-height: 1;
    color: #FFFFFF;
}}
.occ-track {{
    width: 100%;
    height: 7px;
    background: rgba(255, 255, 255, 0.08);
    border-radius: 999px;
    overflow: hidden;
    margin-bottom: 0.85rem;
}}
.occ-fill {{
    height: 100%;
    border-radius: 999px;
}}

[data-testid="stVerticalBlockBorderWrapper"] {{
    background: linear-gradient(160deg, rgba(22, 28, 44, 0.84) 0%, rgba(12, 16, 28, 0.88) 100%) !important;
    backdrop-filter: blur(22px) !important;
    border: 1px solid var(--hairline) !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.08), 0 12px 28px rgba(0, 0, 0, 0.28) !important;
    border-radius: 22px !important;
    padding: 1.25rem 1.35rem !important;
    transition: border-color 0.25s ease, box-shadow 0.25s ease !important;
}}
[data-testid="stVerticalBlockBorderWrapper"]:hover {{
    border-color: var(--hairline-hover) !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.14), 0 16px 34px rgba(0, 0, 0, 0.38) !important;
}}

/* Clean Frosted File Uploader Dropzone */
[data-testid="stFileUploaderDropzone"] {{
    background-color: rgba(16, 22, 36, 0.82) !important;
    border: 1px dashed rgba(53, 201, 232, 0.42) !important;
    border-radius: 18px !important;
    padding: 1rem 1.25rem !important;
}}
[data-testid="stFileUploaderDropzone"] button {{
    background: rgba(53, 201, 232, 0.14) !important;
    border: 1px solid rgba(53, 201, 232, 0.45) !important;
    border-radius: 999px !important;
    color: #5CE1FF !important;
    font-weight: 600 !important;
    padding: 0.35rem 1rem !important;
}}

.sys-footer {{
    margin-top: 3.5rem;
    padding-top: 1.25rem;
    border-top: 1px solid var(--hairline);
    display: flex;
    justify-content: space-between;
    font-size: 0.75rem;
    font-weight: 500;
    color: var(--steel);
}}
</style>
""", unsafe_allow_html=True)

# ================= 4. RENDER APPLE DYNAMIC ISLAND NOTIFICATION =================
if st.session_state.active_notif is not None:
    n = st.session_state.active_notif
    tone_styles = {
        "cyan": ("#35C9E8", "rgba(53, 201, 232, 0.18)"),
        "green": ("#30D158", "rgba(48, 209, 88, 0.18)"),
        "amber": ("#FF9F0A", "rgba(255, 159, 10, 0.18)"),
        "red": ("#FF453A", "rgba(255, 69, 58, 0.2)"),
    }
    accent, bg_tint = tone_styles.get(n["tone"], tone_styles["cyan"])
    icon_svgs = {
        "check": '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>',
        "star": '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>',
        "radar": '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/><line x1="12" y1="12" x2="18.5" y2="5.5"/></svg>',
        "undo": '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><polyline points="9 14 4 9 9 4"/><path d="M20 20v-7a4 4 0 0 0-4-4H4"/></svg>',
    }
    svg_ico = icon_svgs.get(n["icon"], icon_svgs["check"])

    st.markdown(f"""
<div class="di-anchor" data-seq="{n['seq']}">
<div class="di-pill">
<div class="di-icon" style="color:{accent}; background:{bg_tint}; border:1px solid {accent}55;">
{svg_ico}
</div>
<div>
<div class="di-title">{n['title']}</div>
<div class="di-sub">{n['subtitle']}</div>
</div>
<div class="di-progress" style="background:linear-gradient(90deg, {accent}, #FFFFFF);"></div>
</div>
</div>
""", unsafe_allow_html=True)
    st.session_state.active_notif = None

# ================= 5. DIALOGS (ROOM INSPECTOR & CLEAN PUBLIC REPORT SHEET) =================
@st.dialog("Room Details")
def open_room_dialog(code: str):
    info = st.session_state.mock_rooms[code]
    tag_cls = "tag-available" if info["status"] == "AVAILABLE" else "tag-occupied"
    type_badge = render_room_type_badge(info["room_type"])
    st.markdown(f"""
<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.5rem;">
<span class="dir-sub" style="margin:0;">{info['building'].title()} · {info['floor'].title()}</span>
<span class="tag {tag_cls}">● {info['status'].title()}</span>
</div>
<div style="font-family:var(--sf-display); font-size:1.85rem; font-weight:700; letter-spacing:-0.03em; color:#FFFFFF; margin-bottom:0.1rem;">
{code}
</div>
<div>{type_badge}</div>
<div style="font-size:0.88rem; font-weight:500; color:#5CE1FF; margin-bottom:1rem;">{info['free_until']}</div>
""", unsafe_allow_html=True)

    fac_html = "".join([f'<span class="vibe-chip">{f}</span>' for f in info["facilities"]])
    st.markdown(f'<div style="margin-bottom:1.1rem;">{fac_html}</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-label" style="margin-bottom:0.55rem;">Today\'s Schedule (Mock SLCM)</div>', unsafe_allow_html=True)
    for slot, course in info["schedule"]:
        st.markdown(f"""
<div style="display:flex; justify-content:space-between; padding:0.6rem 0.85rem; background:rgba(6,9,16,0.7); border:1px solid rgba(255,255,255,0.08); border-radius:12px; margin-bottom:6px; font-size:0.86rem;">
<span class="mono-code" style="color:#5CE1FF; font-weight:600;">{slot}</span>
<span style="color:#F5F7FA; font-weight:500;">{course}</span>
</div>
""", unsafe_allow_html=True)

    st.write("")
    btn_label = "Mark as Occupied" if info["status"] == "AVAILABLE" else "Mark as Available"
    if st.button(btn_label, key=f"btn_dlg_{code}"):
        prev_status = info["status"]
        prev_source = info["source"]
        new_status = "OCCUPIED" if prev_status == "AVAILABLE" else "AVAILABLE"
        st.session_state.last_undo = {"code": code, "prev_status": prev_status, "prev_source": prev_source}
        st.session_state.mock_rooms[code]["status"] = new_status
        st.session_state.mock_rooms[code]["source"] = f"Reported {new_status.lower()} via Inspector"
        push_notif(
            f"{code} · {new_status.title()}",
            "Updated via Room Inspector · Tap Undo anytime",
            tone="red" if new_status == "OCCUPIED" else "green",
            icon="check"
        )
        st.rerun()


@st.dialog("Report Live Crowd Condition")
def open_public_report_dialog(area_name: str):
    info = st.session_state.mock_public[area_name]
    st.markdown(f"""
<div style="font-family:var(--sf-display); font-size:1.5rem; font-weight:700; letter-spacing:-0.025em; color:#FFFFFF; margin-bottom:0.2rem;">
{area_name.title()}
</div>
<div style="font-size:0.85rem; color:#8E98A8; margin-bottom:1.1rem;">
Tap the current crowd level and vibe tags below—takes 2 seconds.
</div>
""", unsafe_allow_html=True)

    status_options = ["AVAILABLE", "MODERATE", "FULL"]
    if hasattr(st, "pills"):
        picked = st.pills(
            "1. How crowded is it right now?",
            options=status_options,
            default=info["status"],
            selection_mode="single",
            key=f"status_pills_{area_name}"
        )
        chosen_status = picked if picked is not None else info["status"]
    else:
        chosen_status = st.radio(
            "1. How crowded is it right now?",
            status_options,
            index=status_options.index(info["status"]),
            horizontal=True,
            key=f"rad_dlg_{area_name}"
        )

    preview_map = {
        "AVAILABLE": ("tag-available", "~24% Occupancy · Plenty of open seats"),
        "MODERATE": ("tag-moderate", "~58% Occupancy · Several tables open"),
        "FULL": ("tag-occupied", "~92% Occupancy · Near peak capacity"),
    }
    p_cls, p_desc = preview_map[chosen_status]
    st.markdown(f'<div style="margin:-0.25rem 0 0.85rem 0;"><span class="tag {p_cls}">● Selected: {chosen_status.title()} · {p_desc}</span></div>', unsafe_allow_html=True)

    tag_options = ["Power Outlets", "Cold AC", "Short Queue", "Open Tables", "Busy Study Groups", "Outlets Full"]
    default_tags = [t for t in info["vibe_tags"] if t in tag_options]
    if hasattr(st, "pills"):
        chosen_tags = st.pills(
            "2. Tap current vibe tags (optional)",
            options=tag_options,
            default=default_tags,
            selection_mode="multi",
            key=f"vibe_pills_{area_name}"
        )
    else:
        chosen_tags = st.multiselect(
            "2. Select current vibe tags",
            tag_options,
            default=default_tags,
            key=f"ms_dlg_{area_name}"
        )

    st.write("")
    if st.button(f"Publish {area_name.title()} Update", key=f"btn_submit_dlg_{area_name}"):
        presets = {
            "AVAILABLE": (24, "Low density. Plenty of open tables available.", "green"),
            "MODERATE": (58, "Moderate traffic. Several tables still open.", "amber"),
            "FULL": (92, "Near peak capacity. Difficult to find seating.", "red")
        }
        occ, auto_note, tone = presets[chosen_status]
        final_tags = list(chosen_tags) if chosen_tags else ["Student Report"]

        st.session_state.mock_public[area_name]["status"] = chosen_status
        st.session_state.mock_public[area_name]["occupancy"] = occ
        st.session_state.mock_public[area_name]["note"] = auto_note
        st.session_state.mock_public[area_name]["vibe_tags"] = final_tags
        st.session_state.mock_public[area_name]["updated"] = "Just now"
        ping_summary = f"Reported {chosen_status.title()} · {', '.join(final_tags[:2])}"
        st.session_state.mock_public[area_name]["pings"].insert(0, ("Just now", ping_summary))
        st.session_state.mock_public[area_name]["pings"] = st.session_state.mock_public[area_name]["pings"][:3]

        push_notif(
            f"{area_name.title()} · {chosen_status.title()}",
            f"Live crowd updated to {occ}% · Added to student pings",
            tone=tone,
            icon="radar"
        )
        st.rerun()

# ================= 6. HELPER FOR APPLE ACTIVITY RING KPI =================
def render_ring_kpi(label: str, count: int, total: int, subtitle: str, color: str):
    pct = int(round((count / max(1, total)) * 100))
    circ = 138.23
    offset = round(circ * (1 - pct / 100), 1)
    st.markdown(f"""
<div class="kpi-card">
<div>
<div class="kpi-label">{label}</div>
<div class="kpi-value">{count:02d}</div>
<div class="kpi-meta">{subtitle}</div>
</div>
<div class="ring-box">
<svg width="62" height="62" viewBox="0 0 56 56">
<circle cx="28" cy="28" r="22" fill="none" stroke="rgba(255,255,255,0.09)" stroke-width="5.5"/>
<circle cx="28" cy="28" r="22" fill="none" stroke="{color}" stroke-width="5.5" stroke-linecap="round" stroke-dasharray="{circ}" stroke-dashoffset="{offset}" transform="rotate(-90 28 28)"/>
</svg>
<span class="ring-pct">{pct}%</span>
</div>
</div>
""", unsafe_allow_html=True)

# ================= 7. TOP APPLE GLASS NAVIGATION BAR =================
st.markdown('<div class="makara-bar"></div>', unsafe_allow_html=True)

h_brand, h_nav1, h_nav2, h_nav3, h_nav4, h_status = st.columns([2.15, 0.95, 1.0, 1.2, 1.0, 1.9])
with h_brand:
    st.markdown("""
<div class="brand-wrap">
<div class="brand-squircle">
<svg width="19" height="19" viewBox="0 0 16 16" shape-rendering="crispEdges">
<rect x="3" y="4" width="10" height="7" fill="#35C9E8"/>
<rect x="4" y="5" width="8" height="4" fill="#060910"/>
<rect x="5" y="6" width="2" height="2" fill="#FFFFFF"/>
<rect x="9" y="6" width="2" height="2" fill="#FFFFFF"/>
<rect x="7" y="2" width="2" height="1" fill="#C43249"/>
</svg>
</div>
<div>
<div class="brand-title">SpaceChill</div>
<div class="brand-meta">Fasilkom UI · Group 15</div>
</div>
</div>
""", unsafe_allow_html=True)
with h_nav1:
    st.button("Overview", key="nav_overview", on_click=set_page, args=("OVERVIEW",))
with h_nav2:
    st.button("Directory", key="nav_directory", on_click=set_page, args=("DIRECTORY",))
with h_nav3:
    st.button("Public Areas", key="nav_public", on_click=set_page, args=("PUBLIC AREAS",))
with h_nav4:
    st.button("AI Vision", key="nav_ai", on_click=set_page, args=("AI VISION",))
with h_status:
    if st.session_state.last_undo is not None:
        u_code = st.session_state.last_undo["code"]
        st.button(f"↺ Undo {u_code}", key="undo_last_btn", on_click=undo_last_change)
    else:
        st.markdown(f"""
<div class="live-pill">
<span class="live-dot"></span>{wib_day} · {wib_time} WIB · {total_available:02d} Open
</div>
""", unsafe_allow_html=True)

st.markdown("<hr style='border:none; border-top:1px solid rgba(255,255,255,0.08); margin:0.95rem 0 1.4rem 0;'>", unsafe_allow_html=True)

# ================= PAGE 1: SIGNATURE INTERACTIVE HOMEPAGE =================
if st.session_state.page == "OVERVIEW":
    st.markdown(f"""
<div class="hero-center">
<div class="companion-pill">
<span class="mini-mascot-badge">
<svg width="14" height="14" viewBox="0 0 16 16" shape-rendering="crispEdges">
<rect x="3" y="4" width="10" height="7" fill="#35C9E8"/>
<rect x="4" y="5" width="8" height="4" fill="#060910"/>
<rect x="5" y="6" width="2" height="2" fill="#FFFFFF"/>
<rect x="9" y="6" width="2" height="2" fill="#FFFFFF"/>
</svg>
</span>
<span class="companion-text">Fasilkom UI Campus Radar · <strong>{cls_available} classrooms free</strong> & Kantin Pacil at {area_umum["KANTIN PACIL"]["occupancy"]}%</span>
</div>
<h1 class="hero-title">
Know where to
<span class="rotate-slot">
<span class="rotate-words">
<span>study in peace</span>
<span>grab lunch fast</span>
<span>chill at Pacil</span>
</span>
</span><br>
before you walk.
</h1>
<div class="hero-sub">
Walking up to Floor 6 just to get humbled by a locked door? Couldn't be you.<br>
<strong>SpaceChill</strong> uses SLCM schedules, student pings, and AI cams to spill where the open spots at Fasilkom actually are.
</div>
<div class="pillar-strip">
<span class="pillar-chip"><span class="pillar-num">01</span> SLCM Empty Classrooms</span>
<span class="pillar-chip"><span class="pillar-num">02</span> Kantin & Lounge Crowd Tracker</span>
<span class="pillar-chip"><span class="pillar-num">03</span> YOLOv8 AI Vision Detection</span>
</div>
</div>
""", unsafe_allow_html=True)

    _, cta1, cta2, _ = st.columns([1.35, 1.2, 1.2, 1.35])
    with cta1:
        st.button("Find an Open Room ↗", key="cta_primary_dir", on_click=set_page, args=("DIRECTORY",))
    with cta2:
        st.button("Check Kantin & Lounge", key="cta_secondary_pub", on_click=set_page, args=("PUBLIC AREAS",))

    st.write("")

    kantin_occ = area_umum["KANTIN PACIL"]["occupancy"]
    lounge_occ = area_umum["STUDENT LOUNGE"]["occupancy"]

    interactive_deck = f"""
<!DOCTYPE html>
<html>
<head>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    background: transparent;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "SF Pro Display", "Helvetica Neue", Arial, sans-serif;
    color: #F5F7FA;
    -webkit-font-smoothing: antialiased;
    overflow: hidden;
  }}

  .deck {{
    position: relative;
    width: 100%;
    height: 572px;
    border-radius: 28px;
    background:
      radial-gradient(circle at 18% 0%, rgba(40, 86, 166, 0.28) 0%, transparent 48%),
      radial-gradient(circle at 86% 100%, rgba(53, 201, 232, 0.14) 0%, transparent 45%),
      linear-gradient(165deg, rgba(18, 24, 38, 0.95) 0%, rgba(7, 11, 20, 0.98) 100%);
    border: 1px solid rgba(255, 255, 255, 0.11);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.14), 0 26px 56px rgba(0, 0, 0, 0.52);
    padding: 18px 22px 18px 22px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}

  /* Floating Micro-Toast Inside Deck */
  .deck-toast {{
    position: absolute;
    top: 14px;
    left: 50%;
    transform: translateX(-50%) translateY(-16px) scale(0.88);
    opacity: 0;
    pointer-events: none;
    z-index: 30;
    background: rgba(6, 9, 16, 0.94);
    border: 1px solid rgba(53, 201, 232, 0.55);
    color: #FFFFFF;
    padding: 7px 16px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 600;
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.6);
    transition: all 0.28s cubic-bezier(0.34, 1.56, 0.64, 1);
    display: flex;
    align-items: center;
    gap: 8px;
  }}
  .deck-toast.show {{
    opacity: 1;
    transform: translateX(-50%) translateY(0px) scale(1);
  }}

  /* Top Command Strip */
  .deck-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    margin-bottom: 12px;
  }}
  .title-cluster {{ display: flex; align-items: center; gap: 10px; }}
  .pulse-ring {{
    width: 10px; height: 10px; border-radius: 50%;
    background: #35C9E8; box-shadow: 0 0 12px #35C9E8;
    animation: breathe 2s infinite;
  }}
  @keyframes breathe {{
    0%, 100% {{ transform: scale(1); opacity: 1; }}
    50% {{ transform: scale(1.35); opacity: 0.55; }}
  }}
  .deck-title {{ font-size: 15.5px; font-weight: 700; letter-spacing: -0.025em; color: #FFFFFF; }}
  .open-counter {{
    font-family: "SF Mono", ui-monospace, Menlo, monospace;
    font-size: 10.5px; font-weight: 600; color: #5CE1FF;
    background: rgba(53, 201, 232, 0.12);
    border: 1px solid rgba(53, 201, 232, 0.32);
    padding: 3px 10px; border-radius: 999px;
  }}

  /* Signature 3-Mode Switcher */
  .mode-bar {{
    display: inline-flex; gap: 4px; padding: 4px;
    background: rgba(6, 9, 16, 0.82);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 999px;
  }}
  .mode-btn {{
    border: none; background: transparent; color: #8E98A8;
    font-family: inherit; font-size: 11.5px; font-weight: 600;
    padding: 6px 14px; border-radius: 999px; cursor: pointer;
    transition: all 0.26s cubic-bezier(0.34, 1.56, 0.64, 1);
  }}
  .mode-btn:hover {{ color: #FFFFFF; background: rgba(255, 255, 255, 0.08); }}
  .mode-btn:active {{ transform: scale(0.92); }}
  .mode-btn.active {{
    color: #FFFFFF;
    background: linear-gradient(180deg, #2F7CF6 0%, #1F57C3 100%);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.34), 0 4px 14px rgba(31, 87, 195, 0.5);
  }}

  /* View Panels */
  .view-panel {{ display: none; flex: 1; flex-direction: column; justify-content: space-between; }}
  .view-panel.active {{ display: flex; animation: panelIn 0.28s cubic-bezier(0.16, 1, 0.3, 1); }}
  @keyframes panelIn {{
    from {{ opacity: 0; transform: translateY(6px); }}
    to   {{ opacity: 1; transform: translateY(0); }}
  }}

  /* Mood Matcher Strip + Time Scrubber Row */
  .controls-row {{
    display: flex; align-items: center; justify-content: space-between;
    gap: 12px; flex-wrap: wrap;
    background: rgba(6, 10, 18, 0.72);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 16px; padding: 10px 14px; margin-bottom: 12px;
  }}
  .scrub-left {{ display: flex; align-items: center; gap: 14px; flex: 1.25; min-width: 260px; }}
  .scrub-meta {{ min-width: 128px; }}
  .scrub-kicker {{ font-size: 9.5px; font-weight: 600; color: #8E98A8; text-transform: uppercase; letter-spacing: 0.05em; }}
  .scrub-clock {{
    font-family: "SF Mono", ui-monospace, Menlo, monospace;
    font-size: 14.5px; font-weight: 700; color: #5CE1FF; margin-top: 1px;
  }}
  .scrub-slider-wrap {{ flex: 1; }}
  input[type=range].time-range {{
    -webkit-appearance: none; width: 100%; height: 6px; border-radius: 999px;
    background: linear-gradient(90deg, #2856A6 0%, #35C9E8 50%, #60A5FA 100%);
    outline: none; cursor: pointer;
  }}
  input[type=range].time-range::-webkit-slider-thumb {{
    -webkit-appearance: none; width: 18px; height: 18px; border-radius: 50%;
    background: #FFFFFF; border: 3px solid #35C9E8;
    box-shadow: 0 0 14px rgba(53, 201, 232, 0.85);
    cursor: grab; transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
  }}
  input[type=range].time-range::-webkit-slider-thumb:hover {{ transform: scale(1.18); }}
  .scrub-ticks {{
    display: flex; justify-content: space-between;
    font-family: "SF Mono", ui-monospace, Menlo, monospace;
    font-size: 9.5px; color: #7B8698; margin-top: 4px;
  }}

  .vibe-bar {{ display: flex; gap: 5px; flex-wrap: wrap; }}
  .vibe-btn {{
    position: relative; overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.1);
    background: rgba(255, 255, 255, 0.04); color: #9AA6B8; font-family: inherit;
    font-size: 11px; font-weight: 600; padding: 6px 11px;
    border-radius: 999px; cursor: pointer;
    transition: all 0.24s cubic-bezier(0.34, 1.56, 0.64, 1);
  }}
  .vibe-btn:hover {{ color: #FFFFFF; border-color: rgba(53, 201, 232, 0.45); transform: translateY(-1px); }}
  .vibe-btn:active {{ transform: scale(0.91); }}
  .vibe-btn.active {{
    color: #FFFFFF;
    background: rgba(53, 201, 232, 0.2);
    border-color: #35C9E8;
    box-shadow: 0 0 12px rgba(53, 201, 232, 0.26);
  }}

  /* 3D Perspective Card Grid */
  .spot-grid {{
    display: grid; grid-template-columns: repeat(4, 1fr);
    gap: 11px; margin-bottom: 12px; perspective: 900px;
  }}
  @media (max-width: 780px) {{ .spot-grid {{ grid-template-columns: repeat(2, 1fr); }} }}

  .spot-tile {{
    position: relative; overflow: hidden; text-align: left;
    background: linear-gradient(155deg, rgba(255, 255, 255, 0.055) 0%, rgba(255, 255, 255, 0.02) 100%);
    border: 1px solid rgba(255, 255, 255, 0.1);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.1), 0 8px 20px rgba(0, 0, 0, 0.28);
    border-radius: 17px; padding: 12px 13px; cursor: pointer;
    color: #F5F7FA; font-family: inherit; transform-style: preserve-3d;
    transition: transform 0.18s ease-out, border-color 0.22s ease, background 0.22s ease, box-shadow 0.25s ease, opacity 0.25s ease;
  }}
  .spot-tile::before {{
    content: ""; position: absolute; inset: 0;
    background: radial-gradient(200px circle at var(--mx, 50%) var(--my, 50%), rgba(53, 201, 232, 0.22), transparent 65%);
    opacity: 0; transition: opacity 0.22s ease; pointer-events: none;
  }}
  .spot-tile:hover {{
    border-color: rgba(53, 201, 232, 0.58);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.22), 0 18px 34px rgba(0, 0, 0, 0.45);
  }}
  .spot-tile:hover::before {{ opacity: 1; }}
  .spot-tile.selected {{
    border-color: #35C9E8;
    background: linear-gradient(155deg, rgba(40, 86, 166, 0.44) 0%, rgba(16, 24, 42, 0.94) 100%);
    box-shadow: 0 0 0 1px rgba(53, 201, 232, 0.48), 0 14px 30px rgba(40, 86, 166, 0.38);
  }}
  .spot-tile.dimmed {{ opacity: 0.26; filter: grayscale(0.45); }}

  .st-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 7px; }}
  .st-loc {{ font-size: 10px; font-weight: 500; color: #8E98A8; }}
  .st-dot {{ width: 8px; height: 8px; border-radius: 50%; }}
  .dot-free {{ background: #35C9E8; box-shadow: 0 0 10px rgba(53, 201, 232, 0.9); }}
  .dot-mod  {{ background: #FF9F0A; box-shadow: 0 0 10px rgba(255, 159, 10, 0.9); }}
  .dot-full {{ background: #FF453A; box-shadow: 0 0 10px rgba(255, 69, 58, 0.9); }}
  .st-name {{ font-size: 15.5px; font-weight: 700; letter-spacing: -0.025em; color: #FFFFFF; margin-bottom: 2px; }}
  .st-meta {{ font-size: 11px; color: #A0AAB8; margin-bottom: 7px; }}
  .mini-meter {{ width: 100%; height: 4px; background: rgba(255, 255, 255, 0.08); border-radius: 999px; overflow: hidden; margin-bottom: 7px; }}
  .mini-fill {{ height: 100%; border-radius: 999px; transition: width 0.4s cubic-bezier(0.22, 1, 0.36, 1); }}
  .st-tag {{ display: inline-block; font-size: 10px; font-weight: 600; padding: 2px 8px; border-radius: 999px; background: rgba(255, 255, 255, 0.07); color: #D5E0F0; }}

  /* ================= MODE 2: INTERACTIVE FASILKOM BUILDING RADAR ================= */
  .bldg-layout {{
    display: grid;
    grid-template-columns: 1.15fr 1fr;
    gap: 16px;
    flex: 1;
    margin-bottom: 12px;
  }}
  .floor-stack {{
    display: flex;
    flex-direction: column;
    gap: 7px;
    justify-content: center;
  }}
  .floor-slice {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 14px;
    border-radius: 14px;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.09);
    cursor: pointer;
    transition: all 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
    color: #F5F7FA;
    font-family: inherit;
    text-align: left;
  }}
  .floor-slice:hover {{
    transform: translateX(6px);
    border-color: rgba(53, 201, 232, 0.55);
    background: rgba(27, 41, 64, 0.65);
  }}
  .floor-slice.active {{
    transform: translateX(8px);
    border-color: #35C9E8;
    background: linear-gradient(90deg, rgba(47, 124, 246, 0.34) 0%, rgba(16, 24, 42, 0.9) 100%);
    box-shadow: 0 8px 22px rgba(40, 86, 166, 0.35);
  }}
  .fs-code {{ font-family: "SF Mono", ui-monospace, Menlo, monospace; font-size: 11px; font-weight: 700; color: #5CE1FF; margin-right: 10px; }}
  .fs-name {{ font-size: 13px; font-weight: 600; color: #FFFFFF; }}
  .fs-pill {{ font-size: 10.5px; font-weight: 600; padding: 3px 9px; border-radius: 999px; }}
  .fp-free {{ background: rgba(53, 201, 232, 0.14); color: #5CE1FF; border: 1px solid rgba(53, 201, 232, 0.35); }}
  .fp-mod  {{ background: rgba(255, 159, 10, 0.15); color: #FFB340; border: 1px solid rgba(255, 159, 10, 0.35); }}
  .fp-full {{ background: rgba(255, 69, 58, 0.15); color: #FF7B89; border: 1px solid rgba(255, 69, 58, 0.38); }}

  .floor-detail-card {{
    background: rgba(6, 10, 18, 0.8);
    border: 1px solid rgba(53, 201, 232, 0.25);
    border-radius: 20px;
    padding: 18px 20px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .fd-kicker {{ font-family: "SF Mono", ui-monospace, monospace; font-size: 10.5px; color: #5CE1FF; font-weight: 600; }}
  .fd-title {{ font-size: 21px; font-weight: 700; letter-spacing: -0.03em; color: #FFFFFF; margin: 4px 0 6px 0; }}
  .fd-desc {{ font-size: 12.5px; color: #9AA6B8; line-height: 1.5; margin-bottom: 14px; }}
  .fd-room-row {{
    display: flex; justify-content: space-between; align-items: center;
    padding: 9px 12px; border-radius: 12px;
    background: rgba(255, 255, 255, 0.04); border: 1px solid rgba(255, 255, 255, 0.08);
    margin-bottom: 7px; font-size: 12.5px;
  }}

  /* ================= MODE 3: INTERACTIVE "HOW SPACECHILL WORKS" ================= */
  .tour-layout {{
    display: grid;
    grid-template-columns: 0.95fr 1.25fr;
    gap: 16px;
    flex: 1;
    margin-bottom: 12px;
  }}
  .tour-steps {{ display: flex; flex-direction: column; gap: 10px; justify-content: center; }}
  .tour-step-btn {{
    text-align: left; font-family: inherit; cursor: pointer;
    padding: 14px 16px; border-radius: 16px;
    background: rgba(255, 255, 255, 0.035);
    border: 1px solid rgba(255, 255, 255, 0.09);
    color: #F5F7FA;
    transition: all 0.26s cubic-bezier(0.34, 1.56, 0.64, 1);
  }}
  .tour-step-btn:hover {{
    border-color: rgba(53, 201, 232, 0.5);
    transform: translateX(4px);
  }}
  .tour-step-btn.active {{
    background: linear-gradient(145deg, rgba(47, 124, 246, 0.34) 0%, rgba(16, 24, 42, 0.92) 100%);
    border-color: #35C9E8;
    box-shadow: 0 10px 26px rgba(40, 86, 166, 0.35);
  }}
  .ts-num {{ font-family: "SF Mono", ui-monospace, monospace; font-size: 10.5px; font-weight: 700; color: #5CE1FF; }}
  .ts-head {{ font-size: 14.5px; font-weight: 700; margin: 3px 0; }}
  .ts-sub {{ font-size: 11.5px; color: #9AA6B8; line-height: 1.4; }}

  .tour-stage {{
    background: rgba(6, 10, 18, 0.85);
    border: 1px solid rgba(53, 201, 232, 0.28);
    border-radius: 20px;
    padding: 20px 22px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .tour-visual-box {{
    background: rgba(20, 26, 40, 0.72);
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 14px;
    padding: 14px;
    margin: 12px 0;
  }}

  /* Bottom Companion Console */
  .insight-bar {{
    display: flex; align-items: center; justify-content: space-between; gap: 14px; flex-wrap: wrap;
    background: rgba(6, 10, 18, 0.86); border: 1px solid rgba(53, 201, 232, 0.24);
    border-radius: 20px; padding: 11px 15px;
  }}
  .chilly-left {{ display: flex; align-items: center; gap: 12px; flex: 1; min-width: 240px; }}
  .chilly-avatar {{
    width: 42px; height: 42px; border-radius: 13px;
    background: linear-gradient(145deg, #1B2940 0%, #2856A6 100%);
    border: 1px solid rgba(53, 201, 232, 0.55);
    display: flex; align-items: center; justify-content: center; flex-shrink: 0;
    cursor: pointer; transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
  }}
  .chilly-avatar:hover {{ transform: scale(1.1) rotate(-5deg); }}
  .chilly-bounce {{ animation: popBounce 0.42s cubic-bezier(0.34, 1.56, 0.64, 1); }}
  @keyframes popBounce {{ 0% {{ transform: scale(1); }} 45% {{ transform: scale(1.18) translateY(-4px); }} 100% {{ transform: scale(1); }} }}
  .insight-title {{ font-size: 13px; font-weight: 700; color: #FFFFFF; }}
  .insight-desc {{ font-size: 11.5px; color: #8E98A8; margin-top: 2px; }}

  .action-pair {{ display: flex; gap: 8px; align-items: center; }}
  .ping-btn {{
    position: relative; overflow: hidden;
    background: linear-gradient(180deg, #2F7CF6 0%, #1F57C3 100%);
    border: 1px solid rgba(125, 211, 252, 0.55); color: #FFFFFF;
    font-family: inherit; font-size: 11.5px; font-weight: 600;
    padding: 8px 15px; border-radius: 999px; cursor: pointer;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.35), 0 6px 18px rgba(31, 87, 195, 0.45);
    transition: all 0.28s cubic-bezier(0.34, 1.56, 0.64, 1);
  }}
  .ping-btn:hover {{ transform: translateY(-2px) scale(1.03); filter: brightness(1.08); }}
  .ping-btn:active {{ transform: scale(0.92); }}
  .surprise-btn {{
    position: relative; overflow: hidden;
    background: rgba(53, 201, 232, 0.12);
    border: 1px solid rgba(53, 201, 232, 0.42); color: #5CE1FF;
    font-family: inherit; font-size: 11.5px; font-weight: 600;
    padding: 8px 14px; border-radius: 999px; cursor: pointer;
    transition: all 0.28s cubic-bezier(0.34, 1.56, 0.64, 1);
  }}
  .surprise-btn:hover {{ background: rgba(53, 201, 232, 0.22); transform: translateY(-2px) scale(1.03); }}
  .surprise-btn:active {{ transform: scale(0.92); }}

  .ripple {{
    position: absolute; border-radius: 50%; background: rgba(255, 255, 255, 0.45);
    transform: scale(0); animation: rippleAnim 0.55s ease-out forwards; pointer-events: none;
  }}
  @keyframes rippleAnim {{ to {{ transform: scale(3.4); opacity: 0; }} }}
</style>
</head>
<body>
<div class="deck">
  <div class="deck-toast" id="deckToast">
    <span style="color:#30D158;">●</span><span id="deckToastMsg">Checked in!</span>
  </div>

  <!-- TOP COMMAND HEADER -->
  <div class="deck-top">
    <div class="title-cluster">
      <span class="pulse-ring"></span>
      <span class="deck-title">SpaceChill Command Deck</span>
      <span class="open-counter" id="openCounter">4 OPEN SPOTS</span>
    </div>
    <div class="mode-bar">
      <button class="mode-btn active" onclick="switchMode('pulse', this)">Live Pulse</button>
      <button class="mode-btn" onclick="switchMode('map', this)">Building Radar</button>
      <button class="mode-btn" onclick="switchMode('tour', this)">How It Works</button>
    </div>
  </div>

  <!-- VIEW 1: LIVE CAMPUS PULSE (3D TILT + SCRUBBER + SCENARIO MATCHER) -->
  <div class="view-panel active" id="panel-pulse">
    <div class="controls-row">
      <div class="scrub-left">
        <div class="scrub-meta">
          <div class="scrub-kicker">Campus Timeline</div>
          <div class="scrub-clock" id="scrubClock">{wib_time} WIB · NOW</div>
        </div>
        <div class="scrub-slider-wrap">
          <input type="range" min="0" max="4" value="2" step="1" class="time-range" id="timeSlider" oninput="onSlideTime(this.value)">
          <div class="scrub-ticks">
            <span>09:00</span><span>12:00</span><span id="nowTick" style="color:#5CE1FF;font-weight:700;">{wib_time} Now</span><span>16:15</span><span>17:30</span>
          </div>
        </div>
      </div>
      <div class="vibe-bar">
        <button class="vibe-btn active" onclick="filterVibe('all', this, event)">All</button>
        <button class="vibe-btn" onclick="filterVibe('focus', this, event)">Quiet Focus</button>
        <button class="vibe-btn" onclick="filterVibe('group', this, event)">Group Work</button>
        <button class="vibe-btn" onclick="filterVibe('lab', this, event)">Need a PC</button>
        <button class="vibe-btn" onclick="filterVibe('public', this, event)">Eat & Chill</button>
      </div>
    </div>

    <div class="spot-grid" id="spotGrid"></div>
  </div>

  <!-- VIEW 2: INTERACTIVE FASILKOM BUILDING FLOOR RADAR -->
  <div class="view-panel" id="panel-map">
    <div class="bldg-layout">
      <div class="floor-stack" id="floorStack"></div>
      <div class="floor-detail-card" id="floorDetailCard"></div>
    </div>
  </div>

  <!-- VIEW 3: INTERACTIVE "HOW SPACECHILL WORKS" WALKTHROUGH -->
  <div class="view-panel" id="panel-tour">
    <div class="tour-layout">
      <div class="tour-steps">
        <button class="tour-step-btn active" onclick="selectTour(0, this)">
          <div class="ts-num">STEP 01 · SCHEDULE INTELLIGENCE</div>
          <div class="ts-head">Real-Time SLCM Room Sync</div>
          <div class="ts-sub">Automatically matches Fasilkom UI class timetables so you see open rooms & exact free windows.</div>
        </button>
        <button class="tour-step-btn" onclick="selectTour(1, this)">
          <div class="ts-num">STEP 02 · STUDENT CROWDSOURCING</div>
          <div class="ts-head">2-Second Live Crowd Reports</div>
          <div class="ts-sub">Students report Kantin Pacil, Student Lounge, or surprise room usage with vibe tags & instant Undo.</div>
        </button>
        <button class="tour-step-btn" onclick="selectTour(2, this)">
          <div class="ts-num">STEP 03 · COMPUTER VISION</div>
          <div class="ts-head">YOLOv8 Occupancy Detection</div>
          <div class="ts-sub">AI detects headcount in public zones and converts crowd density into clear Available / Moderate / Full tags.</div>
        </button>
      </div>
      <div class="tour-stage" id="tourStage"></div>
    </div>
  </div>

  <!-- PERSISTENT BOTTOM COMPANION CONSOLE -->
  <div class="insight-bar">
    <div class="chilly-left">
      <div class="chilly-avatar" id="chillyAvatar" onclick="pickBestSpot(event)" title="Tap Chilly to find the best open spot">
        <svg width="24" height="24" viewBox="0 0 16 16" shape-rendering="crispEdges">
          <rect x="7" y="1" width="2" height="1" fill="#C43249"/>
          <rect x="3" y="4" width="10" height="7" fill="#35C9E8"/>
          <rect x="4" y="5" width="8" height="4" fill="#060910"/>
          <rect x="5" y="6" width="2" height="2" fill="#FFFFFF"/>
          <rect x="9" y="6" width="2" height="2" fill="#FFFFFF"/>
        </svg>
      </div>
      <div>
        <div class="insight-title" id="insightTitle">Room A6.01 — Open & ready for study</div>
        <div class="insight-desc" id="insightDesc">Click any space card above, drag the timeline, or switch to Building Radar to explore floors.</div>
      </div>
    </div>
    <div class="action-pair">
      <button class="ping-btn" id="checkinBtn" onclick="checkInSpot(event)">✦ Check-In · A6.01</button>
      <button class="surprise-btn" onclick="pickBestSpot(event)">Best Spot</button>
    </div>
  </div>
</div>

<script>
  function getLiveWIB() {{
  return new Intl.DateTimeFormat('en-GB', {{
    timeZone: 'Asia/Jakarta', hour: '2-digit', minute: '2-digit', hour12: false
  }}).format(new Date());
}}

const TIME_LABELS = ['09:00 WIB · MORNING', '12:00 WIB · LUNCH PEAK', `${{getLiveWIB()}} WIB · NOW`, '16:15 WIB · IN 1 HR', '17:30 WIB · EVENING'];

// Auto-update menit di slot NOW tiap 15 detik tanpa reload halaman
setInterval(() => {{
  const live = getLiveWIB();
  TIME_LABELS[2] = `${{live}} WIB · NOW`;
  const tick = document.getElementById('nowTick');
  if (tick) tick.textContent = `${{live}} Now`;
  if (curSlot === 2) document.getElementById('scrubClock').textContent = TIME_LABELS[2];
}}, 15000);
  const NOW_SYNCED = {now_synced_json};

  const TIMELINE = [
    [
      {{ id:'A6.01', loc:'Gedung Baru · F06', name:'Room A6.01', meta:'Occupied · Anaperancis', pct:82, color:'#FF453A', dot:'dot-full', tag:'Free at 09:40', vibes:'all', title:'Room A6.01 — Morning lecture active', desc:'Anaperancis C runs until 09:40 WIB.' }},
      {{ id:'A2.51', loc:'Gedung Baru · F02', name:'Room A2.51', meta:'Occupied · Business Tech', pct:78, color:'#FF453A', dot:'dot-full', tag:'Free at 09:40', vibes:'all', title:'Room A2.51 — Business Tech A in progress', desc:'Wrapping up in 40 minutes.' }},
      {{ id:'A2.01', loc:'Gedung Baru · F02', name:'Audit A2.01', meta:'Available · Morning', pct:12, color:'#35C9E8', dot:'dot-free', tag:'Open till 10:00', vibes:'all focus group', title:'Auditorium A2.01 — Wide open early', desc:'Quiet spacious room before 10:00 Computer Networks lecture.' }},
      {{ id:'Lab 1101/1103', loc:'Gedung Lama · F01', name:'Lab 1101/1103', meta:'Available · 46 PCs', pct:18, color:'#35C9E8', dot:'dot-free', tag:'Morning Grind', vibes:'all focus lab', title:'Lab 1101/1103 — Open all morning', desc:'Zero lab classes until 13:00 WIB.' }},
      {{ id:'Kantin', loc:'Public Zone', name:'Kantin Pacil', meta:'28% Quiet', pct:28, color:'#35C9E8', dot:'dot-free', tag:'Zero Queue', vibes:'all public', title:'Kantin Pacil — Chill breakfast vibe (28%)', desc:'Fast service and plenty of shaded tables.' }},
      {{ id:'Lounge', loc:'Public Zone', name:'Student Lounge', meta:'35% Available', pct:35, color:'#35C9E8', dot:'dot-free', tag:'Outlets Open', vibes:'all public focus', title:'Student Lounge — Calm morning (35%)', desc:'Best hour to grab a corner sofa with power outlets.' }},
      {{ id:'A3.06', loc:'Gedung Baru · F03', name:'Room A3.06', meta:'Available · 1h Free', pct:10, color:'#35C9E8', dot:'dot-free', tag:'Cold AC', vibes:'all focus', title:'Room A3.06 — Empty until 10:00', desc:'Great quick review spot before Calculus 1.' }},
      {{ id:'Lab A1.01', loc:'Gedung Baru · F01', name:'Lab A1.01', meta:'Occupied · APAP A', pct:88, color:'#FF453A', dot:'dot-full', tag:'Ends 09:40', vibes:'all', title:'Lab A1.01 — Morning practicum', desc:'Switch to Lab 1101 in Gedung Lama.' }}
    ],
    [
      {{ id:'A6.01', loc:'Gedung Baru · F06', name:'Room A6.01', meta:'Available · Lunch Break', pct:16, color:'#35C9E8', dot:'dot-free', tag:'Cold AC', vibes:'all focus group', title:'Room A6.01 — Open during lunch break', desc:'Escape the Kantin rush up on Floor 06.' }},
      {{ id:'A2.51', loc:'Gedung Baru · F02', name:'Room A2.51', meta:'Available · 1h Free', pct:14, color:'#35C9E8', dot:'dot-free', tag:'Quiet Break', vibes:'all focus', title:'Room A2.51 — Quiet midday escape', desc:'Open until 13:00 Calculus 1 class.' }},
      {{ id:'A2.01', loc:'Gedung Baru · F02', name:'Audit A2.01', meta:'Available · 1h Free', pct:20, color:'#35C9E8', dot:'dot-free', tag:'Cool AC', vibes:'all group', title:'Auditorium A2.01 — Free till 13:00', desc:'Plenty of cool seats for midday recharge.' }},
      {{ id:'Lab 1101/1103', loc:'Gedung Lama · F01', name:'Lab 1101/1103', meta:'Available · 1h Free', pct:22, color:'#35C9E8', dot:'dot-free', tag:'46 PCs', vibes:'all focus lab', title:'Lab 1101/1103 — Open before 13:00', desc:'Quick hour to push code before afternoon labs.' }},
      {{ id:'Kantin', loc:'Public Zone', name:'Kantin Pacil', meta:'94% Lunch Rush', pct:94, color:'#FF453A', dot:'dot-full', tag:'Long Queue', vibes:'all public', title:'Kantin Pacil — Peak lunch rush (94%)', desc:'Very crowded! Consider eating at 13:15 instead.' }},
      {{ id:'Lounge', loc:'Public Zone', name:'Student Lounge', meta:'80% Busy', pct:80, color:'#FF9F0A', dot:'dot-mod', tag:'Limited Seats', vibes:'all public group', title:'Student Lounge — High midday traffic (80%)', desc:'Mostly full between morning and afternoon lectures.' }},
      {{ id:'A3.06', loc:'Gedung Baru · F03', name:'Room A3.06', meta:'Available · 1h Free', pct:15, color:'#35C9E8', dot:'dot-free', tag:'Empty Desks', vibes:'all focus', title:'Room A3.06 — Open during break', desc:'Free until 13:00 WIB.' }},
      {{ id:'Lab A1.01', loc:'Gedung Baru · F01', name:'Lab A1.01', meta:'Available · 1h Free', pct:18, color:'#35C9E8', dot:'dot-free', tag:'Open PCs', vibes:'all focus lab', title:'Lab A1.01 — Free till 13:00', desc:'Empty workstations available before DDP 1 B.' }}
    ],
    NOW_SYNCED,
    [
      {{ id:'A6.01', loc:'Gedung Baru · F06', name:'Room A6.01', meta:'Occupied · Calculus 1', pct:85, color:'#FF453A', dot:'dot-full', tag:'Free at 16:50', vibes:'all', title:'Room A6.01 — Calculus 1 G in session', desc:'Starts at 16:00 WIB. Switch to A3.06 or A2.51 for an empty room.' }},
      {{ id:'A2.51', loc:'Gedung Baru · F02', name:'Room A2.51', meta:'Still Free · 1h 10m', pct:14, color:'#35C9E8', dot:'dot-free', tag:'Quiet Study Zone', vibes:'all focus', title:'Room A2.51 — Still completely open', desc:'Best quiet spot at 16:15 WIB with zero classes scheduled.' }},
      {{ id:'A2.01', loc:'Gedung Baru · F02', name:'Audit A2.01', meta:'Open until closing', pct:16, color:'#35C9E8', dot:'dot-free', tag:'Spacious · 120 Cap', vibes:'all group', title:'Auditorium A2.01 — Open for groups', desc:'Wide open for presentation rehearsals or project syncs.' }},
      {{ id:'Lab 1101/1103', loc:'Gedung Lama · F01', name:'Lab 1101/1103', meta:'Occupied · DDP 1 C', pct:88, color:'#FF453A', dot:'dot-full', tag:'Ends 17:00', vibes:'all', title:'Lab 1101/1103 — Lab session running', desc:'In use until 17:00 WIB. Check A3.06 for free desks.' }},
      {{ id:'Kantin', loc:'Public Zone', name:'Kantin Pacil', meta:'38% Available', pct:38, color:'#35C9E8', dot:'dot-free', tag:'Plenty of Seats', vibes:'all public group', title:'Kantin Pacil — Crowd clearing out (38%)', desc:'Afternoon dip! Fast queues and open tables everywhere.' }},
      {{ id:'Lounge', loc:'Public Zone', name:'Student Lounge', meta:'64% Moderate', pct:64, color:'#FF9F0A', dot:'dot-mod', tag:'Tables Opening', vibes:'all public', title:'Student Lounge — Easing to 64%', desc:'Several study groups packing up after afternoon classes.' }},
      {{ id:'A3.06', loc:'Gedung Baru · F03', name:'Room A3.06', meta:'Now Open! · Chill', pct:12, color:'#35C9E8', dot:'dot-free', tag:'Just Freed Up', vibes:'all focus group', title:'Room A3.06 — Newly available at 16:15!', desc:'DDP 1 finished—fresh cold room ready for lock-in study.' }},
      {{ id:'Lab A1.01', loc:'Gedung Baru · F01', name:'Lab A1.01', meta:'Ending Soon · 25m', pct:68, color:'#FF9F0A', dot:'dot-mod', tag:'Free at 16:40', vibes:'all lab', title:'Lab A1.01 — Wrapping up soon', desc:'Only 25 minutes left on the current lab block.' }}
    ],
    [
      {{ id:'A6.01', loc:'Gedung Baru · F06', name:'Room A6.01', meta:'Open · Evening', pct:10, color:'#35C9E8', dot:'dot-free', tag:'Quiet Floor 06', vibes:'all focus group', title:'Room A6.01 — Open for evening study', desc:'Classes finished for the day. Quietest time on Floor 06.' }},
      {{ id:'A2.51', loc:'Gedung Baru · F02', name:'Room A2.51', meta:'Open · Evening', pct:8, color:'#35C9E8', dot:'dot-free', tag:'Zero Noise', vibes:'all focus', title:'Room A2.51 — Open until building lock', desc:'Great for wrapping up coding labs before heading home.' }},
      {{ id:'A2.01', loc:'Gedung Baru · F02', name:'Audit A2.01', meta:'Open · Evening', pct:10, color:'#35C9E8', dot:'dot-free', tag:'Chill AC', vibes:'all group', title:'Auditorium A2.01 — Open', desc:'Empty auditorium ideal for team pitch deck practice.' }},
      {{ id:'Lab 1101/1103', loc:'Gedung Lama · F01', name:'Lab 1101/1103', meta:'Open · 46 PCs', pct:14, color:'#35C9E8', dot:'dot-free', tag:'Free Workstations', vibes:'all focus lab', title:'Lab 1101/1103 — Wide open', desc:'All lab classes done. Plenty of PCs available.' }},
      {{ id:'Kantin', loc:'Public Zone', name:'Kantin Pacil', meta:'22% Quiet', pct:22, color:'#35C9E8', dot:'dot-free', tag:'Closing Soon', vibes:'all public', title:'Kantin Pacil — Very quiet (22%)', desc:'Easy grab-and-go snacks before stalls start closing.' }},
      {{ id:'Lounge', loc:'Public Zone', name:'Student Lounge', meta:'45% Moderate', pct:45, color:'#FF9F0A', dot:'dot-mod', tag:'Chill Evening', vibes:'all public group', title:'Student Lounge — Relaxed evening (45%)', desc:'Comfortable seating and power outlets available again.' }},
      {{ id:'A3.06', loc:'Gedung Baru · F03', name:'Room A3.06', meta:'Open · Evening', pct:10, color:'#35C9E8', dot:'dot-free', tag:'Free Desks', vibes:'all focus', title:'Room A3.06 — Open for evening grind', desc:'Empty classroom with strong Wi-Fi signal.' }},
      {{ id:'Lab A1.01', loc:'Gedung Baru · F01', name:'Lab A1.01', meta:'Open · Evening', pct:12, color:'#35C9E8', dot:'dot-free', tag:'Free PCs', vibes:'all focus lab', title:'Lab A1.01 — Open now', desc:'Lab sessions completed for the day.' }}
    ]
  ];

  const FLOORS = [
    {{ code:'F06', building:'Gedung Baru · Floor 6', pill:'1 Open', cls:'fp-free', title:'Floor 06 — High-Focus Zone', desc:'Quietest upper floor in Gedung Baru with reliable AC and wall power outlets.', rooms:[['Room A6.01', 'Free for 1h 45m', 'fp-free']] }},
    {{ code:'F03', building:'Gedung Baru · Floor 3', pill:'Class Active', cls:'fp-full', title:'Floor 03 — Lecture Corridor', desc:'Active undergraduate lecture block. Rooms typically free up right after 15:40 WIB.', rooms:[['Room A3.06', 'Busy · DDP 1 (Ends 15:40)', 'fp-full']] }},
    {{ code:'F02', building:'Gedung Baru · Floor 2', pill:'2 Open', cls:'fp-free', title:'Floor 02 — Study & Auditorium Hub', desc:'Best floor right now with both a quiet classroom and the main auditorium open.', rooms:[['Room A2.51', 'Free for 2h 10m', 'fp-free'], ['Auditorium A2.01', 'Open all afternoon', 'fp-free']] }},
    {{ code:'F01', building:'Gedung Baru · Floor 1', pill:'Peak Crowd', cls:'fp-full', title:'Floor 01 — Lab & Student Lounge', desc:'High foot traffic right now. Lab A1.01 wraps at 16:40 and Student Lounge is near full.', rooms:[['Lab A1.01', 'Occupied · Ends 16:40', 'fp-full'], ['Student Lounge', '{lounge_occ}% Density', 'fp-full']] }},
    {{ code:'OLD', building:'Gedung Lama · Ground & F1', pill:'Lab Open', cls:'fp-mod', title:'Gedung Lama — PC Labs & Kantin', desc:'Easy combo: grab a quick bite at Kantin Pacil, then walk upstairs to Lab 1101/1103.', rooms:[['Lab 1101/1103', '46 PCs · Free 1h 15m', 'fp-free'], ['Kantin Pacil', '{kantin_occ}% Moderate', 'fp-mod']] }}
  ];

  const TOUR_CONTENT = [
    {{
      kicker: '01 / AUTOMATIC TIMETABLE ENGINE',
      title: 'Zero guesswork on empty classrooms.',
      body: 'SpaceChill reads Fasilkom UI class schedules so you immediately know which rooms in Gedung Baru & Gedung Lama are empty—and exactly when the next lecture starts.',
      visual: `<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;"><span style="font-weight:700;color:#FFFFFF;">Room A6.01 · Floor 06</span><span class="fs-pill fp-free">● AVAILABLE</span></div>
               <div style="font-size:12px;color:#5CE1FF;margin-bottom:8px;">Free for 1h 45m · Next class Calculus 1 G at 16:00</div>
               <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:6px;font-family:'SF Mono',monospace;font-size:10.5px;">
                 <div style="background:rgba(255,69,58,0.14);border:1px solid rgba(255,69,58,0.3);padding:6px;border-radius:8px;text-align:center;color:#FF7B89;">10:00 Busy</div>
                 <div style="background:rgba(53,201,232,0.16);border:1px solid rgba(53,201,232,0.45);padding:6px;border-radius:8px;text-align:center;color:#5CE1FF;font-weight:700;">NOW Open</div>
                 <div style="background:rgba(255,69,58,0.14);border:1px solid rgba(255,69,58,0.3);padding:6px;border-radius:8px;text-align:center;color:#FF7B89;">16:00 Class</div>
               </div>`,
      tip: 'Try the Directory tab above to search, filter, and pin your favorite rooms.'
    }},
    {{
      kicker: '02 / COMMUNITY CROWDSOURCING',
      title: 'Real student pings for real vibes.',
      body: 'Schedules do not tell you if Kantin queues are long or if power outlets are full. Anyone on campus can publish a 2-second crowd report with vibe tags and undo mistakes instantly.',
      visual: `<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;"><span style="font-weight:700;color:#FFFFFF;">Kantin Pacil</span><span class="fs-pill fp-mod">● {kantin_occ}% MODERATE</span></div>
               <div style="width:100%;height:7px;background:rgba(255,255,255,0.08);border-radius:999px;overflow:hidden;margin-bottom:10px;"><div style="width:{kantin_occ}%;height:100%;background:#FF9F0A;border-radius:999px;"></div></div>
               <div style="display:flex;gap:6px;flex-wrap:wrap;font-size:11px;">
                 <span style="background:rgba(40,86,166,0.3);border:1px solid rgba(53,201,232,0.35);color:#BAE6FD;padding:3px 9px;border-radius:999px;">Short Queue</span>
                 <span style="background:rgba(40,86,166,0.3);border:1px solid rgba(53,201,232,0.35);color:#BAE6FD;padding:3px 9px;border-radius:999px;">Open Tables</span>
                 <span style="background:rgba(48,209,88,0.14);border:1px solid rgba(48,209,88,0.35);color:#4ADE80;padding:3px 9px;border-radius:999px;">Updated 2m ago</span>
               </div>`,
      tip: 'Open Public Areas above to view hourly trends and test the Report popup.'
    }},
    {{
      kicker: '03 / YOLOv8 AI VISION MODULE',
      title: 'Automated crowd counting via camera.',
      body: 'Our AI Vision module analyzes campus snapshots or feeds using YOLOv8 person detection, counting subjects automatically and syncing crowd density straight to Kantin & Lounge.',
      visual: `<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;"><span style="font-family:'SF Mono',monospace;font-size:11px;color:#5CE1FF;">CAM_01 · KANTIN_PACIL</span><span class="fs-pill fp-free">YOLOv8 READY</span></div>
               <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;text-align:center;">
                 <div style="background:rgba(6,9,16,0.7);border:1px solid rgba(53,201,232,0.3);border-radius:10px;padding:8px;"><div style="font-size:10px;color:#8E98A8;">DETECTED</div><div style="font-size:20px;font-weight:700;color:#5CE1FF;">16</div></div>
                 <div style="background:rgba(6,9,16,0.7);border:1px solid rgba(255,159,10,0.35);border-radius:10px;padding:8px;"><div style="font-size:10px;color:#8E98A8;">STATUS</div><div style="font-size:14px;font-weight:700;color:#FFB340;margin-top:4px;">Moderate</div></div>
                 <div style="background:rgba(6,9,16,0.7);border:1px solid rgba(255,255,255,0.1);border-radius:10px;padding:8px;"><div style="font-size:10px;color:#8E98A8;">ENGINE</div><div style="font-size:12px;font-weight:700;color:#FFFFFF;margin-top:5px;">OpenCV</div></div>
               </div>`,
      tip: 'Check the AI Vision tab above and click Preview HUD Simulation.'
    }}
  ];

  let curSlot = 2;
  let curVibe = 'all';
  let curSelectedId = 'A6.01';
  let curFloorIdx = 2;
  const checkIns = {{}};

  function showToast(msg) {{
    const t = document.getElementById('deckToast');
    document.getElementById('deckToastMsg').textContent = msg;
    t.classList.add('show');
    clearTimeout(window._dt);
    window._dt = setTimeout(() => t.classList.remove('show'), 2200);
  }}

  function addRipple(el, ev) {{
    if (!ev) return;
    const rect = el.getBoundingClientRect();
    const size = Math.max(rect.width, rect.height);
    const r = document.createElement('span');
    r.className = 'ripple';
    r.style.width = r.style.height = size + 'px';
    r.style.left = (ev.clientX - rect.left - size / 2) + 'px';
    r.style.top = (ev.clientY - rect.top - size / 2) + 'px';
    el.appendChild(r);
    setTimeout(() => r.remove(), 560);
  }}

  function bounceChilly() {{
    const av = document.getElementById('chillyAvatar');
    av.classList.remove('chilly-bounce');
    void av.offsetWidth;
    av.classList.add('chilly-bounce');
  }}

  function switchMode(mode, btn) {{
    document.querySelectorAll('.mode-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    document.querySelectorAll('.view-panel').forEach(p => p.classList.remove('active'));
    document.getElementById('panel-' + mode).classList.add('active');
    bounceChilly();
  }}

  function renderGrid() {{
    const grid = document.getElementById('spotGrid');
    const items = TIMELINE[curSlot];
    const openCount = items.filter(x => x.dot === 'dot-free').length;
    document.getElementById('openCounter').textContent = openCount + ' OPEN SPOTS';
    grid.innerHTML = '';

    items.forEach(item => {{
      const btn = document.createElement('button');
      const isDimmed = !item.vibes.split(' ').includes(curVibe);
      const extraPings = checkIns[item.id] || 0;
      const shownPct = Math.min(100, item.pct + extraPings * 3);
      btn.className = 'spot-tile' + (item.id === curSelectedId ? ' selected' : '') + (isDimmed ? ' dimmed' : '');
      btn.innerHTML = `
        <div class="st-top"><span class="st-loc">${{item.loc}}</span><span class="st-dot ${{item.dot}}"></span></div>
        <div class="st-name">${{item.name}}</div>
        <div class="st-meta">${{item.meta}}${{extraPings > 0 ? ' · +' + extraPings + ' here' : ''}}</div>
        <div class="mini-meter"><div class="mini-fill" style="width:${{shownPct}}%; background:${{item.color}};"></div></div>
        <span class="st-tag">${{item.tag}}</span>
      `;
      btn.onmousemove = (ev) => {{
        const rect = btn.getBoundingClientRect();
        const x = ev.clientX - rect.left;
        const y = ev.clientY - rect.top;
        const rx = ((y / rect.height) - 0.5) * -9;
        const ry = ((x / rect.width) - 0.5) * 9;
        btn.style.setProperty('--mx', x + 'px');
        btn.style.setProperty('--my', y + 'px');
        btn.style.transform = `translateY(-4px) rotateX(${{rx}}deg) rotateY(${{ry}}deg) scale(1.02)`;
      }};
      btn.onmouseleave = () => {{ btn.style.transform = ''; }};
      btn.onclick = (ev) => {{
        curSelectedId = item.id;
        renderGrid();
        addRipple(btn, ev);
        updateInsight(item);
      }};
      grid.appendChild(btn);
    }});

    const activeItem = items.find(x => x.id === curSelectedId) || items[0];
    updateInsight(activeItem);
  }}

  function updateInsight(item) {{
    const extra = checkIns[item.id] || 0;
    document.getElementById('insightTitle').textContent = item.title + (extra > 0 ? ` (${{extra}} checked in)` : '');
    document.getElementById('insightDesc').textContent = item.desc;
    document.getElementById('checkinBtn').textContent = `✦ Check-In · ${{item.id}}`;
    bounceChilly();
  }}

  function onSlideTime(val) {{
    curSlot = parseInt(val, 10);
    document.getElementById('scrubClock').textContent = TIME_LABELS[curSlot];
    renderGrid();
  }}

  function filterVibe(vibe, btn, ev) {{
    addRipple(btn, ev);
    curVibe = vibe;
    document.querySelectorAll('.vibe-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    renderGrid();
  }}

  function checkInSpot(ev) {{
    addRipple(ev.currentTarget, ev);
    checkIns[curSelectedId] = (checkIns[curSelectedId] || 0) + 1;
    renderGrid();
    showToast(`Checked in at ${{curSelectedId}} · Count updated`);
  }}

  let pickCounter = 0;
  function pickBestSpot(ev) {{
    addRipple(ev.currentTarget, ev);
    switchMode('pulse', document.querySelectorAll('.mode-btn')[0]);
    const openOnes = TIMELINE[curSlot].filter(x => x.dot === 'dot-free');
    if (openOnes.length === 0) return;
    const chosen = openOnes[pickCounter % openOnes.length];
    pickCounter++;
    curVibe = 'all';
    curSelectedId = chosen.id;
    document.querySelectorAll('.vibe-btn').forEach((b, i) => b.classList.toggle('active', i === 0));
    renderGrid();
    showToast(`Chilly picked ${{chosen.name}} for you`);
  }}

  function renderFloors() {{
    const stack = document.getElementById('floorStack');
    stack.innerHTML = '';
    FLOORS.forEach((f, idx) => {{
      const b = document.createElement('button');
      b.className = 'floor-slice' + (idx === curFloorIdx ? ' active' : '');
      b.innerHTML = `<div><span class="fs-code">${{f.code}}</span><span class="fs-name">${{f.building}}</span></div><span class="fs-pill ${{f.cls}}">${{f.pill}}</span>`;
      b.onclick = () => {{ curFloorIdx = idx; renderFloors(); bounceChilly(); }};
      stack.appendChild(b);
    }});

    const f = FLOORS[curFloorIdx];
    const rows = f.rooms.map(r => `<div class="fd-room-row"><span style="font-weight:600;color:#FFFFFF;">${{r[0]}}</span><span class="fs-pill ${{r[2]}}">${{r[1]}}</span></div>`).join('');
    document.getElementById('floorDetailCard').innerHTML = `
      <div>
        <div class="fd-kicker">FASILKOM FLOOR INSPECTOR · ${{f.code}}</div>
        <div class="fd-title">${{f.title}}</div>
        <div class="fd-desc">${{f.desc}}</div>
        ${{rows}}
      </div>
      <div style="font-size:11.5px;color:#8E98A8;border-top:1px solid rgba(255,255,255,0.08);padding-top:10px;">
        Tap any floor slice on the left to scan Gedung Baru & Gedung Lama availability.
      </div>
    `;
  }}

  function selectTour(idx, btn) {{
    if (btn) {{
      document.querySelectorAll('.tour-step-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
    }}
    const t = TOUR_CONTENT[idx];
    document.getElementById('tourStage').innerHTML = `
      <div>
        <div class="fd-kicker">${{t.kicker}}</div>
        <div class="fd-title" style="font-size:20px;">${{t.title}}</div>
        <div class="fd-desc" style="margin-bottom:4px;">${{t.body}}</div>
        <div class="tour-visual-box">${{t.visual}}</div>
      </div>
      <div style="font-size:12px;color:#5CE1FF;font-weight:600;">✦ ${{t.tip}}</div>
    `;
    bounceChilly();
  }}

  renderGrid();
  renderFloors();
  selectTour(0, null);
</script>
</body>
</html>
"""
    components.html(interactive_deck, height=588, scrolling=False)

    st.write("")
    k1, k2, k3 = st.columns(3)
    with k1:
        render_ring_kpi("Available", total_available, total_spaces, f"{cls_available} classrooms & labs open", "#35C9E8")
    with k2:
        render_ring_kpi("Moderate", total_moderate, total_spaces, "Public zones with open tables", "#FF9F0A")
    with k3:
        render_ring_kpi("Occupied / Full", total_occupied, total_spaces, f"{cls_occupied} active classes · {pub_full} full zone", "#FF453A")

# ================= PAGE 2: SPACE DIRECTORY =================
elif st.session_state.page == "DIRECTORY":
    st.markdown("""
<div class="page-eyebrow">Space Directory</div>
<h1 class="page-heading">Room Control Panel.</h1>
<div class="page-sub">Search with Spotlight, jump via quick tags, pin favorites to the top, or inspect live timelines.</div>
""", unsafe_allow_html=True)

    st.write("")

    radar_items = []
    for code, info in ruang_kelas.items():
        r_cls = "radar-free" if info["status"] == "AVAILABLE" else "radar-busy"
        star = "★ " if code in st.session_state.pinned_rooms else ""
        radar_items.append(f'<span class="radar-pill {r_cls}">{star}● {code} · {info["floor"].replace("FLOOR ", "F")}</span>')
    st.markdown(f"""
<div class="section-label" style="margin-bottom:0.45rem;">Floor Radar Overview</div>
<div class="radar-strip">{"".join(radar_items)}</div>
""", unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown("""
<div class="spotlight-top">
<span class="spotlight-label">
<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#35C9E8" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
<circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line>
</svg>
Spotlight Room Search
<span class="match-badge">LIVE FILTER</span>
</span>
</div>
""", unsafe_allow_html=True)

        sp1, sp2 = st.columns([1.45, 1.55])
        with sp1:
            query = st.text_input(
                "Spotlight Search",
                placeholder="Type room, floor, or course (A6.01, Lab, DDP 1)...",
                label_visibility="collapsed",
                key="spotlight_input"
            )
        with sp2:
            b_opts = ["All Spaces", "Gedung Baru", "Gedung Lama", "Labs Only"]
            if hasattr(st, "pills"):
                picked_zone = st.pills(
                    "Zone",
                    options=b_opts,
                    default="All Spaces",
                    selection_mode="single",
                    label_visibility="collapsed",
                    key="dir_zone_pills"
                )
                zone_filter = picked_zone if picked_zone is not None else "All Spaces"
            else:
                zone_filter = st.selectbox("Zone", b_opts, label_visibility="collapsed", key="dir_zone_sb")

        qj_cols = st.columns([0.85, 0.85, 0.85, 0.95, 0.95, 0.85, 2.2])
        with qj_cols[0]:
            st.button("✦ A6.01", key="qj_a601", on_click=set_search_query, args=("A6.01",))
        with qj_cols[1]:
            st.button("✦ Lab", key="qj_lab", on_click=set_search_query, args=("Lab",))
        with qj_cols[2]:
            st.button("✦ DDP 1", key="qj_ddp", on_click=set_search_query, args=("DDP 1",))
        with qj_cols[3]:
            st.button("✦ Floor 02", key="qj_f02", on_click=set_search_query, args=("FLOOR 02",))
        with qj_cols[4]:
            st.button("✦ Audit", key="qj_aud", on_click=set_search_query, args=("Auditorium",))
        with qj_cols[5]:
            if query.strip():
                st.button("✕ Clear", key="qj_clear", on_click=set_search_query, args=("",))

        t_col1, t_col2, _ = st.columns([1.15, 1.55, 2.0])
        with t_col1:
            only_avail = st.toggle("Available only", value=False)
        with t_col2:
            only_pinned = st.toggle("Pinned favorites only (★)", value=False)

    st.write("")

    filtered_items = []
    for code, info in ruang_kelas.items():
        q = query.lower().strip()
        if q and q not in code.lower() and q not in info["source"].lower() and q not in info["room_type"].lower() and q not in info["floor"].lower():
            continue
        if zone_filter == "Gedung Baru" and info["building"] != "GEDUNG BARU":
            continue
        if zone_filter == "Gedung Lama" and info["building"] != "GEDUNG LAMA":
            continue
        if zone_filter == "Labs Only" and "lab" not in info["room_type"].lower():
            continue
        if only_avail and info["status"] != "AVAILABLE":
            continue
        if only_pinned and code not in st.session_state.pinned_rooms:
            continue
        filtered_items.append((code, info))

    filtered_items.sort(key=lambda pair: (0 if pair[0] in st.session_state.pinned_rooms else 1, pair[0]))

    st.markdown(f'<div class="section-label" style="margin-bottom:0.8rem;">Showing {len(filtered_items)} of {len(ruang_kelas)} spaces · Pinned rooms appear first</div>', unsafe_allow_html=True)

    if not filtered_items:
        st.markdown("""
<div style="background:rgba(20,25,38,0.75); border:1px solid rgba(255,255,255,0.09); border-radius:20px; padding:2.2rem; text-align:center;">
<div class="dir-name">No matching spaces found</div>
<div class="dir-sub" style="margin-top:6px;">Tap ✕ Clear above or switch back to All Spaces.</div>
</div>
""", unsafe_allow_html=True)
    else:
        cols = st.columns(3)
        for idx, (code, info) in enumerate(filtered_items):
            is_pinned = code in st.session_state.pinned_rooms
            with cols[idx % 3]:
                with st.container(border=True):
                    tag_cls = "tag-available" if info["status"] == "AVAILABLE" else "tag-occupied"
                    pin_html = '<span class="pin-badge">★ Pinned</span>' if is_pinned else ""
                    type_badge = render_room_type_badge(info["room_type"])
                    fac_preview = "".join([f'<span class="mini-fac">{f}</span>' for f in info["facilities"][:2]])
                    st.markdown(f"""
<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.6rem;">
<span class="dir-sub" style="margin:0;">{info['building'].title()} · {info['floor'].title()}</span>
<span class="tag {tag_cls}">● {info['status'].title()}</span>
</div>
<div style="display:flex; align-items:center;">
<span class="dir-name" style="font-size:1.4rem;">{code}</span>{pin_html}
</div>
<div>{type_badge}</div>
<div style="font-size:0.82rem; font-weight:600; color:#5CE1FF; margin-bottom:0.35rem;">{info['free_until']}</div>
<div style="font-size:0.8rem; color:#8E98A8; margin-bottom:0.6rem; min-height:22px;">
{info['source']}
</div>
<div style="margin-bottom:0.85rem;">{fac_preview}</div>
""", unsafe_allow_html=True)

                    b1, b2, b3 = st.columns([1.35, 0.85, 0.48])
                    with b1:
                        btn_label = "Set Occupied" if info["status"] == "AVAILABLE" else "Set Available"
                        if st.button(btn_label, key=f"btn_room_{code}"):
                            prev_status = info["status"]
                            prev_source = info["source"]
                            new_status = "OCCUPIED" if prev_status == "AVAILABLE" else "AVAILABLE"
                            st.session_state.last_undo = {"code": code, "prev_status": prev_status, "prev_source": prev_source}
                            st.session_state.mock_rooms[code]["status"] = new_status
                            st.session_state.mock_rooms[code]["source"] = f"Reported {new_status.lower()} (Student Report)"
                            push_notif(
                                f"{code} · {new_status.title()}",
                                "Live status synced · Tap Undo top-right to revert",
                                tone="red" if new_status == "OCCUPIED" else "green",
                                icon="check"
                            )
                            st.rerun()
                    with b2:
                        if st.button("Details", key=f"det_room_{code}"):
                            open_room_dialog(code)
                    with b3:
                        star_icon = "★" if is_pinned else "☆"
                        if st.button(star_icon, key=f"pin_room_{code}"):
                            toggle_pin(code)
                            st.rerun()

# ================= PAGE 3: PUBLIC AREAS =================
elif st.session_state.page == "PUBLIC AREAS":
    st.markdown("""
<div class="page-eyebrow">Public Zones</div>
<h1 class="page-heading">Canteen & Lounge.</h1>
<div class="page-sub">Glanceable live crowd status, hourly trends, and recent student pings—tap Report when you're there.</div>
""", unsafe_allow_html=True)

    st.write("")
    p_cols = st.columns(2, gap="large")

    color_map = {
        "AVAILABLE": ("tag-available", "#35C9E8"),
        "MODERATE": ("tag-moderate", "#FF9F0A"),
        "FULL": ("tag-occupied", "#FF453A"),
    }

    for idx, (name, info) in enumerate(area_umum.items()):
        with p_cols[idx]:
            with st.container(border=True):
                t_cls, bar_color = color_map[info["status"]]
                tags_html = "".join([f'<span class="vibe-chip">{t}</span>' for t in info["vibe_tags"]])

                bars_html = ""
                for hr, pct in info["hourly"]:
                    is_now = (hr == info["now_slot"])
                    b_col = bar_color if is_now else "rgba(142, 152, 168, 0.28)"
                    b_glow = f"box-shadow: 0 0 14px {bar_color}66;" if is_now else ""
                    lbl_cls = "pop-lbl-now" if is_now else "pop-lbl"
                    lbl_txt = "Now" if is_now else hr
                    bars_html += f'<div class="pop-col"><div class="pop-bar" style="height:{max(14, int(pct * 0.58))}px; background:{b_col}; {b_glow}"></div><span class="{lbl_cls}">{lbl_txt}</span></div>'

                pings_html = "".join([
                    f'<div class="feed-item"><span class="feed-time">{t}</span><span class="feed-msg">{msg}</span></div>'
                    for t, msg in info["pings"]
                ])

                st.markdown(f"""
<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.35rem;">
<span class="dir-sub" style="margin:0;">{info['category']}</span>
<span class="tag {t_cls}">● {info['status'].title()}</span>
</div>
<div class="occ-hero">
<div class="dir-name" style="font-size:1.55rem;">{name.title()}</div>
<div class="occ-big">{info['occupancy']}%</div>
</div>
<div class="occ-track">
<div class="occ-fill" style="width:{info['occupancy']}%; background:{bar_color};"></div>
</div>
<div style="font-size:0.9rem; color:#F5F7FA; line-height:1.45; margin-bottom:0.75rem;">{info['note']}</div>
<div style="margin-bottom:0.35rem;">{tags_html}</div>

<div class="pop-panel">
<div class="pop-header">
<span class="pop-title">Popular Times · Typical Fasilkom Day</span>
<span class="pop-sub">Updated {info['updated']}</span>
</div>
<div class="pop-bars">{bars_html}</div>
</div>

<div class="feed-box">
<div class="feed-title"><span style="color:#30D158;">●</span> Recent Student Pings</div>
{pings_html}
</div>
""", unsafe_allow_html=True)

                if st.button(f"Report Live Condition · {name.title()}", key=f"btn_open_pub_{name}"):
                    open_public_report_dialog(name)

# ================= PAGE 4: AI VISION =================
elif st.session_state.page == "AI VISION":
    st.markdown("""
<div class="page-eyebrow">Computer Vision</div>
<h1 class="page-heading">AI Vision Monitoring.</h1>
<div class="page-sub">Switch target camera zone below, run the live HUD simulation, or preview an uploaded snapshot.</div>
""", unsafe_allow_html=True)

    st.write("")

    ctrl1, ctrl2 = st.columns([1.55, 1.25], gap="large")
    with ctrl1:
        st.markdown('<div class="section-label" style="margin-bottom:0.45rem;">Target Camera Zone</div>', unsafe_allow_html=True)
        zc1, zc2 = st.columns(2)
        k_occ = area_umum["KANTIN PACIL"]["occupancy"]
        l_occ = area_umum["STUDENT LOUNGE"]["occupancy"]
        with zc1:
            st.button(f"◉ Kantin Pacil · {k_occ}%", key="zone_kantin", on_click=set_ai_target, args=("KANTIN PACIL",))
        with zc2:
            st.button(f"◉ Student Lounge · {l_occ}%", key="zone_lounge", on_click=set_ai_target, args=("STUDENT LOUNGE",))
    with ctrl2:
        conf_threshold = st.slider("Detection Confidence Threshold", min_value=0.15, max_value=0.75, value=0.25, step=0.05)

    target_area = st.session_state.ai_target_area

    uploaded = st.file_uploader(
        "Optional: Upload Surveillance Snapshot (.jpg, .png) or Video (.mp4)",
        type=["jpg", "jpeg", "png", "mp4"]
    )

    # [INTEGRASI TIM]: Hubungkan file upload ini ke vision.py saat integrasi
    if uploaded is None:
        hud_sim_html = f"""
<!DOCTYPE html>
<html>
<head>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    background: transparent;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "SF Pro Display", "Helvetica Neue", Arial, sans-serif;
    color: #F5F7FA;
    -webkit-font-smoothing: antialiased;
    overflow: hidden;
  }}
  .ai-grid {{
    display: grid; grid-template-columns: 2.05fr 1fr; gap: 16px; width: 100%;
  }}
  @media (max-width: 780px) {{ .ai-grid {{ grid-template-columns: 1fr; }} }}
  .viewport {{
    position: relative; height: 360px; border-radius: 22px; overflow: hidden;
    background:
      radial-gradient(circle at 50% 45%, rgba(40, 86, 166, 0.22) 0%, rgba(8, 12, 21, 0.96) 72%),
      linear-gradient(rgba(53, 201, 232, 0.06) 1px, transparent 1px),
      linear-gradient(90deg, rgba(53, 201, 232, 0.06) 1px, transparent 1px);
    background-size: 100% 100%, 28px 28px, 28px 28px;
    border: 1px solid rgba(53, 201, 232, 0.35);
    padding: 16px 18px; display: flex; flex-direction: column; justify-content: space-between;
  }}
  .vp-top, .vp-bot {{
    position: relative; z-index: 5; display: flex; justify-content: space-between; align-items: center;
    font-size: 12px; font-weight: 600;
  }}
  .mono {{ font-family: "SF Mono", ui-monospace, Menlo, monospace; font-variant-numeric: tabular-nums; }}
  .cyan {{ color: #5CE1FF; }}
  .steel {{ color: #8E98A8; }}

  .scan-line {{
    position: absolute; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, transparent, #35C9E8, transparent);
    box-shadow: 0 0 14px #35C9E8; top: 0; opacity: 0; z-index: 3;
  }}
  .viewport.running .scan-line {{ opacity: 0.9; animation: hudSweep 2.4s linear infinite; }}
  @keyframes hudSweep {{ 0% {{ top: 8%; }} 100% {{ top: 92%; }} }}

  .bbox-layer {{ position: absolute; inset: 44px 20px 44px 20px; z-index: 4; pointer-events: none; }}
  .bbox {{
    position: absolute; border: 1.5px solid #35C9E8; border-radius: 6px;
    background: rgba(53, 201, 232, 0.08); box-shadow: 0 0 12px rgba(53, 201, 232, 0.25);
    opacity: 0; transform: scale(0.85); transition: all 0.35s cubic-bezier(0.34, 1.56, 0.64, 1);
  }}
  .bbox.show {{ opacity: 1; transform: scale(1); }}
  .bbox-lbl {{
    position: absolute; top: -17px; left: -1px; background: #060910;
    border: 1px solid rgba(53, 201, 232, 0.6); color: #5CE1FF;
    font-family: "SF Mono", ui-monospace, monospace; font-size: 9px;
    padding: 1px 5px; border-radius: 4px; white-space: nowrap;
  }}

  .center-cta {{
    position: relative; z-index: 6; text-align: center;
    background: rgba(10, 14, 24, 0.8); backdrop-filter: blur(14px);
    border: 1px dashed rgba(53, 201, 232, 0.45); border-radius: 18px;
    padding: 18px 22px; max-width: 380px; margin: auto; transition: opacity 0.25s ease;
  }}
  .viewport.running .center-cta {{ opacity: 0; pointer-events: none; }}

  .sim-btn {{
    background: linear-gradient(180deg, #2F7CF6 0%, #1F57C3 100%);
    color: #FFFFFF; border: 1px solid rgba(125, 211, 252, 0.5); border-radius: 999px;
    padding: 9px 18px; font-family: inherit; font-size: 13px; font-weight: 600; cursor: pointer;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.35), 0 8px 20px rgba(31, 87, 195, 0.45);
    transition: transform 0.28s cubic-bezier(0.34, 1.56, 0.64, 1), filter 0.2s ease;
  }}
  .sim-btn:hover {{ transform: translateY(-2px) scale(1.03); filter: brightness(1.08); }}
  .sim-btn:active {{ transform: scale(0.93); }}

  .stop-btn {{
    display: none; background: rgba(255, 69, 58, 0.16);
    border: 1px solid rgba(255, 69, 58, 0.45); color: #FF6B81;
    border-radius: 999px; padding: 4px 12px; font-size: 11px; font-weight: 600; cursor: pointer;
  }}
  .viewport.running .stop-btn {{ display: inline-block; }}

  .telemetry {{
    background: rgba(20, 25, 38, 0.85); border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 22px; padding: 18px 20px; display: flex; flex-direction: column;
    justify-content: space-between; height: 360px;
  }}
  .t-hdr {{ font-size: 12px; font-weight: 600; color: #8E98A8; margin-bottom: 12px; }}
  .t-big {{ font-size: 46px; font-weight: 700; letter-spacing: -0.04em; line-height: 1; color: #5CE1FF; margin-top: 4px; }}
  .t-pill {{
    display: inline-block; margin-top: 6px; padding: 4px 12px; border-radius: 999px;
    font-size: 12px; font-weight: 600; background: rgba(255, 255, 255, 0.07); color: #D5DCE6;
  }}
  .t-pill.mod {{
    background: rgba(255, 159, 10, 0.16); border: 1px solid rgba(255, 159, 10, 0.4); color: #FFB340;
  }}
  .t-meta {{ border-top: 1px solid rgba(255, 255, 255, 0.08); padding-top: 12px; font-size: 12px; color: #8E98A8; line-height: 1.75; }}
</style>
</head>
<body>
<div class="ai-grid">
  <div class="viewport" id="vp">
    <div class="scan-line"></div>
    <div class="vp-top">
      <span class="mono cyan">CAM_01 · {target_area.title()}</span>
      <div>
        <span id="hudState" class="steel" style="margin-right:8px;">Standby</span>
        <button class="stop-btn" onclick="stopSim()">Stop Demo</button>
      </div>
    </div>

    <div class="bbox-layer" id="bboxLayer"></div>

    <div class="center-cta">
      <div style="font-size:14px; font-weight:600; color:#FFFFFF; margin-bottom:6px;">UI HUD Preview Mode</div>
      <div style="font-size:12.5px; color:#8E98A8; margin-bottom:14px; line-height:1.45;">
        Test the live YOLOv8 bounding-box interface while the backend vision module is being developed.
      </div>
      <button class="sim-btn" onclick="startSim()">▶ Preview HUD Simulation</button>
    </div>

    <div class="vp-bot steel">
      <span>Model: YOLOv8 (UI Demo)</span>
      <span>Filter: Person</span>
      <span class="mono">Conf: {int(conf_threshold * 100)}%</span>
    </div>
  </div>

  <div class="telemetry">
    <div>
      <div class="t-hdr">Inference Telemetry</div>
      <div style="font-size:12px; color:#8E98A8;">Detected Subjects</div>
      <div class="t-big mono" id="detCount">--</div>

      <div style="margin-top:16px; font-size:12px; color:#8E98A8;">Computed Status</div>
      <div class="t-pill" id="detStatus">Standby</div>

      <div style="margin-top:16px; display:flex; justify-content:space-between; font-size:12px; color:#8E98A8;">
        <span>Est. Occupancy</span>
        <span class="mono" style="color:#FFFFFF; font-weight:600;" id="detOcc">--</span>
      </div>
    </div>

    <div class="t-meta">
      Below 10 people → Available<br>
      10–25 people → Moderate<br>
      Above 25 people → Full<br>
      Engine: Ultralytics + OpenCV
    </div>
  </div>
</div>

<script>
  const DEMO_BOXES = [
    {{ l:8,  t:18, w:11, h:34, c:94 }}, {{ l:23, t:22, w:10, h:32, c:91 }},
    {{ l:38, t:14, w:11, h:35, c:88 }}, {{ l:54, t:20, w:10, h:31, c:93 }},
    {{ l:70, t:16, w:12, h:36, c:89 }}, {{ l:84, t:24, w:10, h:30, c:86 }},
    {{ l:14, t:56, w:11, h:34, c:92 }}, {{ l:31, t:52, w:12, h:36, c:95 }},
    {{ l:49, t:55, w:10, h:33, c:87 }}, {{ l:64, t:58, w:11, h:32, c:90 }},
    {{ l:79, t:54, w:11, h:35, c:84 }}
  ];

  let simTimer = null;

  function startSim() {{
    const vp = document.getElementById('vp');
    const layer = document.getElementById('bboxLayer');
    const countEl = document.getElementById('detCount');
    const statusEl = document.getElementById('detStatus');
    const occEl = document.getElementById('detOcc');
    const hudState = document.getElementById('hudState');

    vp.classList.add('running');
    hudState.textContent = 'LIVE HUD DEMO';
    hudState.className = 'mono cyan';
    layer.innerHTML = '';

    let step = 0;
    clearInterval(simTimer);
    simTimer = setInterval(() => {{
      if (step < DEMO_BOXES.length) {{
        const b = DEMO_BOXES[step];
        const el = document.createElement('div');
        el.className = 'bbox';
        el.style.left = b.l + '%';
        el.style.top = b.t + '%';
        el.style.width = b.w + '%';
        el.style.height = b.h + '%';
        el.innerHTML = `<span class="bbox-lbl">PERSON ${{b.c}}%</span>`;
        layer.appendChild(el);
        requestAnimationFrame(() => el.classList.add('show'));

        const shownCount = step + 5;
        countEl.textContent = String(shownCount).padStart(2, '0');
        occEl.textContent = Math.min(100, Math.round((shownCount / 30) * 100)) + '%';
        if (shownCount >= 10) {{
          statusEl.textContent = '● Moderate';
          statusEl.className = 't-pill mod';
        }} else {{
          statusEl.textContent = '● Available';
        }}
        step++;
      }} else {{
        clearInterval(simTimer);
      }}
    }}, 220);
  }}

  function stopSim() {{
    clearInterval(simTimer);
    document.getElementById('vp').classList.remove('running');
    document.getElementById('bboxLayer').innerHTML = '';
    document.getElementById('detCount').textContent = '--';
    document.getElementById('detOcc').textContent = '--';
    const st = document.getElementById('detStatus');
    st.textContent = 'Standby';
    st.className = 't-pill';
    const hs = document.getElementById('hudState');
    hs.textContent = 'Standby';
    hs.className = 'steel';
  }}
</script>
</body>
</html>
"""
        components.html(hud_sim_html, height=380, scrolling=False)
    else:
        v_left, v_right = st.columns([2.05, 1])
        with v_left:
            with st.container(border=True):
                st.markdown(f"""
<div style="display:flex; justify-content:space-between; font-size:0.78rem; font-weight:600; color:#5CE1FF; margin-bottom:0.75rem;">
<span class="mono-code">CAM_01 · {target_area.title()}</span>
<span>Uploaded Media Preview</span>
</div>
""", unsafe_allow_html=True)
                if uploaded.name.lower().endswith(".mp4"):
                    st.video(uploaded)
                else:
                    st.image(uploaded, use_container_width=True)
        with v_right:
            with st.container(border=True):
                st.markdown("""
<div class="section-label" style="margin-bottom:1rem;">Inference Telemetry</div>
<div style="margin-bottom:1.1rem;">
<div class="dir-sub">Detected Subjects</div>
<div style="font-family:var(--sf-display); font-size:2.65rem; font-weight:700; color:#5CE1FF; line-height:1.1;">--</div>
</div>
<div style="margin-bottom:1.1rem;">
<div class="dir-sub">Computed Status</div>
<div style="font-family:var(--sf-display); font-size:1.3rem; font-weight:600; color:#FFFFFF; margin-top:4px;">Ready for vision.py</div>
</div>
""", unsafe_allow_html=True)

# ================= 8. FOOTER =================
st.markdown("""
<div class="sys-footer">
<span>SpaceChill · Fasilkom UI Campus Companion</span>
<span>Group 15 · Programming Foundations 1 (DDP1)</span>
</div>
""", unsafe_allow_html=True)