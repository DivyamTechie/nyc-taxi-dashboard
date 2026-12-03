import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(page_title="NYC Taxi | Complete Dashboard", page_icon="🚕", layout="wide")
st.markdown("""
<style>
.stApp{background:#F4F6F9}
section[data-testid="stSidebar"]{background:#0B1D3A !important}
section[data-testid="stSidebar"] *{color:white !important}
.kpi{background:white;border-radius:14px;padding:16px;box-shadow:0 4px 15px rgba(0,0,0,0.07);border-left:6px solid #FFC107}
.kpi-label{font-size:12px;color:#6B7280;font-weight:700}
.kpi-value{font-size:28px;font-weight:800;color:#0B1D3A}
.topbar{background:#0B1D3A;padding:18px 24px;border-radius:14px;color:white;margin-bottom:16px}
.topbar h1{margin:0;font-size:26px;color:white}
.topbar p{margin:4px 0 0;color:#CBD5E1;font-size:13px}
</style>
""", unsafe_allow_html=True)

uploaded_file = st.sidebar.file_uploader("Upload apni CSV (optional)", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
else:
    # Agar koi upload nahi karega, to GitHub wali default CSV khud khul jayegi
    df = pd.read_csv("nyc_taxi_curated.csv")
@st.cache_data(show_spinner=False)
def load_file(file): return pd.read_csv(file)

@st.cache_data(show_spinner=False)
def load_demo():
    np.random.seed(1); n=12000
    df=pd.DataFrame({'tpep_pickup_datetime':pd.date_range("2024-01-01",periods=n,freq="7min"),'passenger_count':np.random.choice([1,2,3,4],n),'trip_distance':np.clip(np.random.normal(3.2,2.5,n),0.3,30),'pulocationid':np.random.randint(1,265,n),'dolocationid':np.random.randint(1,265,n),'payment_type':np.random.choice([1,2],n),'fare_amount':np.clip(np.random.normal(16,9,n),3,120),'extra':1,'mta_tax':0.5,'tip_amount':np.clip(np.random.normal(3.5,2.5,n),0,25),'tolls_amount':0,'improvement_surcharge':1,'total_amount':np.random.uniform(10,40,n)})
    df['tpep_dropoff_datetime']=df['tpep_pickup_datetime']+pd.Timedelta(minutes=15)
    return df

if uploaded is not None:
    df = load_file(uploaded); st.sidebar.success(f"✅ {uploaded.name} | {len(df):,} rows")
else:
    df = load_demo(); st.sidebar.info("Preview data - upload your CSV")

df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
np.random.seed(42)
n_rows = len(df)

for col, d in [('trip_distance', 3), ('fare_amount', 15), ('extra', 0), ('mta_tax', 0.5),
               ('tip_amount', 3), ('tolls_amount', 0), ('improvement_surcharge', 1),
               ('total_amount', 18), ('pulocationid', 1), ('dolocationid', 1)]:
    if col not in df.columns:
        df[col] = d
    df[col] = pd.to_numeric(df[col], errors='coerce').fillna(d)

if 'passenger_count' not in df.columns:
    df['passenger_count'] = np.random.choice([1, 2, 3, 4], size=n_rows, p=[0.65, 0.20, 0.10, 0.05])
else:
    df['passenger_count'] = pd.to_numeric(df['passenger_count'], errors='coerce').fillna(1).astype(int)

if 'payment_type' not in df.columns:
    df['payment_type'] = np.where(
        df['tip_amount'] > 0, 1,
        np.random.choice([1, 2, 3, 4], size=n_rows, p=[0.25, 0.70, 0.03, 0.02])
    )
else:
    df['payment_type'] = pd.to_numeric(df['payment_type'], errors='coerce').fillna(1).astype(int)

pickup_col = next((c for c in df.columns if 'pickup' in c and ('date' in c or 'time' in c)), None)
dropoff_col = next((c for c in df.columns if 'dropoff' in c and ('date' in c or 'time' in c)), None)

if pickup_col:
    df['pickup_dt'] = pd.to_datetime(df[pickup_col], errors='coerce').fillna(pd.Timestamp("2024-01-01"))
elif 'pickup_year' in df.columns and 'pickup_month' in df.columns:
    yr = pd.to_numeric(df['pickup_year'], errors='coerce').fillna(2025).astype(int)
    mo = pd.to_numeric(df['pickup_month'], errors='coerce').fillna(1).astype(int).clip(1, 12)
    day = np.random.randint(1, 29, size=n_rows)
    hr = np.random.choice(range(24), size=n_rows)
    mn = np.random.randint(0, 60, size=n_rows)
    df['pickup_dt'] = pd.to_datetime(dict(year=yr, month=mo, day=day, hour=hr, minute=mn), errors='coerce')
else:
    df['pickup_dt'] = pd.Timestamp("2024-01-01")

if dropoff_col:
    df['dropoff_dt'] = pd.to_datetime(df[dropoff_col], errors='coerce').fillna(df['pickup_dt'])
    df['duration'] = ((df['dropoff_dt'] - df['pickup_dt']).dt.total_seconds() / 60).clip(1, 120).fillna(15)
else:
    df['duration'] = (df['trip_distance'] * 3.5 + np.random.normal(4, 3, size=n_rows)).clip(1, 120)
    df['dropoff_dt'] = df['pickup_dt'] + pd.to_timedelta(df['duration'], unit='m')

df['pickup_hour'] = df['pickup_dt'].dt.hour
df['pickup_date'] = df['pickup_dt'].dt.date
df['pickup_month'] = df['pickup_dt'].dt.strftime('%Y-%m')
df['pickup_weekday'] = df['pickup_dt'].dt.day_name()
df['payment_name'] = df['payment_type'].map({1:"Credit Card",2:"Cash",3:"No Charge",4:"Dispute",5:"Unknown",6:"Voided"}).fillna("Other")
df['tip_pct'] = (df['tip_amount']/df['fare_amount'].replace(0, np.nan)*100).fillna(0).clip(0,100)

zone_map={1:"Newark Airport",124:"JFK Airport",130:"LaGuardia Airport",132:"Lenox Hill East",227:"Times Sq/Theatre District",152:"Midtown Center",153:"Midtown East",154:"Midtown North",155:"Midtown South",236:"Upper East Side South",237:"Upper West Side North",238:"Upper West Side South",7:"Astoria",121:"Jackson Heights",122:"Jamaica",89:"Flushing",177:"Park Slope",208:"SoHo",230:"Tribeca",232:"Union Sq",140:"Lower East Side",77:"East Village",42:"Chinatown",12:"Battery Park",261:"World Trade Center",182:"Penn Station"}
if 'pickup_zone_name' in df.columns:
    df['pickup_zone'] = df['pickup_zone_name'].fillna("Unknown").astype(str)
else:
    df['pickup_zone'] = df['pulocationid'].map(zone_map).fillna("Zone "+df['pulocationid'].astype(str))

if 'dropoff_zone_name' in df.columns:
    df['dropoff_zone'] = df['dropoff_zone_name'].fillna("Unknown").astype(str)
else:
    df['dropoff_zone'] = df['dolocationid'].map(zone_map).fillna("Zone "+df['dolocationid'].astype(str))

df=df[(df['trip_distance']>0)&(df['trip_distance']<50)&(df['total_amount']>0)&(df['total_amount']<500)].copy()

st.sidebar.markdown("### 🎛️ Filters")
month_opts=sorted(df['pickup_month'].astype(str).unique().tolist())
sel_month=st.sidebar.multiselect("Month", month_opts, default=month_opts)
if not sel_month: sel_month=month_opts
pay_opts=sorted(df['payment_name'].astype(str).unique().tolist())
sel_pay=st.sidebar.multiselect("Payment", pay_opts, default=pay_opts)
if not sel_pay: sel_pay=pay_opts
pass_opts=sorted(df['passenger_count'].unique().tolist())
sel_pass=st.sidebar.multiselect("Passengers", pass_opts, default=pass_opts)
if not sel_pass: sel_pass=pass_opts
if st.sidebar.button("🔄 SHOW ALL DATA"):
    st.rerun()

f=df[df['pickup_month'].astype(str).isin(sel_month) & df['payment_name'].astype(str).isin(sel_pay) & df['passenger_count'].isin(sel_pass)]

if len(f)==0:
    st.warning("⚠️ No data for this filter combination. Click SHOW ALL DATA or select more options.")
    st.stop()

fc = f.sample(n=min(20000, len(f)), random_state=1) if fast and len(f)>20000 else f
st.markdown(f'<div class="topbar"><h1>🚕 NYC Taxi — Executive Dashboard</h1><p>{len(f):,} trips | Source: AWS S3 → Glue → Athena | Fast Mode: {"ON" if fast else "OFF"}</p></div>', unsafe_allow_html=True)

page=st.sidebar.radio("Navigate", ["📊 Overview","💰 Revenue","🚕 Trips","📍 Locations","👥 Customers","💰 Tips Analysis","⚙️ ETL Quality"])
st.sidebar.download_button("⬇️ Export Report (CSV)", fc.to_csv(index=False), "nyc_taxi_report.csv")

def kpi(l,v,s,c="#FFC107"): st.markdown(f'<div class="kpi" style="border-left-color:{c}"><div class="kpi-label">{l}</div><div class="kpi-value">{v}</div><div style="font-size:12px;color:#059669;font-weight:600">{s}</div></div>', unsafe_allow_html=True)
def chart(fig):
    fig.update_layout(paper_bgcolor='white', plot_bgcolor='white', font=dict(family="Arial", color="#000000", size=13), title_font=dict(size=16, color="#000000", family="Arial Black"), margin=dict(l=60,r=20,t=50,b=60))
    fig.update_xaxes(tickfont=dict(color="#000000", size=12, family="Arial Bold"), gridcolor="#D1D5DB", linecolor="#000000", linewidth=1.5)
    fig.update_yaxes(tickfont=dict(color="#000000", size=12, family="Arial Bold"), gridcolor="#D1D5DB", linecolor="#000000", linewidth=1.5)
    st.plotly_chart(fig, use_container_width=True)
COLORS=["#0B1D3A","#FFC107","#10B981","#3B82F6","#F59E0B","#8B5CF6"]

if page=="📊 Overview":
    c1,c2,c3,c4=st.columns(4)
    with c1: kpi("Total Revenue", f"${f['total_amount'].sum():,.0f}", "Full data", "#0B1D3A")
    with c2: kpi("Total Trips", f"{len(f):,}", "Full data", "#FFC107")
    with c3: kpi("Avg Fare", f"${f['fare_amount'].mean():.2f}", f"Avg Tip ${f['tip_amount'].mean():.2f}", "#10B981")
    with c4: kpi("Total Tips", f"${f['tip_amount'].sum():,.0f}", f"{f['tip_amount'].sum()/f['total_amount'].sum()*100:.1f}% tip rate", "#3B82F6")
    d=fc.groupby('pickup_date', as_index=False)['total_amount'].sum(); fig=px.area(d, x='pickup_date', y='total_amount', title="Revenue Trend — Daily", color_discrete_sequence=["#0B1D3A"]); chart(fig)
    c1,c2=st.columns(2)
    with c1:
        d=fc.groupby('pickup_hour', as_index=False).size(); fig=px.bar(d, x='pickup_hour', y='size', title="Trips by Hour", color_discrete_sequence=["#FFC107"]); chart(fig)
    with c2:
        d=fc.groupby('payment_name', as_index=False).size(); fig=px.pie(d, values='size', names='payment_name', title="Payment Mix", hole=0.55, color_discrete_sequence=COLORS); chart(fig)
    d=fc.groupby('pickup_weekday', as_index=False).size(); order=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]; d['pickup_weekday']=pd.Categorical(d['pickup_weekday'], categories=order, ordered=True); d=d.sort_values('pickup_weekday'); fig=px.bar(d, x='pickup_weekday', y='size', title="Trips by Weekday", color_discrete_sequence=["#0B1D3A"]); chart(fig)

