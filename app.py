
import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Walkway Energy Harvesting – 3-Tech Compare", layout="wide")
st.title("Walkway Energy Harvesting – 3‑Tech Comparison")
st.caption("Piezo (Pavegen-style) • Energy Floors (baseline) • POWERleap PowerFloor")

# === Sidebar inputs ===
st.sidebar.header("Inputs")
country = st.sidebar.text_input("Country", value="Germany")
people_per_day = st.sidebar.number_input("People / day", min_value=1, value=500_000, step=10_000)
length_m = st.sidebar.number_input("Length (m)", min_value=0.1, value=50.0, step=1.0, format="%.1f")
width_m = st.sidebar.number_input("Width (m)", min_value=0.1, value=3.0, step=0.5, format="%.1f")
people_var_pct = st.sidebar.number_input("± % People", min_value=0, max_value=100, value=20, step=5)

st.sidebar.divider()
st.sidebar.subheader("Data source")
uploaded = st.sidebar.file_uploader("Upload electricity_prices.csv (optional)", type=["csv"])
if uploaded is not None:
    df = pd.read_csv(uploaded)
    data_src = "Uploaded file"
else:
    df = pd.read_csv("electricity_prices.csv")
    data_src = "Bundled electricity_prices.csv"

st.markdown(f"**Data file:** {data_src}")
st.dataframe(df, use_container_width=True, hide_index=True)

required_cols = {"Country","Price_USD_per_kWh","Avg_Weight_kg"}
if not required_cols.issubset(set(df.columns)):
    st.error("CSV must include columns: Country, Price_USD_per_kWh, Avg_Weight_kg")
    st.stop()

row = df[df["Country"].str.strip().str.lower() == country.strip().lower()]
if row.empty:
    st.warning(f'Country "{country}" not found in data. Please add it to the CSV or change the country.')
    st.stop()
price = float(row["Price_USD_per_kWh"].iloc[0])
avg_weight = float(row["Avg_Weight_kg"].iloc[0])

# === Constants (editable in code) ===
piezo_cost_per_m2_usd      = 465.0
ef_cost_per_m2_usd         = 535.0
powerleap_cost_per_m2_usd  = 1600.0

piezo_usable_j_per_step     = 3.2
ef_usable_j_per_step        = 2.0
powerleap_usable_j_per_step = 5.0

tile_area_piezo_m2 = 0.108
tile_area_ef_m2    = 0.5625
tile_area_pl_m2    = 0.25

extra_cost_pct  = 15.0
stride_length_m = 0.7
coverage_factor = 1.0

# === Calculations ===
area_m2 = length_m * width_m
steps_per_pass = length_m / stride_length_m

rng = np.random.default_rng(42)
sim_weights = avg_weight + rng.normal(0, 10, size=int(max(people_per_day,1)))
weight_factor = float(np.mean(sim_weights) / 70.0)

daily_steps_base = people_per_day * steps_per_pass * coverage_factor
m_up = 1 + people_var_pct/100.0
m_dn = 1 - people_var_pct/100.0
daily_steps_low  = daily_steps_base * m_dn
daily_steps_high = daily_steps_base * m_up

def ann_kwh(daily_steps, j_per_step):
    return daily_steps * j_per_step * 365.0 / 3.6e6

def tech_block(name, j_per_step_usable, cost_per_m2, tile_area):
    j = j_per_step_usable * weight_factor

    kwh_base = ann_kwh(daily_steps_base, j)
    kwh_low  = ann_kwh(daily_steps_low,  j)
    kwh_high = ann_kwh(daily_steps_high, j)

    tiles = round(area_m2 / tile_area)
    capex_tiles = area_m2 * cost_per_m2
    total_cost = capex_tiles * (1 + extra_cost_pct/100.0)

    sav_base = kwh_base * price
    sav_low  = kwh_low  * price
    sav_high = kwh_high * price

    pb_base  = total_cost / max(sav_base, 1e-9)
    pb_low   = total_cost / max(sav_low,  1e-9)
    pb_high  = total_cost / max(sav_high, 1e-9)

    roi_base = (sav_base / total_cost) * 100.0
    roi_low  = (sav_low  / total_cost) * 100.0
    roi_high = (sav_high / total_cost) * 100.0

    return {
        "Tech": name,
        "Tiles": tiles,
        "TotalCostUSD": total_cost,
        "Energy_kWh_year_Base": kwh_base,
        "Energy_kWh_year_Low":  kwh_low,
        "Energy_kWh_year_High": kwh_high,
        "SavingsUSD_year_Base": sav_base,
        "SavingsUSD_year_Low":  sav_low,
        "SavingsUSD_year_High": sav_high,
        "Payback_years_Base": pb_base,
        "Payback_years_Low":  pb_low,
        "Payback_years_High": pb_high,
        "ROI_annual_pct_Base": roi_base,
        "ROI_annual_pct_Low":  roi_low,
        "ROI_annual_pct_High": roi_high,
    }

rows = []
rows.append(tech_block("Piezo (Pavegen-style)", piezo_usable_j_per_step, piezo_cost_per_m2_usd, tile_area_piezo_m2))
rows.append(tech_block("Energy Floors (baseline)", ef_usable_j_per_step, ef_cost_per_m2_usd, tile_area_ef_m2))
rows.append(tech_block("POWERleap PowerFloor", powerleap_usable_j_per_step, powerleap_cost_per_m2_usd, tile_area_pl_m2))

T = pd.DataFrame(rows).sort_values("ROI_annual_pct_Base", ascending=False).reset_index(drop=True)

st.success(
    f"**Country:** {country}  •  **Price:** ${price:.3f}/kWh  •  **AvgWeight:** {avg_weight:.1f} kg  \n"
    f"**Walkway:** {length_m:.1f}m × {width_m:.1f}m ({area_m2:.1f} m²)  •  **People/day:** {people_per_day:,}  \n"
    f"**Steps/day (base):** {daily_steps_base:,.0f}  •  **Sensitivity:** -{people_var_pct}% / +{people_var_pct}%"
)

st.dataframe(
    T.style.format({
        "TotalCostUSD": "${:,.0f}",
        "Energy_kWh_year_Base": "{:,.1f}",
        "Energy_kWh_year_Low": "{:,.1f}",
        "Energy_kWh_year_High": "{:,.1f}",
        "SavingsUSD_year_Base": "${:,.2f}",
        "SavingsUSD_year_Low": "${:,.2f}",
        "SavingsUSD_year_High": "${:,.2f}",
        "Payback_years_Base": "{:,.2f}",
        "Payback_years_Low": "{:,.2f}",
        "Payback_years_High": "{:,.2f}",
        "ROI_annual_pct_Base": "{:,.2f}%",
        "ROI_annual_pct_Low": "{:,.2f}%",
        "ROI_annual_pct_High": "{:,.2f}%",
    }),
    use_container_width=True, height=420
)

best = T.iloc[0]
st.info(
    f"**BEST by Base ROI:** {best['Tech']}  |  ROI: {best['ROI_annual_pct_Base']:.2f}%  |  "
    f"Payback: {best['Payback_years_Base']:.2f} years  |  kWh/yr: {best['Energy_kWh_year_Base']:.1f}  |  "
    f"Cost: ${best['TotalCostUSD']:,.0f}"
)

st.download_button(
    "Download results as CSV",
    data=T.to_csv(index=False).encode("utf-8"),
    file_name="simulation_results.csv",
    mime="text/csv"
)

st.caption("Edit $/m² or J/step constants inside the app code if you get vendor quotes/field data.")
