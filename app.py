from pathlib import Path
import pandas as pd
import streamlit as st

from modules.crop import predict_crop
from modules.fertilizer import fertilizer_guidance, REFERENCE_NPK
from modules.disease import predict_disease, MODEL_ID
from modules.weather import get_weather
from modules.history import init_db, save_record, load_history, history_count

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="AI Smart Agriculture", page_icon="🌱", layout="wide")
init_db()

st.markdown("""
<style>
:root { color-scheme: light; }
.stApp { background: #f7faf7; }
[data-testid="stSidebar"] { background: #edf5ed; }
.hero { padding: 1.5rem 1.7rem; border-radius: 18px; background: linear-gradient(110deg,#174d2b,#438b4d); color: white; }
.hero h1, .hero p { color: white; }
.note { color: #5c6c61; font-size: .9rem; }
div[data-testid="stMetric"] { background: white; border: 1px solid #e1e9e1; padding: 12px; border-radius: 12px; }
</style>
""", unsafe_allow_html=True)

PAGES = ["Dashboard", "Crop Recommendation", "Fertilizer Guidance", "Plant Disease Detection", "Weather Advisory", "History", "About"]
with st.sidebar:
    st.title("🌱 Smart Agriculture")
    page = st.radio("Navigation", PAGES, label_visibility="collapsed")
    st.divider()
    st.caption("AI-assisted agricultural decision support")

if page == "Dashboard":
    st.markdown('<div class="hero"><h1>AI Smart Agriculture</h1><p>Data-informed tools for crop selection, plant health and farm planning.</p></div>', unsafe_allow_html=True)
    st.write("")
    a, b, c = st.columns(3)
    a.metric("Available modules", "4")
    b.metric("Crop model", "Random Forest")
    c.metric("Saved records", history_count())
    st.subheader("Explore the system")
    cards = [
        ("🌾 Crop Recommendation", "Predict a crop class from soil nutrients and climate inputs."),
        ("🧪 Fertilizer Guidance", "Screen possible N-P-K gaps against illustrative crop reference profiles."),
        ("🍃 Plant Disease Detection", "Classify a leaf image using a pretrained 38-class PlantVillage model."),
        ("🌦️ Weather Advisory", "View current conditions and a short forecast for a selected location."),
    ]
    cols = st.columns(2)
    for i, (title, desc) in enumerate(cards):
        with cols[i % 2]:
            st.info(f"**{title}**\n\n{desc}")
    st.warning("Academic decision-support prototype. Validate crop and disease results with local agricultural experts. The bundled crop model was trained on synthetic demonstration data and is not validated for real farm decisions.")

elif page == "Crop Recommendation":
    st.title("🌾 Crop Recommendation")
    st.write("Enter soil and climate measurements to receive the crop class predicted by the trained Random Forest model.")
    with st.form("crop_form"):
        x1, x2, x3 = st.columns(3)
        n = x1.number_input("Nitrogen (N)", 0.0, 200.0, 50.0)
        p = x2.number_input("Phosphorus (P)", 0.0, 200.0, 40.0)
        k = x3.number_input("Potassium (K)", 0.0, 250.0, 40.0)
        x4, x5, x6 = st.columns(3)
        temp = x4.number_input("Temperature (°C)", -5.0, 60.0, 25.0)
        humidity = x5.number_input("Humidity (%)", 0.0, 100.0, 70.0)
        ph = x6.number_input("Soil pH", 0.0, 14.0, 6.5)
        rainfall = st.number_input("Rainfall (mm)", 0.0, 5000.0, 100.0)
        submitted = st.form_submit_button("Recommend crop", type="primary")
    if submitted:
        values = {"N": n, "P": p, "K": k, "temperature": temp, "humidity": humidity, "ph": ph, "rainfall": rainfall}
        try:
            label, confidence = predict_crop(values)
            st.success(f"Predicted crop: **{label.replace('_', ' ').title()}**")
            if confidence is not None:
                st.metric("Model score", f"{confidence:.1%}")
            st.caption("This score is model confidence, not the probability of a successful harvest. The bundled training dataset is synthetic demonstration data.")
            save_record("Crop Recommendation", values, label)
        except Exception as exc:
            st.error(f"Crop prediction could not be completed: {exc}")

elif page == "Fertilizer Guidance":
    st.title("🧪 Fertilizer Guidance")
    st.write("Compare entered N-P-K measurements with an illustrative crop reference profile.")
    with st.form("fertilizer_form"):
        crop = st.selectbox("Crop", sorted(REFERENCE_NPK))
        c1, c2, c3 = st.columns(3)
        n = c1.number_input("Soil Nitrogen (N)", 0.0, 300.0, 40.0)
        p = c2.number_input("Soil Phosphorus (P)", 0.0, 300.0, 30.0)
        k = c3.number_input("Soil Potassium (K)", 0.0, 300.0, 30.0)
        submitted = st.form_submit_button("Check nutrient gaps", type="primary")
    if submitted:
        result = fertilizer_guidance(crop, n, p, k)
        st.subheader(result["message"])
        c1, c2 = st.columns(2)
        with c1:
            st.write("**Illustrative reference profile**")
            st.json(result["reference"])
        with c2:
            st.write("**Entered values**")
            st.json(result["entered"])
        st.warning(result["caution"])
        save_record("Fertilizer Guidance", {"crop": crop, "N": n, "P": p, "K": k}, result["message"])