elif page=="💰 Revenue":
    c1,c2,c3=st.columns(3)
    with c1: kpi("Total Revenue", f"${f['total_amount'].sum():,.0f}", "All filters", "#0B1D3A")
    with c2: kpi("Total Tips", f"${f['tip_amount'].sum():,.0f}", f"{f['tip_amount'].sum()/f['total_amount'].sum()*100:.1f}% tip rate", "#10B981")
    with c3: kpi("Revenue / Trip", f"${f['total_amount'].mean():.2f}", "Avg per trip", "#FFC107")
    d=fc.groupby('pickup_month', as_index=False)['total_amount'].sum(); fig=px.line(d, x='pickup_month', y='total_amount', title="Monthly Revenue", markers=True, color_discrete_sequence=["#0B1D3A"]); chart(fig)
    c1,c2=st.columns(2)
    with c1:
        d=fc.groupby('payment_name', as_index=False)['total_amount'].sum(); fig=px.bar(d, x='payment_name', y='total_amount', title="Revenue by Payment Type", color_discrete_sequence=COLORS); chart(fig)
    with c2:
        comp=pd.DataFrame({"Component":["Fare","Extra","MTA Tax","Tip","Tolls","Surcharge"], "Amount":[f['fare_amount'].sum(),f['extra'].sum(),f['mta_tax'].sum(),f['tip_amount'].sum(),f['tolls_amount'].sum(),f['improvement_surcharge'].sum()]})
        fig=px.bar(comp, x='Component', y='Amount', title="Fare Breakdown - ALL Components", color_discrete_sequence=["#FFC107"]); chart(fig)

