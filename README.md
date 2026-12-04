# Flight Delay Project

Jude Arant (project manager) and Gary Bennet Samuel

Our project looks at what causes U.S. flights to arrive late and tries to predict whether a flight will be 15+ minutes late. We are using the BTS Reporting Carrier On-Time Performance data from September 2025 to August 2026 (https://www.transtats.bts.gov/ONTIME/).

## Files

- `Project_Final_Report.pdf` - our final report
- `Project_Presentation.pptx` - our presentation slides (speaker notes are in the notes pane)
- `Project_CheckIn_Report.pdf` - our check-in report
- `01_data_import_and_cleaning.ipynb` - downloads, cleans, and tidies the data
- `02_eda.ipynb` - EDA for our five questions (figures F1-F5 and table T1)
- `03_modeling.ipynb` - logistic regression and kNN compared to a baseline (figure F6)
- `figures/` - every figure as a PNG, plus `T1_busiest_airports.csv`, `odds_ratios.csv` and `model_comparison.csv`
- `requirements.txt` - Python packages needed to run the notebooks on your own computer
- `README.md` - this file

Run the notebooks in order (01, then 02, then 03), because 02 and 03 use the files that 01 saves.

## Running the notebooks

### In Google Colab
Colab runs each notebook in its own session, so notebooks 02 and 03 can't see the files that 01 saved. To share them, use Google Drive:

1. Open `01_data_import_and_cleaning.ipynb` and click Runtime > Run all. The first run downloads about 350 MB from BTS and takes around 5-10 minutes. At the end it asks for access to Google Drive and saves a copy of the cleaned files to `MyDrive/flight_delay_project/clean/` (this only happens in Colab).
2. Open `02_eda.ipynb` and click Runtime > Run all. If `data/clean/` is empty, it mounts Google Drive and loads the files from there (about 1 minute).
3. Open `03_modeling.ipynb` and click Runtime > Run all (about 5 minutes, most of it is kNN).

### On your own computer (Jupyter)
Put all three notebooks in the same folder and run them in order. They all use `data/clean/`, so you don't need Google Drive. Install the packages with `pip install -r requirements.txt` (`pandas`, `pyarrow`, `matplotlib`, `scikit-learn`, `requests` and `jupyter`), then start Jupyter with `jupyter notebook`.

When 01 is done, the cleaned data is saved in `data/clean/`:

- `flights.parquet` - one row per flight (about 7 million rows)
- `delay_causes.parquet` - one row per late flight and delay cause
- `airports.parquet` - one row per airport

Some notes:
- To test with less data, change `START_MONTH` and `END_MONTH` in the first code cell of 01.
- If a download fails, run the cell again (files that already downloaded get skipped). If it still doesn't work, download that month from the BTS site (Download > Prezipped File), rename it to `ontime_YYYY_MM.zip`, and upload it to `data/raw/`.
- In 03, kNN is trained on a 200,000-flight sample and tested on a 100,000-flight sample because it's slow. Logistic regression uses all 5.7 million training flights. Random seeds are fixed, so the results are the same every time.

## Main results

| Model (tested on Jul-Aug 2026) | Recall | Precision | F1 | ROC-AUC |
|---|---|---|---|---|
| Baseline (always on time) | 0.00 | 0.00 | 0.00 | 0.50 |
| Logistic regression | 0.80 | 0.36 | 0.50 | 0.69 |
| kNN (k = 301) | 0.67 | 0.38 | 0.48 | 0.67 |

The departure hour is the strongest factor: flights leaving between 4 and 8 PM have about 3 times the odds of arriving late compared to a 7 AM flight.

## Demo web app

`app/index.html` is an interactive page for the live demo. You compare two flights side by side and see each one's chance of arriving 15+ minutes late, what drives it, and the best hour to depart. It also shows the model comparison, every odds ratio and the report figures. It is one self-contained file: double-click it (or `Open Demo App.bat`) and it runs offline in any browser, with no Jupyter or internet needed.

- **Real routes only.** You can search all 356 airports and 6,356 routes with at least 30 completed flights in the data.
- **Every airline.** All 14 airlines in the model can be picked on any route. The ones that fly the route come first, with their share of its flights. Picking any other airline is labeled as a what-if estimate.
- **Exact distances.** Each route uses its fixed BTS distance (every airport pair in the data has exactly one distance value), so users never type a distance.
- **Same model as the notebook.** It uses the logistic regression from `03_modeling.ipynb` (same inputs, encoding and settings), so it gives the same numbers, for example 11% vs 47% for the Delta ATL to LGA example.

To rebuild it after changing the data or figures:

```
.venv\Scripts\python app\build_app.py --retrain
```
