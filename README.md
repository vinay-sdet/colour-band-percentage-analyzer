# Colour Band Percentage Analyzer (Python)

A small Streamlit application that counts image pixels inside configurable HSV colour bands.

## Features
- Upload multiple BMP, PNG, JPG/JPEG and TIFF images.
- Configure Hue, Saturation and Value thresholds for each colour band.
- Calculate pixel counts and percentages.
- Report unclassified pixels.
- Avoid double counting: if ranges overlap, the first matching band in sidebar order wins.
- Export combined results to CSV.
- Preview the original image and the pixels assigned to each band.

## Run on Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

If your machine blocks `pip.exe` under an application-control policy, try:

```powershell
python -m pip install -r requirements.txt
```

If Python package installation is blocked by company policy, use an approved Python environment or ask IT to approve the packages. Do not bypass company security controls.

## Run on macOS/Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The app opens in your browser, usually at http://localhost:8501.

## Accuracy and interpretation

The percentage for a band is:

`pixels assigned to band / total image pixels * 100`

OpenCV HSV ranges are H=0..179 and S/V=0..255. This is a threshold-based measurement, not AI colour recognition. Results are reproducible for the same image, settings and processing version.

Important:
- HSV thresholds must be calibrated to the colour-band definitions you intend to measure.
- The default bands are broad starting points, not a validated standard.
- Overlapping ranges are resolved by sidebar order; a pixel is counted only once.
- Transparent pixels are composited onto white before analysis.
- This initial version does not perform camera calibration, illumination correction, or colour-profile normalisation.

## Suggested next improvements
- Save/load band presets as JSON.
- Excel export.
- Per-band colour swatches and histogram.
- Define bands using RGB or CIELAB as well as HSV.
- Add a manual sample/pick-colour tool.
- Add region-of-interest selection to exclude background.