elif page == "Plant Disease Detection":
    st.title("🍃 Plant Disease Detection")
    st.write("Upload a clear, single-leaf image. The application uses a pretrained MobileNetV2 classifier covering 38 PlantVillage classes.")
    uploaded = st.file_uploader("Choose a leaf image", type=["jpg", "jpeg", "png"])
    if uploaded:
        st.image(uploaded, caption="Uploaded leaf image", width=360)
        if st.button("Analyze leaf", type="primary"):
            try:
                from PIL import Image
                image = Image.open(uploaded)
                with st.spinner("Analyzing leaf image..."):
                    label, score = predict_disease(image)
                crop_name, disease_name = (label.split("___", 1) + [""])[:2] if "___" in label else ("Unknown crop", label)
                if score < 0.50:
                    st.warning(f"Low-confidence result: {label.replace('_', ' ')} ({score:.1%}). Please upload a clearer image or seek expert confirmation.")
                else:
                    st.success(f"Predicted class: **{label.replace('_', ' ')}**")
                    st.metric("Model confidence", f"{score:.1%}")
                st.caption(f"Crop class: {crop_name.replace('_', ' ')} | Disease/health class: {disease_name.replace('_', ' ')}")
                st.warning("PlantVillage images were captured under controlled conditions. Real field performance can be substantially lower; this is an early screening result, not a confirmed diagnosis.")
                save_record("Plant Disease Detection", uploaded.name, f"{label} ({score:.4f})")
            except Exception as exc:
                st.error(f"Disease analysis could not be completed. Check the model connection and try again. Details: {exc}")
    st.caption(f"Model source: {MODEL_ID}. The model is downloaded and cached on first use; the repository does not contain the large image dataset.")

elif page == "Weather Advisory":
    st.title("🌦️ Weather Advisory")
    city = st.text_input("Enter city or district", "Patna")
    if st.button("Get weather", type="primary"):
        try:
            place, data = get_weather(city)
            current = data.get("current", {})
            st.subheader(", ".join(x for x in [place.get("name"), place.get("admin1"), place.get("country")] if x))
            a, b, c, d = st.columns(4)
            a.metric("Temperature", f"{current.get('temperature_2m', '—')} °C")
            b.metric("Humidity", f"{current.get('relative_humidity_2m', '—')} %")
            c.metric("Precipitation", f"{current.get('precipitation', '—')} mm")
            d.metric("Wind", f"{current.get('wind_speed_10m', '—')} km/h")
            daily = data.get("daily", {})
            if daily.get("time"):
                frame = pd.DataFrame({
                    "Date": daily.get("time", []),
                    "Rain probability (%)": daily.get("precipitation_probability_max", []),
                    "Rain (mm)": daily.get("precipitation_sum", []),
                    "Min temperature (°C)": daily.get("temperature_2m_min", []),
                    "Max temperature (°C)": daily.get("temperature_2m_max", []),
                })
                st.dataframe(frame, use_container_width=True, hide_index=True)
            st.info("Check the latest local forecast before irrigation or spraying. Weather data is supplied by Open-Meteo and is not a guarantee of conditions.")
            save_record("Weather Advisory", city, f"Current conditions: {current}")
        except Exception as exc:
            st.error(f"Weather lookup failed: {exc}")

elif page == "History":
    st.title("📋 Prediction History")
    rows = load_history(300)
    if rows:
        frame = pd.DataFrame(rows, columns=["Date/time", "Module", "Inputs", "Result"])
        st.dataframe(frame, use_container_width=True, hide_index=True)
        csv = frame.to_csv(index=False).encode("utf-8")
        st.download_button("Download history as CSV", csv, "agriculture_history.csv", "text/csv")
    else:
        st.info("No saved activity yet. Results from the modules will appear here.")

else:
    st.title("About the Project")
    st.markdown("""
**Project:** AI Smart Agriculture System  
**Platform:** Python and Streamlit  
**Machine learning:** Random Forest crop classification and pretrained MobileNetV2 plant disease classification  
**Data storage:** SQLite prediction history  
**Weather service:** Open-Meteo geocoding and forecast API

### Responsible use
- The crop model in this ready-to-deploy academic version is trained on bundled synthetic demonstration data. Its output is not agronomic ground truth.
- Fertilizer guidance is an illustrative N-P-K screening rule, not a trained fertilizer-dose model or prescription.
- The disease classifier was trained by its publisher on PlantVillage. It may perform poorly on field photos with complex backgrounds, lighting, or unfamiliar crops.
- Weather information requires internet access. Confirm important decisions with local forecasts and agricultural experts.
""")
    st.subheader("Model and data sources")
    st.markdown("- Plant disease classifier: [neghani/plantvillage-mobilenetv2](https://huggingface.co/neghani/plantvillage-mobilenetv2)\n- PlantVillage dataset: [TensorFlow Datasets documentation](https://www.tensorflow.org/datasets/catalog/plant_village)\n- Weather: [Open-Meteo](https://open-meteo.com/)")
