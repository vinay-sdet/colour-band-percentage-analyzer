import io
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image

st.set_page_config(page_title="Colour Band Percentage Analyzer", page_icon="🎨", layout="wide")

st.title("🎨 Colour Band Percentage Analyzer")
st.caption("Measure the percentage of image pixels that fall within configurable HSV colour bands.")

st.info(
    "V1 uses HSV thresholds. Percentages are calculated from pixel counts, not visual estimates. "
    "Pixels not matching any configured band are reported as Unclassified."
)

DEFAULT_BANDS = [
    {"name": "Red", "h_min": 0, "h_max": 10, "s_min": 50, "s_max": 255, "v_min": 40, "v_max": 255},
    {"name": "Orange", "h_min": 11, "h_max": 24, "s_min": 40, "s_max": 255, "v_min": 40, "v_max": 255},
    {"name": "Yellow", "h_min": 25, "h_max": 35, "s_min": 40, "s_max": 255, "v_min": 40, "v_max": 255},
    {"name": "Green", "h_min": 36, "h_max": 85, "s_min": 35, "s_max": 255, "v_min": 30, "v_max": 255},
    {"name": "Cyan", "h_min": 86, "h_max": 100, "s_min": 35, "s_max": 255, "v_min": 30, "v_max": 255},
    {"name": "Blue", "h_min": 101, "h_max": 130, "s_min": 35, "s_max": 255, "v_min": 30, "v_max": 255},
    {"name": "Purple", "h_min": 131, "h_max": 154, "s_min": 30, "s_max": 255, "v_min": 30, "v_max": 255},
    {"name": "Pink / Magenta", "h_min": 155, "h_max": 179, "s_min": 30, "s_max": 255, "v_min": 40, "v_max": 255},
]

def to_rgb_image(uploaded_file):
    image = Image.open(uploaded_file)
    # Apply EXIF orientation where supported and flatten transparency onto white.
    image = image.convert("RGBA")
    background = Image.new("RGBA", image.size, (255, 255, 255, 255))
    image = Image.alpha_composite(background, image).convert("RGB")
    return np.array(image)

def band_mask(hsv, band):
    lower = np.array([band["h_min"], band["s_min"], band["v_min"]], dtype=np.uint8)
    upper = np.array([band["h_max"], band["s_max"], band["v_max"]], dtype=np.uint8)
    return cv2.inRange(hsv, lower, upper) > 0

def analyze(rgb, bands):
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    total = int(rgb.shape[0] * rgb.shape[1])
    remaining = np.ones((rgb.shape[0], rgb.shape[1]), dtype=bool)
    results = []
    masks = {}
    for band in bands:
        raw_mask = band_mask(hsv, band)
        # Make categories mutually exclusive. Earlier bands take priority if ranges overlap.
        mask = raw_mask & remaining
        count = int(np.count_nonzero(mask))
        remaining &= ~mask
        masks[band["name"]] = mask
        results.append({
            "Colour band": band["name"],
            "Pixel count": count,
            "Percentage": (count / total * 100) if total else 0.0
        })
    unclassified = int(np.count_nonzero(remaining))
    results.append({
        "Colour band": "Unclassified",
        "Pixel count": unclassified,
        "Percentage": (unclassified / total * 100) if total else 0.0
    })
    return pd.DataFrame(results), masks, total

st.sidebar.header("Analysis settings")
st.sidebar.write("Adjust HSV thresholds. OpenCV uses H = 0–179 and S/V = 0–255.")
if "bands" not in st.session_state:
    st.session_state.bands = [dict(b) for b in DEFAULT_BANDS]

if st.sidebar.button("Restore default colour bands"):
    st.session_state.bands = [dict(b) for b in DEFAULT_BANDS]

