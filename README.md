# Amazon TnA Streamlit Demo

A mock demo of an Amazon-scale Time & Attendance (TnA) system built with **Streamlit**.  
It simulates employee punch validation, scheduling, anomaly detection, notifications, and MLOps monitoring.

## Features
- Employee Kiosk (submit punches → anomaly score)
- Scheduler (auto-generate shifts + coverage charts)
- Manager Console (alerts + CSV report export)
- MLOps (confusion matrix, metrics, mock W&B logging)
- Architecture diagram (Mermaid + docs)
- Requirements & KPIs (GDPR/PDPL compliant)

## Run Locally
```bash
git clone https://github.com/yourname/amazon_tna_streamlit_demo.git
cd amazon_tna_streamlit_demo
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
