# AI Smart Agriculture

A clean Streamlit application for agricultural decision support.

## Features

- **Crop recommendation:** bundled Random Forest model using soil N-P-K, temperature, humidity, pH and rainfall.
- **Fertilizer guidance:** transparent crop-specific N-P-K screening rules. This is not a fertilizer-dose model or prescription.
- **Plant disease detection:** pretrained MobileNetV2 image classifier for 38 PlantVillage classes. Model files are fetched from Hugging Face and cached by the application on first use; the 54k-image dataset is not part of this repository.
- **Weather advisory:** Open-Meteo geocoding and forecast service (internet required; no API key).
- **History:** SQLite stores submitted results; a CSV export is available.
- **Dashboard and About:** module overview, activity count and model/data notes.

## Deploy on Streamlit Community Cloud

1. Create a new GitHub repository.
2. Upload the contents of this folder to the repository root (the `app.py` file must be at the root).
3. In Streamlit Community Cloud, choose **New app**, select the repository and branch, and set the main file path to `app.py`.
4. Deploy. Streamlit installs packages from `requirements.txt`.
5. On the first disease analysis, the pretrained model is downloaded from Hugging Face. The first load can take longer than later loads.

No dataset upload or model training command is required for deployment.

## Local run (optional)

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Windows Command Prompt:
.venv\Scripts\activate.bat
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Model provenance and limitations

### Crop recommendation

The included `models/crop_model.joblib` was trained on synthetic demonstration data. It makes the prediction pipeline runnable, but it is not validated agronomic ground truth. Do not use its predictions to make real planting decisions or report its held-out score as field accuracy. Replace it with a model trained on a licensed, regionally validated dataset before claiming real-world performance.

### Plant disease detection

The app uses `neghani/plantvillage-mobilenetv2`, a publicly hosted pretrained 38-class classifier. The model card reports strong held-out PlantVillage results but also reports substantially weaker results on a small real-world PlantDoc sample. Therefore, a high confidence score on a clean leaf image must not be interpreted as proof of disease. Confirm with a local agriculture expert. Model availability and first-run download require internet access.

### Fertilizer guidance

This module uses explicit reference comparisons, not a trained ML model. Reliable fertilizer-dose recommendations require soil-test units, crop variety, growth stage, local soil conditions and state agricultural guidance. The screen deliberately does not calculate fertilizer quantities.

### Weather, history and dashboard

Weather comes from Open-Meteo's forecast service; history is stored in SQLite; the dashboard summarizes app activity. These functions are not machine-learning prediction tasks and should not be forced to use an unrelated model.

## Files

```text
AI_Smart_Agriculture/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   └── config.toml
├── models/
│   ├── crop_model.joblib
│   └── crop_metrics.json
└── modules/
    ├── __init__.py
    ├── crop.py
    ├── disease.py
    ├── fertilizer.py
    ├── history.py
    └── weather.py
```

## Attribution

Plant disease model: [neghani/plantvillage-mobilenetv2](https://huggingface.co/neghani/plantvillage-mobilenetv2). Dataset background: Mohanty, Hughes & Salathé (2016), *Using Deep Learning for Image-Based Plant Disease Detection*, Frontiers in Plant Science 7:1419, https://doi.org/10.3389/fpls.2016.01419.
