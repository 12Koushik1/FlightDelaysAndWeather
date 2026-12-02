# Weather and Flight Disruptions at Four Tennessee Airports (2024)

COSC 445 (Digital Archeology) final project by Koushik Sanjay Saravana Kumar, Mithun Titus Maria Ruban Raj, Surya Teja Mazundar, and Harrison Crettol.

We matched every 2024 departure from Nashville (BNA), Memphis (MEM), Knoxville (TYS), and Chattanooga (CHA) with the weather report at its airport around departure time. Then we compared delay and cancellation rates across weather conditions.

- 145,978 scheduled departures, filtered from 7,079,061 nationwide flight records
- 1,921 cancellations
- 99.8% of flights matched to a weather report from at most 90 minutes before departure

## Data sources

Both datasets are public. No account, API key, or manual download is needed.

- **Flights:** [BTS Reporting Carrier On-Time Performance](https://www.transtats.bts.gov/PREZIP/), one file per month of 2024 ([column descriptions](https://www.transtats.bts.gov/Fields.asp?gnoyr_VQ=FGJ)).
- **Weather:** NOAA Global Hourly (Integrated Surface Database) files for each airport's weather station: [BNA 72327013897](https://noaa-global-hourly-pds.s3.amazonaws.com/2024/72327013897.csv), [MEM 72334013893](https://noaa-global-hourly-pds.s3.amazonaws.com/2024/72334013893.csv), [TYS 72326013891](https://noaa-global-hourly-pds.s3.amazonaws.com/2024/72326013891.csv), [CHA 72324013882](https://noaa-global-hourly-pds.s3.amazonaws.com/2024/72324013882.csv) ([field documentation](https://www.ncei.noaa.gov/pub/data/noaa/isd-format-document.pdf)).
- **Not stored here:** the data needs about 4 GB, which is too large for GitHub. `Prepare_Data.ipynb` downloads it on the first run and records each file's URL, size, and SHA-256 fingerprint in `data/source_manifest.json`.

## Setup

You need Python 3.10 or newer, internet for the first run, and about 4 GB of free disk space.

```bash
git clone https://github.com/12Koushik1/FlightDelaysAndWeather.git
cd FlightDelaysAndWeather
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python -m jupyterlab
```

- Open the notebooks from inside the project folder.
- On Windows, use `python` instead of `python3`.
- In VS Code, select `.venv` as the notebook kernel.

## How to run

Run the notebooks in this order, each from top to bottom (in JupyterLab: Kernel → Restart Kernel and Run All Cells).

1. **Prepare_Data.ipynb (start here):** downloads missing files, shows a sample of the raw data, keeps 2024 departures from the four airports, decodes the weather, and matches each flight with its weather. Saves `data/processed/flights_weather_2024_full_year.csv`, with one row per scheduled departure.
2. **Analyze_Delays.ipynb:** delay and cancellation rates by weather condition and airport, the January 15, 2024 BNA snowstorm check, and BTS cancellation causes.
3. **Visualize_Analysis.ipynb:** charts from step 2 (fig1 to fig6).
4. **Monthly_Rates_and_Regression.ipynb:** rates by month, a logistic regression with controls, and a comparison showing how missing precipitation affects the results (fig7, fig8).
5. **Medians_and_Data_Checks.ipynb:** a missing-value check, median delays, the WeatherDelay cross-check with BTS delay causes, and checks of six example flights against the original BTS and NOAA rows (fig9).

- Steps 2–5 need the full-year file, so keep `MONTHS = list(range(1, 13))` in step 1. Setting `MONTHS = [1]` runs January only, for a quick test.
- The first run downloads the data and takes a few minutes. Later runs reuse the files.
- All tables and charts are saved in `results/`.

## What's in this repo

- **The five notebooks:** the full pipeline, from raw data to results.
- **data_helpers.py:** the download, cleaning, weather-decoding, and matching code used in step 1. You don't need to edit it to run the notebooks.
- **results/:** every saved table (CSV), chart (PNG), and the regression output.
- **docs/data_notes.md:** cleaning rules and source links.
- **docs/weather_codes.md:** how NOAA weather codes become our 1 / 0 / blank flags.
- **tests/:** 13 unit tests. Run them with `python -m unittest discover -s tests`; the result should be `OK`.
- **requirements.txt:** the Python packages.
- **data/:** created by step 1 and not on GitHub. Raw downloads go in `data/raw/` and the combined CSV in `data/processed/`.

## Notes

- The combined CSV includes reported weather conditions (rain, snow, fog, and others) and one-hour precipitation amounts. A weather report can have measurements even when its condition codes are blank. See [docs/weather_codes.md](docs/weather_codes.md) for how to read these columns.
- Missing weather measurements stay unknown (blank), not zero. Trace precipitation counts as below the heavy-rain cutoff, but its exact amount stays blank.
- The regression notebook reports how many flights it excludes and compares results with and without the precipitation predictor.
- Low visibility and low ceiling are shown separately in the analysis and median tables. These groups can overlap. The regression keeps the combined IFR category.
- Source-check evidence is saved in `results/source_spot_checks.csv`.