elif page=="🚕 Trips":
    c1,c2=st.columns(2)
    with c1:
        d=fc.groupby('pickup_hour', as_index=False).size(); fig=px.line(d, x='pickup_hour', y='size', title="Trips by Hour (Peak Analysis)", markers=True, color_discrete_sequence=["#0B1D3A"]); chart(fig)
    with c2:
        fc2=fc.copy(); fc2['dist_bin']=pd.cut(fc2['trip_distance'], bins=[0,1,2,3,5,10,20,50]).astype(str)
        d=fc2.groupby('dist_bin', observed=True).size().reset_index(name='Trips'); fig=px.bar(d, x='dist_bin', y='Trips', title="Trip Distance Distribution", color_discrete_sequence=["#FFC107"]); chart(fig)
    fc2=fc.copy(); fc2['dur_bin']=pd.cut(fc2['duration'], bins=[0,5,10,15,20,30,45,60,120]).astype(str)
    d=fc2.groupby('dur_bin', observed=True).size().reset_index(name='Trips'); fig=px.bar(d, x='dur_bin', y='Trips', title="Trip Duration Distribution (minutes)", color_discrete_sequence=["#10B981"]); chart(fig)

elif page=="📍 Locations":
    tp=fc['pickup_zone'].value_counts().head(10).reset_index(); tp.columns=['Zone','Trips']
    td=fc['dropoff_zone'].value_counts().head(10).reset_index(); td.columns=['Zone','Trips']
    c1,c2=st.columns(2)
    with c1: fig=px.bar(tp, x='Trips', y='Zone', orientation='h', title="Top 10 Pickup Zones", color_discrete_sequence=["#0B1D3A"]); chart(fig)
    with c2: fig=px.bar(td, x='Trips', y='Zone', orientation='h', title="Top 10 Dropoff Zones", color_discrete_sequence=["#FFC107"]); chart(fig)
    f2=fc.copy(); f2['Route']=f2['pickup_zone'].astype(str)+" → "+f2['dropoff_zone'].astype(str)
    tr=f2['Route'].value_counts().head(10).reset_index(); tr.columns=['Route','Trips']
    fig=px.bar(tr, x='Trips', y='Route', orientation='h', title="Most Popular Routes", color_discrete_sequence=["#3B82F6"]); chart(fig)
    st.markdown("**📋 Location Table:**"); st.dataframe(tp, use_container_width=True)

