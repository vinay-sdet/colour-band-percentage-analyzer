# Colour Band Percentage Analyzer

A Streamlit application that measures how much of an image falls within configurable
OpenCV HSV colour bands.

## Features

- Analyze one or more BMP, PNG, JPG/JPEG, or TIFF images.
- Configure named Hue, Saturation, and Value ranges in the sidebar.
- Restore eight built-in starting-point bands.
- View pixel counts and percentages, including unclassified pixels.
- Preview the original image and pixels assigned to an individual band.
- Download combined results for all uploaded images as CSV.
- Prevent overlapping bands from double-counting pixels.

## How analysis works

The app converts each uploaded RGB image to OpenCV HSV and compares every pixel
with the configured bands.

- Hue: `0-179`
- Saturation: `0-255`
- Value: `0-255`

Band assignment uses sidebar order: the first matching band claims a pixel.
Later bands cannot assign a pixel already claimed by an earlier band. Pixels that
match no configured band are reported as `Unclassified`.

For a band:

```text
band percentage = pixels assigned to band / total image pixels * 100
```

Transparent pixels are composited onto white before analysis. TIFF files can be
uploaded with the `.tif` or `.tiff` extension.

## Run locally

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

### macOS/Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open `http://localhost:8501` if Streamlit does not open a browser automatically.

## Using the app

1. Upload one or more supported images.
2. Expand a band in the sidebar and edit its name or HSV limits.
3. Review the combined results table and per-image details.
4. Use **Show classified mask** to inspect pixels assigned to a band.
5. Select **Download results as CSV** to export the combined report.

Use **Restore default colour bands** to reset the configured bands.

## CSV output

The download contains the following fields:

| Field | Description |
| --- | --- |
| `Image` | Uploaded file name |
| `Colour band` | Configured band name or `Unclassified` |
| `Pixel count` | Number of pixels assigned to the row |
| `Percentage` | Percentage of all pixels in the image |

The CSV also includes a row for `Unclassified`, and the sum of the displayed
percentages should be approximately 100%.

## Default bands

The built-in bands are broad starting points:

| Band | Hue range |
| --- | --- |
| Red | 0-10 |
| Orange | 11-24 |
| Yellow | 25-35 |
| Green | 36-85 |
| Cyan | 86-100 |
| Blue | 101-130 |
| Purple | 131-154 |
| Pink / Magenta | 155-179 |

Saturation and Value ranges vary by band. Open the sidebar editors to view or
change the complete limits.

## Interpretation and limitations

- This is threshold-based HSV measurement, not AI colour recognition or object detection.
- Default bands may need calibration for a camera, scanner, colour profile, or image set.
- Results depend on thresholds, compression, lighting, exposure, and colour profile.
- The app does not perform camera calibration or illumination correction.
- Transparency is flattened onto white rather than treated as a separate class.
- Invalid ranges (a minimum greater than its corresponding maximum) are shown as
  an error and may produce no pixels for that channel in OpenCV analysis.
- The app does not save presets or provide Excel export.

## Troubleshooting

- **An image cannot be processed:** confirm that it is a supported and valid image
  file and try opening/exporting it again.
- **Expected colours are missing:** relax Saturation/Value limits or adjust the
  Hue range for the relevant band.
- **Unexpected colours are classified:** tighten limits and account for overlap;
  earlier bands in the sidebar take priority.
- **Percentages do not sum exactly to 100:** rounding can produce a small
  difference. Pixel counts remain the source for the calculation.

## Dependencies

- Streamlit
- OpenCV (`opencv-python-headless`)
- NumPy
- pandas
- Pillow

Minimum supported versions are declared in [requirements.txt](requirements.txt).
