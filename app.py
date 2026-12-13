import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import CoolProp.CoolProp as CP

st.set_page_config(page_title="Thermal Calculator", layout="wide")
REPO = "https://github.com/sh-mau/thermal-calculator"
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
.stApp, .stApp p, .stApp label, .stApp button, .stApp li {font-family:'Inter',sans-serif;}
.stApp {background:radial-gradient(1100px 480px at 85% -8%, rgba(242,140,40,.11), transparent 60%), #0E1013;}
header[data-testid="stHeader"] {background:transparent;}
.block-container {max-width:74rem;padding-top:2.4rem;}
[data-testid="stSidebar"] {background:#101318;border-right:1px solid #1F242C;}
.logo {display:flex;align-items:center;gap:.7rem;margin:.2rem 0 1.4rem;}
.logo svg {width:38px;height:38px;stroke:#F28C28;fill:none;stroke-width:1.6;}
.logo b {display:block;color:#fff;font-size:1.05rem;} .logo small {color:#9AA1AC;font-size:.72rem;}
[data-testid="stSidebar"] [role="radiogroup"] {gap:.2rem;}
[data-testid="stSidebar"] [role="radiogroup"] label {padding:.62rem .9rem;border-radius:10px;width:100%;cursor:pointer;color:#D5D8DD;}
[data-testid="stSidebar"] [role="radiogroup"] label > div > div:first-child {display:none;}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {background:#171B21;}
[data-testid="stSidebar"] [role="radiogroup"] label[data-selected="true"] {background:linear-gradient(90deg,rgba(242,140,40,.34),rgba(242,140,40,.06));box-shadow:inset 3px 0 0 #F28C28;color:#fff;font-weight:600;}
[data-testid="stSidebar"] [role="radiogroup"] label > div {width:100%;}
.skyline {margin-top:2.5rem;opacity:.8;}
.eyebrow {letter-spacing:.2em;font-size:.78rem;color:#F28C28;font-weight:600;text-transform:uppercase;}
.hero-wrap {position:relative;overflow:hidden;border-radius:18px;padding:2.2rem 2.4rem 1.7rem;border:1px solid #232831;background:linear-gradient(110deg,#12151A 0%,#12151A 45%,#1A1510 100%);margin-bottom:1.2rem;}
.hero-art {position:absolute;right:-70px;top:-70px;width:520px;height:520px;opacity:.6;}
.hero-wrap > *:not(.hero-art):not(.gh) {position:relative;z-index:1;}
.gh {position:absolute;top:16px;right:20px;z-index:2;color:#D5D8DD;font-size:.8rem;text-decoration:none;border:1px solid #2A2F38;border-radius:999px;padding:.25rem .8rem;background:rgba(14,16,19,.6);}
.hero-title {font-size:3.3rem;font-weight:700;margin:.4rem 0 .5rem;line-height:1.05;color:#fff;letter-spacing:-.02em;}
.hero-title span {background:linear-gradient(90deg,#FFB05A,#F2701C);-webkit-background-clip:text;-webkit-text-fill-color:transparent;}
.hero-sub {max-width:36rem;color:#B6BBC4;font-size:1.05rem;}
.chips {display:flex;gap:1.8rem;margin-top:1.5rem;flex-wrap:wrap;color:#D5D8DD;font-size:.9rem;}
.chips span {display:flex;align-items:center;gap:.5rem;}
.chips svg {width:20px;height:20px;stroke:#F28C28;fill:none;stroke-width:1.6;}
[class*="st-key-card_"] {position:relative;overflow:hidden;background:linear-gradient(135deg,#1B1F27,#12151A);border:1px solid #2A2F38;border-radius:16px;padding:1.3rem 1.5rem;min-height:215px;}
.card-ic {display:flex;align-items:center;gap:.7rem;font-size:1.45rem;font-weight:600;color:#fff;margin-bottom:.5rem;}
.card-ic svg {width:34px;height:34px;stroke:#F28C28;fill:none;stroke-width:1.6;}
.card-tx {color:#B6BBC4;max-width:56%;font-size:.95rem;min-height:4.3rem;}
.card-art {position:absolute;right:18px;top:14px;width:38%;height:88%;}
.card-art svg {width:100%;height:100%;}
.stButton > button, .stLinkButton a {background:transparent;color:#F28C28;border:1.5px solid #F28C28;border-radius:999px;padding:.35rem 1.3rem;font-weight:600;}
.stButton > button:hover, .stLinkButton a:hover {background:#F28C28;color:#14171C;border-color:#F28C28;}
.stButton > button p {color:inherit;}
.mod-title {font-size:2.3rem;font-weight:700;color:#fff;margin:.2rem 0 .3rem;letter-spacing:-.02em;}
[data-testid="stMetric"] {background:linear-gradient(135deg,#1B1F27,#14171C);border:1px solid #2A2F38;border-radius:12px;padding:14px 18px;}
[data-testid="stMetricLabel"] p {color:#9AA1AC;text-transform:uppercase;font-size:.72rem;letter-spacing:.08em;}
[data-testid="stMetricValue"] {color:#fff;font-weight:600;}
[data-baseweb="input"], [data-baseweb="base-input"] {background:#12151A !important;}
[data-testid="stNumberInput"] button {background:#171B21;}
button[data-baseweb="tab"] {font-weight:600;}
.stApp h2, .stApp h3 {color:#fff;font-weight:600;}
</style>
""", unsafe_allow_html=True)


# ---------- Helper functions ----------
def calculate_enthalpy(p_bar, t_C):
    return CP.PropsSI("H", "P", p_bar * 1e5, "T", t_C + 273.15, "Water") / 1000


def hs_diagram(pressure_bar, temperature_K, fluid="Water"):
    P = pressure_bar * 1e5

    h_pt = CP.PropsSI("H", "P", P, "T", temperature_K, fluid) / 1000
    s_pt = CP.PropsSI("S", "P", P, "T", temperature_K, fluid) / 1000

    fig, ax = plt.subplots(figsize=(9, 7))
    fig.patch.set_facecolor("#12151A")
    ax.set_facecolor("#14171C")

    T_min = CP.PropsSI("Ttriple", fluid) + 1
    T_crit = CP.PropsSI("Tcrit", fluid)
    T_sat = np.linspace(T_min, T_crit - 0.01, 300)

    s_liq = [CP.PropsSI("S", "T", T, "Q", 0, fluid) / 1000 for T in T_sat]
    h_liq = [CP.PropsSI("H", "T", T, "Q", 0, fluid) / 1000 for T in T_sat]
    s_vap = [CP.PropsSI("S", "T", T, "Q", 1, fluid) / 1000 for T in T_sat]
    h_vap = [CP.PropsSI("H", "T", T, "Q", 1, fluid) / 1000 for T in T_sat]

    ax.plot(s_liq, h_liq, color="#F28C28", linewidth=2, label="Saturated liquid")
    ax.plot(s_vap, h_vap, color="#E6E6E6", linewidth=2, label="Saturated vapor")

    for p_bar in [0.1, 1, 10, 50, 100]:
        Pp = p_bar * 1e5
        T_s = CP.PropsSI("T", "P", Pp, "Q", 0, fluid)

        s_line, h_line = [], []

        for T in np.linspace(T_min, T_s - 0.01, 40):
            s_line.append(CP.PropsSI("S", "P", Pp, "T", T, fluid) / 1000)
            h_line.append(CP.PropsSI("H", "P", Pp, "T", T, fluid) / 1000)

        for q in np.linspace(0, 1, 20):
            s_line.append(CP.PropsSI("S", "P", Pp, "Q", q, fluid) / 1000)
            h_line.append(CP.PropsSI("H", "P", Pp, "Q", q, fluid) / 1000)

        for T in np.linspace(T_s + 0.01, 1100, 60):
            s_line.append(CP.PropsSI("S", "P", Pp, "T", T, fluid) / 1000)
            h_line.append(CP.PropsSI("H", "P", Pp, "T", T, fluid) / 1000)

        ax.plot(s_line, h_line, color="#5B6270", linewidth=0.8)
        ax.text(s_line[-1], h_line[-1], f"{p_bar} bar", fontsize=8, color="#B6BBC4")

    ax.plot(s_pt, h_pt, "o", color="#F28C28", markeredgecolor="#FFFFFF", markersize=10,
            label=f"State: {pressure_bar} bar, {temperature_K:.1f} K")
    ax.annotate(f"h={h_pt:.1f}\ns={s_pt:.3f}", (s_pt, h_pt),
                textcoords="offset points", xytext=(10, -25), color="#FFFFFF")

    ax.set_xlabel("Entropy s (kJ/kg·K)")
    ax.set_ylabel("Enthalpy h (kJ/kg)")
    ax.set_title("H-S (Mollier) diagram of Water", fontsize=13)
    ax.grid(True, alpha=0.3)
    leg = ax.legend()
    leg.get_frame().set_facecolor("#171B21")
    leg.get_frame().set_edgecolor("#2A2F38")
    for t in leg.get_texts():
        t.set_color("#D5D8DD")
    for sp in ax.spines.values():
        sp.set_color("#3A404B")
    ax.tick_params(colors="#B6BBC4")
    ax.xaxis.label.set_color("#D5D8DD")
    ax.yaxis.label.set_color("#D5D8DD")
    ax.title.set_color("#FFFFFF")
    fig.tight_layout()

    return fig, h_pt, s_pt


def steam_water_inputs(prefix):
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("High pressure")
        m_hp = st.number_input("HP mass flow (kg/s)", min_value=0.0, value=10.0, key=f"{prefix}_m_hp")
        p_hw = st.number_input("HP water pressure (bar)", value=100.0, key=f"{prefix}_p_hw")
        t_hw = st.number_input("HP water temp (°C)", value=100.0, key=f"{prefix}_t_hw")
        p_hs = st.number_input("HP steam pressure (bar)", value=100.0, key=f"{prefix}_p_hs")
        t_hs = st.number_input("HP steam temp (°C)", value=500.0, key=f"{prefix}_t_hs")
    with col2:
        st.subheader("Low pressure")
        m_lp = st.number_input("LP mass flow (kg/s)", min_value=0.0, value=5.0, key=f"{prefix}_m_lp")
        p_lw = st.number_input("LP water pressure (bar)", value=10.0, key=f"{prefix}_p_lw")
        t_lw = st.number_input("LP water temp (°C)", value=100.0, key=f"{prefix}_t_lw")
        p_ls = st.number_input("LP steam pressure (bar)", value=10.0, key=f"{prefix}_p_ls")
        t_ls = st.number_input("LP steam temp (°C)", value=250.0, key=f"{prefix}_t_ls")
    return m_hp, p_hw, t_hw, p_hs, t_hs, m_lp, p_lw, t_lw, p_ls, t_ls


def steam_water_power(m_hp, p_hw, t_hw, p_hs, t_hs, m_lp, p_lw, t_lw, p_ls, t_ls):
    if m_hp <= 0 or m_lp <= 0:
        raise ValueError("Mass flow rate must be positive!")

    h_hw = calculate_enthalpy(p_hw, t_hw)
    h_hs = calculate_enthalpy(p_hs, t_hs)
    h_lw = calculate_enthalpy(p_lw, t_lw)
    h_ls = calculate_enthalpy(p_ls, t_ls)

    if h_hs <= h_hw:
        raise ValueError("HP steam enthalpy must exceed water enthalpy.")
    if h_ls <= h_lw:
        raise ValueError("LP steam enthalpy must exceed water enthalpy.")

    q_hp = m_hp * (h_hs - h_hw)
    q_lp = m_lp * (h_ls - h_lw)
    return q_hp, q_lp


def gas_inputs(prefix):
    m_gas = st.number_input("Exhaust gas mass flow rate (kg/s)", min_value=0.0, value=100.0, key=f"{prefix}_m_gas")
    cp_gas = st.number_input("Specific heat capacity of gas (kJ/(kg·K))", min_value=0.0, value=1.1, key=f"{prefix}_cp_gas")
    t_in_gas = st.number_input("Gas inlet temperature (°C)", value=600.0, key=f"{prefix}_t_in_gas")
    t_out_gas = st.number_input("Gas outlet temperature (°C)", value=150.0, key=f"{prefix}_t_out_gas")
    return m_gas, cp_gas, t_in_gas, t_out_gas


def gas_power(m_gas, cp_gas, t_in_gas, t_out_gas):
    if m_gas <= 0 or cp_gas <= 0:
        raise ValueError("Mass flow and Cp must be positive!")
    if t_out_gas > t_in_gas:
        raise ValueError("Gas outlet temperature cannot exceed inlet temperature!")
    return cp_gas * m_gas * (t_in_gas - t_out_gas)


def lhv_from_composition(c):
    """Lower heating value (kJ/Nm3) from a gas composition in volume-% (dict).
    Coefficients are kJ/Nm3 per 1 vol-% of each component; N2 and CO2 are inert."""
    return (358 * c["CH4"] + 638 * c["C2H6"] + 861 * c["C3H8"]
            + 1185 * (c["iC4H10"] + c["nC4H10"])
            + 1463 * (c["iC5H12"] + c["nC5H12"])
            + 1735 * c["C6H14"])


# ---------- Main tabs ----------
import math

def turbine_svg(n=36, r0=22, r1=95, size=200, accent=True):
    c = size / 2
    lines = "".join(
        f'<line x1="{c + r0 * math.cos(2 * math.pi * k / n):.1f}" y1="{c + r0 * math.sin(2 * math.pi * k / n):.1f}" '
        f'x2="{c + r1 * math.cos(2 * math.pi * k / n + .35):.1f}" y2="{c + r1 * math.sin(2 * math.pi * k / n + .35):.1f}" '
        f'stroke="#8A929E" stroke-opacity=".55" stroke-width="1.4"/>' for k in range(n))
    rings = "".join(f'<circle cx="{c}" cy="{c}" r="{r}" fill="none" stroke="{"#F28C28" if i == 0 and accent else "#5B6270"}" stroke-opacity=".7"/>' for i, r in enumerate((r1 + 4, r1 - 18, r0 + 8)))
    return f'<svg viewBox="0 0 {size} {size}" xmlns="http://www.w3.org/2000/svg">{lines}{rings}<circle cx="{c}" cy="{c}" r="{r0 - 4}" fill="#1A1510" stroke="#F28C28"/></svg>'

IC = {
 "flame": '<svg viewBox="0 0 24 24"><path d="M12 2c1 4 5 6 5 11a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-4-1-6 1-10z"/></svg>',
 "drop": '<svg viewBox="0 0 24 24"><path d="M12 2S5 10 5 15a7 7 0 0 0 14 0C19 10 12 2 12 2z"/></svg>',
 "waves": '<svg viewBox="0 0 24 24"><path d="M5 4c-2 2 2 4 0 6s2 4 0 6M12 4c-2 2 2 4 0 6s2 4 0 6M19 4c-2 2 2 4 0 6s2 4 0 6"/></svg>',
 "gear": '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3.2"/><circle cx="12" cy="12" r="7.5" stroke-dasharray="3 2.2"/></svg>',
 "layers": '<svg viewBox="0 0 24 24"><path d="M12 3 3 8l9 5 9-5-9-5zM3 13l9 5 9-5"/></svg>',
 "calc": '<svg viewBox="0 0 24 24"><rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h2M12 12h2M8 16h2M12 16h2"/></svg>',
 "bars": '<svg viewBox="0 0 24 24"><path d="M5 20v-8M12 20V5M19 20V9"/></svg>',
 "db": '<svg viewBox="0 0 24 24"><ellipse cx="12" cy="6" rx="7" ry="3"/><path d="M5 6v12c0 1.7 3 3 7 3s7-1.3 7-3V6"/></svg>',
}
ART = {
 "heat": '<svg viewBox="0 0 100 120"><rect x="22" y="12" width="56" height="96" rx="4" fill="#20242C" stroke="#5B6270"/>' + "".join(f'<line x1="24" y1="{y}" x2="76" y2="{y}" stroke="#3A404B"/>' for y in range(24, 100, 8)) + '<rect x="14" y="26" width="72" height="4" rx="2" fill="#F28C28"/><rect x="14" y="88" width="72" height="4" rx="2" fill="#F28C28"/></svg>',
 "steam": '<svg viewBox="0 0 120 100"><g stroke="#3A404B">' + "".join(f'<line x1="{x}" y1="10" x2="{x}" y2="92"/>' for x in range(10, 120, 20)) + "".join(f'<line x1="6" y1="{y}" x2="116" y2="{y}"/>' for y in range(20, 95, 20)) + '</g><path d="M8 90Q60 -25 112 90" fill="none" stroke="#F28C28" stroke-width="2.2"/><path d="M20 78Q60 40 104 70" fill="none" stroke="#8A929E"/><text x="86" y="12" fill="#B6BBC4" font-size="10">H–S</text></svg>',
 "hrsg": '<svg viewBox="0 0 100 120"><rect x="8" y="58" width="62" height="52" rx="3" fill="#20242C" stroke="#5B6270"/><rect x="74" y="12" width="12" height="98" fill="#20242C" stroke="#5B6270"/>' + "".join(f'<line x1="10" y1="{y}" x2="68" y2="{y}" stroke="#3A404B"/>' for y in range(68, 108, 8)) + '<rect x="8" y="72" width="62" height="3" fill="#F28C28"/><rect x="8" y="92" width="62" height="3" fill="#F28C28"/><rect x="72" y="8" width="16" height="4" fill="#F28C28"/></svg>',
 "gt": turbine_svg(24, 12, 46, 100),
}
LOGO = '<div class="logo">' + IC["flame"] + '<div><b>Thermal Calculator</b><small>Engineering Calculation Toolkit</small></div></div>'
SKY = ('<div class="skyline"><svg viewBox="0 0 240 110" xmlns="http://www.w3.org/2000/svg" fill="none" stroke="#F28C28" stroke-opacity=".7">'
       '<rect x="150" y="6" width="10" height="70"/><rect x="146" y="2" width="18" height="5"/><rect x="20" y="62" width="110" height="44"/><rect x="40" y="46" width="56" height="16"/>'
       '<rect x="170" y="70" width="52" height="36"/><path d="M0 106H240M30 62v44M60 62v44M90 62v44M110 62v44"/></svg></div>')
PAGES = ["Home", "Heat Exchange", "Steam Properties", "HRSG / OTSG", "Gas Turbine", "About"]
if "nav" not in st.session_state:
    st.session_state["nav"] = "Home"


def go(name):
    st.session_state["nav"] = name


def page_header(title, sub):
    st.markdown(f'<div class="eyebrow">Module</div><div class="mod-title">{title}</div><p class="hero-sub">{sub}</p>', unsafe_allow_html=True)


with st.sidebar:
    st.markdown(LOGO, unsafe_allow_html=True)
    page = st.radio("Navigation", PAGES, key="nav", label_visibility="collapsed")
    st.divider()
    st.link_button("Feedback", REPO + "/issues")
    st.markdown(SKY, unsafe_allow_html=True)

if page == "Home":
    chips = "".join(f"<span>{IC[i]}{t}</span>" for i, t in (("layers", "Thermodynamics"), ("calc", "Performance"), ("bars", "Efficiency"), ("db", "Real-Fluid Properties")))
    st.markdown('<div class="hero-wrap"><div class="hero-art">' + turbine_svg(48, 30, 120, 260) + '</div>'
                f'<a class="gh" href="{REPO}" target="_blank">GitHub ↗</a><div class="eyebrow">Engineering calculation toolkit</div>'
                '<div class="hero-title">Thermal <span>Calculator</span></div>'
                '<p class="hero-sub">A practical engineering tool for thermal systems, HRSG/OTSG, steam properties and gas turbine performance.</p>'
                f'<div class="chips">{chips}</div></div>', unsafe_allow_html=True)
    CARDS = [
        ("heat", "Heat Exchange", "flame", "Calculate heat duty, temperature change and heat transfer for heating and cooling processes."),
        ("steam", "Steam Properties", "drop", "Get thermodynamic properties of water and steam and plot H–S (Mollier) diagrams with CoolProp."),
        ("hrsg", "HRSG / OTSG", "waves", "Perform heat balance and performance calculations for HRSG/OTSG, including steam generation and efficiency."),
        ("gt", "Gas Turbine", "gear", "Analyze gas turbine performance: electrical and compressor efficiency, Brayton cycle and fuel heating value."),
    ]
    for i in (0, 2):
        for col, (k, name, ic, desc) in zip(st.columns(2, gap="medium"), CARDS[i:i + 2]):
            with col:
                with st.container(key=f"card_{k}"):
                    st.markdown(f'<div class="card-ic">{IC[ic]}<span>{name}</span></div><div class="card-tx">{desc}</div><div class="card-art">{ART[k]}</div>', unsafe_allow_html=True)
                    st.button("Open Module →", key=f"open_{k}", on_click=go, args=(name,))

if page == "About":
    page_header("About", "Thermal Calculator is a personal engineering project by Sherzad Maulenov (B.Sc. Thermal Engineering).")
    st.markdown("""
- **Calculation logic:** Python, developed by the author (heat duty, steam properties, HRSG heat balance, gas turbine performance).
- **Properties:** water and air from CoolProp. **Web interface:** Streamlit.
- **Scope:** learning and screening tool with simplified models; not a design or performance-test tool and not validated against plant data.
""")
    st.link_button("Source code on GitHub", REPO)

# ---------- 1. Heat exchange ----------
if page == "Heat Exchange":
    page_header("Heat Exchange", "Heating and cooling duty from flow rate, specific heat and temperature change.")
    m = st.number_input("Mass flow rate (kg/s)", min_value=0.0, value=1.0, key="h_m")
    cp = st.number_input("Specific heat capacity (kJ/(kg·K))", min_value=0.0, value=4.18, key="h_cp")
    t_in = st.number_input("Inlet temperature (°C)", value=20.0, key="h_tin")
    t_out = st.number_input("Outlet temperature (°C)", value=80.0, key="h_tout")

    if st.button("Calculate", key="calc_heat"):
        if m <= 0 or cp <= 0:
            st.error("Mass flow and Cp must be positive!")
        else:
            q_kW = cp * m * abs(t_out - t_in)
            if t_out > t_in:
                process = "HEATING"
            elif t_in > t_out:
                process = "COOLING"
            else:
                process = "No heat exchange"
            st.subheader(f"Process: {process}")
            st.caption("Q = Cp · m · ΔT")
            st.metric("Heat power", f"{q_kW:.2f} kW")
            st.metric("Heat power", f"{q_kW / 1000:.2f} MW")

# ---------- 2. Steam properties / H-S diagram ----------
if page == "Steam Properties":
    page_header("Steam Properties", "Enthalpy and entropy of water and steam, with the H–S (Mollier) diagram.")
    p = st.number_input("Pressure (bar)", min_value=0.01, value=10.0, key="hs_p")
    t = st.number_input("Temperature (°C)", value=300.0, key="hs_t")

    if st.button("Plot", key="calc_hs"):
        try:
            fig, h, s = hs_diagram(p, t + 273.15)
            st.pyplot(fig)
            st.write(f"**Enthalpy:** {h:.2f} kJ/kg")
            st.write(f"**Entropy:** {s:.4f} kJ/(kg·K)")
        except ValueError as e:
            st.error(f"Error: {e}")

# ---------- 3. HRSG ----------
if page == "HRSG / OTSG":
    page_header("HRSG / OTSG", "Steam/water duty, exhaust-gas duty and direct-method efficiency.")
    sub_a, sub_b, sub_c = st.tabs([
        "A. Steam/Water",
        "B. Gas",
        "C. Efficiency",
    ])

    # A. Steam/water
    with sub_a:
        vals_a = steam_water_inputs("ha")

        if st.button("Calculate", key="calc_ha"):
            try:
                q_hp, q_lp = steam_water_power(*vals_a)
                q_tot = q_hp + q_lp

                c1, c2, c3 = st.columns(3)
                c1.metric("LP heat power", f"{q_lp / 1000:.2f} MW")
                c2.metric("HP heat power", f"{q_hp / 1000:.2f} MW")
                c3.metric("Total", f"{q_tot / 1000:.2f} MW")
            except ValueError as e:
                st.error(f"Input error: {e}")
            except Exception as e:
                st.error(f"Calculation error: {e}")

    # B. Gas
    with sub_b:
        st.subheader("Exhaust gas side")
        vals_b = gas_inputs("hb")

        if st.button("Calculate", key="calc_hb"):
            try:
                q_gas = gas_power(*vals_b)
                st.caption("Q = Cp · m · ΔT")
                if q_gas == 0:
                    st.info("No heat exchange happened.")
                c1, c2 = st.columns(2)
                c1.metric("Gas heat power", f"{q_gas:.2f} kW")
                c2.metric("Gas heat power", f"{q_gas / 1000:.2f} MW")
            except ValueError as e:
                st.error(f"Input error: {e}")

    # C. Efficiency
    with sub_c:
        st.subheader("Exhaust gas side")
        gas_vals_c = gas_inputs("hc")
        st.divider()
        st.subheader("Steam/water side")
        sw_vals_c = steam_water_inputs("hc")

        if st.button("Calculate", key="calc_hc"):
            try:
                q_gas = gas_power(*gas_vals_c)
                if q_gas <= 0:
                    raise ValueError("Gas heat power must be greater than zero to calculate efficiency.")

                q_hp, q_lp = steam_water_power(*sw_vals_c)
                q_tot = q_hp + q_lp

                eta = q_tot / q_gas * 100
                loss = q_gas - q_tot

                if eta > 100:
                    st.warning("Efficiency is above 100%. Steam/water side absorbs more heat "
                               "than the gas gives. Please check your inputs.")

                r1, r2, r3 = st.columns(3)
                r1.metric("Gas heat power", f"{q_gas / 1000:.2f} MW")
                r2.metric("HP heat power", f"{q_hp / 1000:.2f} MW")
                r3.metric("LP heat power", f"{q_lp / 1000:.2f} MW")

                r4, r5, r6 = st.columns(3)
                r4.metric("Total steam/water power", f"{q_tot / 1000:.2f} MW")
                r5.metric("Efficiency (direct method)", f"{eta:.2f} %")
                r6.metric("Total heat loss", f"{loss / 1000:.2f} MW")
            except ValueError as e:
                st.error(f"Input error: {e}")
            except Exception as e:
                st.error(f"Calculation error: {e}")

# ---------- 4. Gas Turbine ----------
if page == "Gas Turbine":
    page_header("Gas Turbine", "Electrical efficiency, compressor efficiency, Brayton cycle and fuel heating value.")
    gt_a, gt_b, gt_c, gt_d = st.tabs([
        "A. Electrical efficiency (Real)",
        "B. Air compressor efficiency (Real)",
        "C. Brayton cycle",
        "D. LHV & fuel heat power",
    ])

    # A. Electrical efficiency
    with gt_a:
        gas_flow = st.number_input("Fuel gas flow (Sm³/h)", min_value=0.0, value=20000.0, key="gt_flow")
        gas_density = st.number_input("Fuel gas density (kg/Sm³)", min_value=0.0, value=0.75, format="%.3f", key="gt_dens")
        LHV = st.number_input("Lower heating value (MJ/kg)", min_value=0.0, value=47.0, key="gt_lhv")
        GT = st.number_input("GT electrical output (MW)", min_value=0.0, value=80.0, key="gt_out")

        if st.button("Calculate", key="calc_gt"):
            try:
                if gas_flow <= 0 or gas_density <= 0 or LHV <= 0 or GT <= 0:
                    raise ValueError("All values must be positive!")

                m_f = (gas_flow * gas_density) / 3600      # kg/s
                Q_in = m_f * LHV                           # MW
                eta_e = (GT / Q_in) * 100                  # %

                if eta_e > 100:
                    st.warning("Efficiency is above 100%. Please check your inputs.")

                heat_rate = 3600 / (eta_e / 100)           # kJ/kWh

                c1, c2 = st.columns(2)
                c1.metric("Fuel mass flow", f"{m_f:.2f} kg/s")
                c2.metric("Fuel heat power", f"{Q_in:.2f} MW")
                c3, c4 = st.columns(2)
                c3.metric("Electrical efficiency", f"{eta_e:.2f} %")
                c4.metric("Heat rate", f"{heat_rate:.2f} kJ/kWh")
            except ValueError as e:
                st.error(f"Input error: {e}")
            except Exception as e:
                st.error(f"Calculation error: {e}")

    # B. Air compressor efficiency
    with gt_b:
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Inlet")
            t1_c = st.number_input("Air inlet temperature (°C)", value=15.0, key="gtb_t1")
            p1_b = st.number_input("Air inlet pressure (bar)", min_value=0.01, value=1.013, format="%.3f", key="gtb_p1")
        with col2:
            st.subheader("Outlet")
            t2_c = st.number_input("Air outlet temperature (°C)", value=400.0, key="gtb_t2")
            p2_b = st.number_input("Air outlet pressure (bar)", min_value=0.01, value=15.0, key="gtb_p2")

        if st.button("Calculate", key="calc_gtb"):
            try:
                if p2_b <= p1_b:
                    raise ValueError("Outlet pressure must be higher than inlet pressure!")

                T1 = t1_c + 273.15
                T2 = t2_c + 273.15
                P1 = p1_b * 1e5
                P2 = p2_b * 1e5

                h1 = CP.PropsSI("H", "T", T1, "P", P1, "Air")
                s1 = CP.PropsSI("S", "T", T1, "P", P1, "Air")
                h2 = CP.PropsSI("H", "T", T2, "P", P2, "Air")
                h2s = CP.PropsSI("H", "P", P2, "S", s1, "Air")

                if h2 <= h1:
                    raise ValueError("Outlet enthalpy must be higher than inlet enthalpy.")

                eta = (h2s - h1) / (h2 - h1) * 100
                PR = P2 / P1

                if eta > 100:
                    st.warning("Efficiency is above 100%. Outlet temperature is too low "
                               "for this pressure ratio. Please check your inputs.")

                c1, c2, c3 = st.columns(3)
                c1.metric("Pressure ratio", f"{PR:.2f} x")
                c2.metric("Inlet enthalpy", f"{h1 / 1000:.2f} kJ/kg")
                c3.metric("Outlet enthalpy", f"{h2 / 1000:.2f} kJ/kg")
                c4, c5 = st.columns(2)
                c4.metric("Isentropic outlet enthalpy", f"{h2s / 1000:.2f} kJ/kg")
                c5.metric("Air compressor efficiency", f"{eta:.2f} %")
            except ValueError as e:
                st.error(f"Input error: {e}")
            except Exception as e:
                st.error(f"Calculation error: {e}")

    # C. Brayton cycle
    with gt_c:
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Ambient / compressor")
            t1_c = st.number_input("Ambient temperature (°C)", value=15.0, key="gtc_t1")
            p1_b = st.number_input("Ambient pressure (bar)", min_value=0.01, value=1.013, format="%.3f", key="gtc_p1")
            PR = st.number_input("Compressor pressure ratio", min_value=1.0, value=15.0, key="gtc_pr")
            eta_c = st.number_input("Compressor efficiency (%)", min_value=0.0, max_value=100.0, value=87.0, key="gtc_etac")
        with col2:
            st.subheader("Turbine")
            t3_c = st.number_input("Turbine inlet temperature (°C)", value=1200.0, key="gtc_t3")
            eta_t = st.number_input("Gas turbine efficiency (%)", min_value=0.0, max_value=100.0, value=90.0, key="gtc_etat")

        if st.button("Calculate", key="calc_gtc"):
            try:
                if PR <= 1:
                    raise ValueError("Pressure ratio must be greater than 1!")
                if eta_c <= 0 or eta_t <= 0:
                    raise ValueError("Efficiencies must be greater than 0!")

                fluid = "Air"
                T1 = t1_c + 273.15
                T3 = t3_c + 273.15
                P1 = p1_b * 1e5
                ec = eta_c / 100
                et = eta_t / 100

                # Compressor
                h1 = CP.PropsSI("H", "T", T1, "P", P1, fluid)
                s1 = CP.PropsSI("S", "T", T1, "P", P1, fluid)
                P2 = P1 * PR
                h2s = CP.PropsSI("H", "P", P2, "S", s1, fluid)
                h2a = h1 + (h2s - h1) / ec
                t2a = CP.PropsSI("T", "P", P2, "H", h2a, fluid)

                if T3 <= t2a:
                    raise ValueError("Turbine inlet temperature must be higher than compressor outlet temperature.")

                # Turbine
                P3 = P2
                h3 = CP.PropsSI("H", "T", T3, "P", P3, fluid)
                s3 = CP.PropsSI("S", "T", T3, "P", P3, fluid)
                P4 = P1
                h4s = CP.PropsSI("H", "P", P4, "S", s3, fluid)
                h4a = h3 - et * (h3 - h4s)
                t4a = CP.PropsSI("T", "P", P4, "H", h4a, fluid)

                # Results
                wc = (h2a - h1) / 1000
                wt = (h3 - h4a) / 1000
                w_net = wt - wc
                q_in = (h3 - h2a) / 1000

                if w_net <= 0:
                    raise ValueError("Net work is not positive. Check temperatures and efficiencies.")

                eta_th = w_net / q_in * 100

                c1, c2, c3 = st.columns(3)
                c1.metric("Compressor work", f"{wc:.2f} kJ/kg")
                c2.metric("Turbine work", f"{wt:.2f} kJ/kg")
                c3.metric("Net work", f"{w_net:.2f} kJ/kg")
                c4, c5, c6 = st.columns(3)
                c4.metric("Compressor outlet temp", f"{t2a - 273.15:.1f} °C")
                c5.metric("Turbine outlet temp", f"{t4a - 273.15:.1f} °C")
                c6.metric("Thermal efficiency", f"{eta_th:.2f} %")
            except ValueError as e:
                st.error(f"Input error: {e}")
            except Exception as e:
                st.error(f"Calculation error: {e}")

    # D. Lower heating value and fuel heat power from gas composition
    with gt_d:
        V = st.number_input("Gas volume flow (Nm³/h)", min_value=0.0, value=20000.0, key="gtd_v")
        st.caption("Gas composition, volume %")
        comp_defaults = [
            ("CH4", "Methane", 92.2), ("C2H6", "Ethane", 4.0), ("C3H8", "Propane", 1.2),
            ("iC4H10", "Isobutane", 0.2), ("nC4H10", "n-Butane", 0.2), ("iC5H12", "Isopentane", 0.05),
            ("nC5H12", "n-Pentane", 0.05), ("C6H14", "Hexane", 0.05), ("N2", "Nitrogen", 1.5),
            ("CO2", "Carbon dioxide", 0.55),
        ]
        comp = {}
        cols = st.columns(2)
        for i, (key, name, val) in enumerate(comp_defaults):
            with cols[i % 2]:
                comp[key] = st.number_input(f"{name} (%)", min_value=0.0, max_value=100.0,
                                            value=val, format="%.3f", key=f"gtd_{key}")

        if st.button("Calculate", key="calc_gtd"):
            try:
                if V <= 0:
                    raise ValueError("Gas volume flow must be positive!")
                total = sum(comp.values())
                if total <= 0:
                    raise ValueError("Enter at least one gas component.")
                if abs(total - 100) > 0.5:
                    st.warning(f"Composition sums to {total:.2f} %, it should be about 100 %.")

                LHV = lhv_from_composition(comp)          # kJ/Nm3
                LHV_MJ = LHV / 1000                        # MJ/Nm3
                P_fuel = V * LHV / 3600                    # kW
                P_fuel_MW = P_fuel / 1000                  # MW

                c1, c2 = st.columns(2)
                c1.metric("Lower heating value", f"{LHV:.2f} kJ/Nm³")
                c2.metric("Lower heating value", f"{LHV_MJ:.2f} MJ/Nm³")
                c3, c4 = st.columns(2)
                c3.metric("Fuel heat power", f"{P_fuel:.2f} kW")
                c4.metric("Fuel heat power", f"{P_fuel_MW:.2f} MW")
            except ValueError as e:
                st.error(f"Input error: {e}")
            except Exception as e:
                st.error(f"Calculation error: {e}")