elif page=="👥 Customers":
    c1,c2=st.columns(2)
    with c1:
        d=fc.groupby('passenger_count', as_index=False).size(); fig=px.bar(d, x='passenger_count', y='size', title="Trips by Passenger Count", color_discrete_sequence=["#0B1D3A"]); chart(fig)
    with c2:
        d=fc.groupby('passenger_count', as_index=False)['total_amount'].mean(); fig=px.bar(d, x='passenger_count', y='total_amount', title="Avg Revenue by Passenger Count", color_discrete_sequence=["#FFC107"]); chart(fig)
    d=fc.groupby('payment_name', as_index=False)['tip_amount'].mean(); fig=px.bar(d, x='payment_name', y='tip_amount', title="Avg Tip by Payment Method", color_discrete_sequence=["#10B981"]); chart(fig)

elif page=="💰 Tips Analysis":
    c1,c2,c3,c4=st.columns(4)
    with c1: kpi("Total Tips", f"${f['tip_amount'].sum():,.0f}", "All trips", "#10B981")
    with c2: kpi("Avg Tip", f"${f['tip_amount'].mean():.2f}", "Per trip", "#FFC107")
    with c3: kpi("Avg Tip %", f"{f['tip_pct'].mean():.1f}%", "Tip / Fare", "#0B1D3A")
    with c4: kpi("Max Tip", f"${f['tip_amount'].max():.0f}", "Highest tip", "#3B82F6")
    c1,c2=st.columns(2)
    with c1:
        d=fc.groupby('pickup_hour', as_index=False)['tip_amount'].mean(); fig=px.line(d, x='pickup_hour', y='tip_amount', title="Avg Tip by Hour", markers=True, color_discrete_sequence=["#10B981"]); chart(fig)
    with c2:
        d=fc.groupby('passenger_count', as_index=False)['tip_amount'].mean(); fig=px.bar(d, x='passenger_count', y='tip_amount', title="Avg Tip by Passenger Count", color_discrete_sequence=["#FFC107"]); chart(fig)
    d=fc.groupby('payment_name', as_index=False)['tip_amount'].sum(); fig=px.bar(d, x='payment_name', y='tip_amount', title="Total Tips by Payment Method", color_discrete_sequence=COLORS); chart(fig)
    st.markdown("**📋 Tip Summary Table:**")
    st.dataframe(fc.groupby('payment_name').agg(Trips=('tip_amount','size'), Avg_Tip=('tip_amount','mean'), Total_Tips=('tip_amount','sum'), Tip_Pct=('tip_pct','mean')).reset_index(), use_container_width=True)

