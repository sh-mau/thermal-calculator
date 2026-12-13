import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import CoolProp.CoolProp as CP

st.set_page_config(page_title="Thermal Calculator", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700&family=Source+Sans+3:wght@400;600&display=swap');
.stApp, .stApp p, .stApp label, .stApp button {font-family:'Source Sans 3',sans-serif;}
.stApp h2, .stApp h3, .hero, [data-testid="stMetricValue"] {font-family:'Fraunces',Georgia,serif !important;font-weight:600;letter-spacing:-.01em;color:#2B2622;}
.block-container {max-width:62rem;padding-top:4.5rem;}
.eyebrow {font-size:.78rem;letter-spacing:.18em;text-transform:uppercase;color:#B4532A;font-weight:600;}
.hero {font-size:3.1rem;margin:.3rem 0 .5rem;line-height:1.05;}
.lede {max-width:44rem;color:#5E554C;font-size:1.08rem;margin-bottom:1.5rem;border-bottom:1px solid #EFE9E0;padding-bottom:1.4rem;}
button[data-baseweb="tab"] {font-size:1rem;font-weight:600;}
[data-testid="stMetric"] {background:#FFFFFF;border:1px solid #EFE9E0;border-radius:12px;padding:14px 18px;box-shadow:0 1px 3px rgba(60,40,20,.05);}
[data-testid="stMetricLabel"] p {color:#7A6F63;text-transform:uppercase;font-size:.72rem;letter-spacing:.08em;}
.stButton > button {background:#FCEBDF;color:#A8461F;border:1px solid #F3CDB6;border-radius:999px;padding:.45rem 1.6rem;font-weight:600;}
.stButton > button:hover {background:#C8643A;color:#fff;border-color:#C8643A;}
[data-testid="stNumberInput"] input {background:#FFFFFF;}
</style>
<div class="eyebrow">Engineering calculation toolkit</div>
<h1 class="hero">Thermal Calculator</h1>
<p class="lede">Heat duty, steam properties, HRSG heat balance and gas turbine performance,
with real-fluid properties from CoolProp.</p>
""", unsafe_allow_html=True)


# ---------- Helper functions ----------
def calculate_enthalpy(p_bar, t_C):
    return CP.PropsSI("H", "P", p_bar * 1e5, "T", t_C + 273.15, "Water") / 1000


def hs_diagram(pressure_bar, temperature_K, fluid="Water"):
    P = pressure_bar * 1e5

    h_pt = CP.PropsSI("H", "P", P, "T", temperature_K, fluid) / 1000
    s_pt = CP.PropsSI("S", "P", P, "T", temperature_K, fluid) / 1000

    fig, ax = plt.subplots(figsize=(9, 7))
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    T_min = CP.PropsSI("Ttriple", fluid) + 1
    T_crit = CP.PropsSI("Tcrit", fluid)
    T_sat = np.linspace(T_min, T_crit - 0.01, 300)

    s_liq = [CP.PropsSI("S", "T", T, "Q", 0, fluid) / 1000 for T in T_sat]
    h_liq = [CP.PropsSI("H", "T", T, "Q", 0, fluid) / 1000 for T in T_sat]
    s_vap = [CP.PropsSI("S", "T", T, "Q", 1, fluid) / 1000 for T in T_sat]
    h_vap = [CP.PropsSI("H", "T", T, "Q", 1, fluid) / 1000 for T in T_sat]

    ax.plot(s_liq, h_liq, color="#C8643A", linewidth=2, label="Saturated liquid")
    ax.plot(s_vap, h_vap, color="#3A4A5C", linewidth=2, label="Saturated vapor")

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

        ax.plot(s_line, h_line, color="#B9B4AC", linewidth=0.8)
        ax.text(s_line[-1], h_line[-1], f"{p_bar} bar", fontsize=8)

    ax.plot(s_pt, h_pt, "o", color="#B4532A", markeredgecolor="#2B2622", markersize=10,
            label=f"State: {pressure_bar} bar, {temperature_K:.1f} K")
    ax.annotate(f"h={h_pt:.1f}\ns={s_pt:.3f}", (s_pt, h_pt),
                textcoords="offset points", xytext=(10, -25))

    ax.set_xlabel("Entropy s (kJ/kg·K)")
    ax.set_ylabel("Enthalpy h (kJ/kg)")
    ax.set_title("H-S (Mollier) diagram of Water", fontfamily="serif", fontsize=13)
    ax.grid(True, alpha=0.3)
    ax.legend()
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
tab_heat, tab_hs, tab_hrsg, tab_gt = st.tabs([
    "Heat exchange",
    "Steam properties",
    "HRSG",
    "Gas Turbine",
])

# ---------- 1. Heat exchange ----------
with tab_heat:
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
with tab_hs:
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
with tab_hrsg:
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
with tab_gt:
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
