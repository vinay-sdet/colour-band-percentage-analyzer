# Colour Band Percentage Analyzer

A Streamlit application for measuring the percentage of pixels in an image that fall within configurable OpenCV HSV colour bands.

## Features

- Analyze one or more BMP, PNG, JPG/JPEG, or TIFF images.
- Edit Hue, Saturation, and Value limits for named colour bands.
- Restore the built-in default bands.
- View pixel counts and percentages, including unclassified pixels.
- Preview the original image and the pixels assigned to a selected band.
- Download combined results for all uploaded images as CSV.
- Resolve overlapping bands without double counting: the first matching band in sidebar order takes priority.

## How it works

For each uploaded image, the app converts RGB pixels to OpenCV HSV and tests them against every configured band. Earlier bands take priority when ranges overlap, and each pixel is assigned to at most one configured band.

The percentage reported for a band is:

```text
pixels assigned to band / total image pixels * 100
```

OpenCV uses Hue values from `0` to `179`, and Saturation and Value values from `0` to `255`. Pixels that do not match a configured band are reported as `Unclassified`.

Transparent pixels are composited onto white before analysis. TIFF support uses the file extensions `tif` and `tiff`.

## Run locally

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

### macOS/Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The app normally opens in a browser at `http://localhost:8501`.

## Using the app

1. Upload one or more supported images.
2. Expand a band in the sidebar and adjust its name and HSV limits.
3. Review the combined results table and per-image previews.
4. Select a band in an image's **Show classified mask** control to inspect its assigned pixels.
5. Download the combined report with **Download results as CSV**.

Use **Restore default colour bands** in the sidebar to reset all bands to the built-in defaults.

## Interpretation and limitations

- This is a threshold-based HSV measurement, not AI colour recognition.
- The default bands are broad starting points and may need calibration for your images.
- Results depend on the chosen thresholds, image colour profile, compression, lighting, and exposure.
- No camera calibration, illumination correction, or colour-profile normalisation is performed.
- Transparent image areas are flattened onto white.
- The app has no save/load preset or Excel export feature in this version.

If a band's minimum and maximum values are invalid, the app displays an error and may still retain those settings for analysis; choose minimum values that do not exceed their corresponding maximum values.

## Dependencies

- Streamlit
- OpenCV (`opencv-python-headless`)
- NumPy
- pandas
- Pillow

The minimum supported versions are declared in [`requirements.txt`](requirements.txt).