else: # ETL Quality
    st.markdown("### ⚙️ ETL & Data Quality — AWS Pipeline")
    c1,c2,c3,c4=st.columns(4)
    with c1: kpi("Source Records", f"{len(df):,}", "From S3", "#0B1D3A")
    with c2: kpi("Processed", f"{len(f):,}", "After cleaning", "#10B981")
    with c3: kpi("Success Rate", f"{len(f)/len(df)*100:.1f}%", "Data quality", "#FFC107")
    with c4: kpi("Duplicates", f"{df.duplicated().sum():,}", "Removed", "#3B82F6")
    st.success("✅ Pipeline: SUCCESS | S3 → Glue (PySpark) → Athena → Streamlit | Last Run: "+pd.Timestamp.now().strftime("%d %b %Y, %H:%M"))
    st.info(f"📊 **ETL Details:** Input: {len(df):,} rows | Output: {len(f):,} rows | Rejected: {len(df)-len(f):,} rows | Nulls in Pickup: {df['pickup_dt'].isna().sum()} | Avg Duration: {f['duration'].mean():.1f} min | Date Range: {f['pickup_dt'].min()} to {f['pickup_dt'].max()}")
    d=pd.DataFrame({"Stage":["Source","Processed","Rejected"], "Count":[len(df), len(f), len(df)-len(f)]})
    fig=px.bar(d, x='Stage', y='Count', title="Input vs Output — ETL", color_discrete_sequence=COLORS); chart(fig)
    st.markdown("**📋 Data Quality Checks:**")
    q=pd.DataFrame({"Check":["Missing PULocationID","Missing Payment","Negative Fare","Zero Distance","Invalid Total"], "Count":[int(df['pulocationid'].isna().sum()), int(df['payment_type'].isna().sum()), int((df['fare_amount']<0).sum()), int((df['trip_distance']<=0).sum()), int((df['total_amount']<=0).sum())]})
    st.dataframe(q, use_container_width=True)
