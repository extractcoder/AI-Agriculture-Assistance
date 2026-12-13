"""PlantVillage image classifier. Model weights are fetched from the public HF model on first use."""
import streamlit as st
import torch
from transformers import AutoImageProcessor, AutoModelForImageClassification

MODEL_ID = "neghani/plantvillage-mobilenetv2"


@st.cache_resource(show_spinner="Loading the trained plant disease model (first load may take a moment)...")
def load_disease_model():
    processor = AutoImageProcessor.from_pretrained(MODEL_ID)
    model = AutoModelForImageClassification.from_pretrained(MODEL_ID)
    model.eval()
    return processor, model


def predict_disease(image):
    if image is None:
        raise ValueError("Please upload a leaf image first.")
    image = image.convert("RGB")
    processor, model = load_disease_model()
    inputs = processor(images=image, return_tensors="pt")
    with torch.inference_mode():
        logits = model(**inputs).logits
        probabilities = torch.softmax(logits, dim=-1)[0]
    score, index = torch.max(probabilities, dim=0)
    label = model.config.id2label.get(int(index), f"class_{int(index)}")
    return str(label), float(score)
