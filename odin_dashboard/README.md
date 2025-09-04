
# ODIN Indicators 2025 — Interactive Dashboard (Streamlit)

This app lets you **edit** your ODIN indicators directly in a grid and see **charts auto-update**. Then you can **export** an updated Excel workbook.

## Quick start

1. Install Python 3.10+.
2. Create and activate a virtual environment (recommended).
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Place your Excel file in the app folder and ensure it is named:
   `Copy of ODIN_Indicators_2025 v1.xlsx`  
   *(or just upload it from the app UI)*
5. Run the app:
   ```bash
   streamlit run app.py
   ```

## Notes

- The app loads the **first sheet** of the workbook (expected to be `Sheet1`).
- The editable grid includes the most relevant columns (sector, category, long name, coverage, openness, URL).
- Use the **Save edits to Excel** button to download a new workbook with your changes applied to all rows.
- If some expected columns are missing, the app will create them so you can fill values without errors.

## Files
- `app.py` — the Streamlit app.
- `requirements.txt` — pinned dependencies.
- `Copy of ODIN_Indicators_2025 v1.xlsx` — your source workbook (optional; you can upload it instead).

