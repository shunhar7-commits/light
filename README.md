# Ritzlite Lighting Spec Sheet Generator

A lightweight Streamlit web app to generate standardized A4 PDF lighting specification sheets with automatic image switching and optional add-on text (e.g., `c/w driver`).

## How to Run Locally
1. Install dependencies: `pip install -r requirements.txt`
2. Run the app: `streamlit run app.py`

## How to Deploy on Streamlit Community Cloud
1. Upload all files in this folder to a new GitHub repository.
2. Put your luminaire images inside `images/logos/`, `images/products/`, `images/dimensions/`, and `images/applications/`.
3. Connect the repository on [share.streamlit.io](https://share.streamlit.io) and select `app.py` as the main file.
