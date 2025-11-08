
# Walkway Energy Harvesting – 3‑Tech Comparison (Streamlit)

Compare **Piezo (Pavegen‑style)**, **Energy Floors**, and **POWERleap PowerFloor** for any site.
Inputs: Country, People/day, Length, Width, and ±% people sensitivity.
Auto‑loads electricity price & average weight from `electricity_prices.csv`.

## Quick Start (Local)
```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open the local URL Streamlit prints (e.g., http://localhost:8501).

## Deploy Free (Streamlit Community Cloud)
1. Push these files to a **public GitHub repo**.
2. Go to https://share.streamlit.io, click **New app**.
3. Select your repo/branch; set **Main file path** to `app.py`. Deploy.
4. Upload/replace `electricity_prices.csv` in the app or keep the bundled defaults.

## CSV Format
The app expects `electricity_prices.csv` with columns:
- `Country` (string)
- `Price_USD_per_kWh` (float)
- `Avg_Weight_kg` (float)

A starter file is included with a few countries; add/edit rows as needed.
