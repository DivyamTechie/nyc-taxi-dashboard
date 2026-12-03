# 🚕 NYC Taxi - Executive Dashboard

End-to-end Data Engineering Project

**Pipeline:** AWS S3 → AWS Glue (PySpark ETL) → Athena → Streamlit

### 📊 Features
- Overview - Revenue Trend, Trips by Hour, Payment Mix
- Revenue - Monthly Revenue, Revenue by Payment, Fare Breakdown
- Trips - Peak Analysis, Distance & Duration Distribution
- Locations - Top Pickup / Dropoff Zones, Most Popular Routes
- Customers - Passenger Analysis, Avg Tip by Payment
- Tips Analysis - Total Tips, Avg Tip, Tip % , Tip by Hour
- ETL Quality - Source vs Processed, Success Rate, Data Quality Checks

### 🎛️ Filters
Month, Payment Type, Passenger Count - Works on all pages

### 🛠️ Tech Stack
Python, Streamlit, Pandas, Plotly, AWS S3, AWS Glue, Athena

### ▶️ Run Locally
pip install -r requirements.txt
streamlit run app.py