with st.sidebar.expander("Edit colour bands", expanded=True):
    edited_bands = []
    for idx, band in enumerate(st.session_state.bands):
        st.markdown if False else None
        with st.expander(band["name"], expanded=False):
            name = st.text_input("Band name", value=band["name"], key=f"name_{idx}")
            c1, c2 = st.columns(2)
            with c1:
                h_min = st.number_input("H min", 0, 179, int(band["h_min"]), key=f"hmin_{idx}")
                s_min = st.number_input("S min", 0, 255, int(band["s_min"]), key=f"smin_{idx}")
                v_min = st.number_input("V min", 0, 255, int(band["v_min"]), key=f"vmin_{idx}")
            with c2:
                h_max = st.number_input("H max", 0, 179, int(band["h_max"]), key=f"hmax_{idx}")
                s_max = st.number_input("S max", 0, 255, int(band["s_max"]), key=f"smax_{idx}")
                v_max = st.number_input("V max", 0, 255, int(band["v_max"]), key=f"vmax_{idx}")
            if h_min > h_max or s_min > s_max or v_min > v_max:
                st.error("Minimum values must not exceed maximum values.")
            edited_bands.append({
                "name": name.strip() or f"Band {idx+1}",
                "h_min": int(h_min), "h_max": int(h_max),
                "s_min": int(s_min), "s_max": int(s_max),
                "v_min": int(v_min), "v_max": int(v_max),
            })
    st.session_state.bands = edited_bands

uploaded_files = st.file_uploader(
    "Upload one or more images",
    type=["bmp", "png", "jpg", "jpeg", "tif", "tiff"],
    accept_multiple_files=True
)

if uploaded_files:
    all_rows = []
    image_results = []
    for file in uploaded_files:
        try:
            rgb = to_rgb_image(file)
            df, masks, total = analyze(rgb, st.session_state.bands)
            df.insert(0, "Image", file.name)
            all_rows.append(df)
            image_results.append((file.name, rgb, df, total, masks))
        except Exception as exc:
            st.error(f"Could not process {file.name}: {exc}")

    if image_results:
        st.subheader("Analysis results")
        combined = pd.concat(all_rows, ignore_index=True)
        st.dataframe(
            combined.style.format({"Percentage": "{:.4f}%"}),
            use_container_width=True,
            hide_index=True
        )

        csv_bytes = combined.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "⬇️ Download results as CSV",
            data=csv_bytes,
            file_name="colour_band_results.csv",
            mime="text/csv"
        )

        st.subheader("Image details and visual checks")
        for name, rgb, df, total, masks in image_results:
            with st.expander(f"{name} — {rgb.shape[1]} × {rgb.shape[0]} pixels", expanded=True):
                left, right = st.columns([1, 1])
                with left:
                    st.image(rgb, caption="Original image", use_container_width=True)
                with right:
                    st.write(f"**Total pixels:** {total:,}")
                    st.write(df.style.format({"Percentage": "{:.4f}%"}), unsafe_allow_html=False)
                selected = st.selectbox(
                    "Show classified mask",
                    options=list(masks.keys()),
                    key=f"mask_{name}"
                )
                mask_rgb = np.zeros_like(rgb)
                mask_rgb[masks[selected]] = rgb[masks[selected]]
                st.image(mask_rgb, caption=f"Pixels assigned to {selected}; black = not assigned to this band", use_container_width=True)

        st.caption(
            "Method notes: each pixel is assigned to the first matching band in the sidebar order. "
            "Overlapping bands therefore do not double-count pixels. Transparent image areas are composited onto white. "
            "Results depend on the chosen HSV thresholds and image colour profile."
        )
else:
    st.markdown("### How to use")
    st.markdown(
        "1. Upload BMP, PNG, JPG or TIFF images.\n"
        "2. Adjust the HSV limits in the sidebar to match your colour-band definitions.\n"
        "3. Review pixel counts and percentages.\n"
        "4. Download the combined CSV report."
    )
    st.markdown("**Tip:** Start by testing the default bands, then tune the limits against a known reference image.")
