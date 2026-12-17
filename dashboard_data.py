import json,time,statistics
from pathlib import Path
import numpy as np
import pandas as pd
REQUIRED={"order_id","order_date","customer_id","city","restaurant_type","restaurant_name","order_value","delivery_minutes","order_status","payment_method","items_count"}
def generate_orders(n,seed,start="2024-01-01",end="2025-12-31"):
 if not isinstance(n,int) or n<100: raise ValueError("n_records must be an integer >= 100")
 a=pd.Timestamp(start); b=pd.Timestamp(end)
 if b<a: raise ValueError("end_date must be on or after start_date")
 r=np.random.default_rng(seed); dates=a+pd.to_timedelta(r.integers(0,(b-a).days+1,n),unit="D")
 cities=["Hyderabad","Vijayawada","Visakhapatnam","Kakinada","Rajahmundry"]
 types=["Quick Service","Casual Dining","Cafe","Cloud Kitchen"]
 city=r.choice(cities,n); typ=r.choice(types,n); items=r.integers(1,8,n)
 value=(items*r.uniform(90,240,n)+r.normal(0,35,n)).clip(60,2500)
 delivery=(18+r.gamma(2.2,7,n)+r.normal(0,3,n)).clip(10,100)
 names=np.array([r.choice({"Quick Service":["Quick Bite","Burger Hub"],"Casual Dining":["Spice Garden","Family Table"],"Cafe":["Bean House","Cafe Corner"],"Cloud Kitchen":["Cloud Meals","Box Kitchen"]}[t]) for t in typ])
 return pd.DataFrame({"order_id":np.arange(1,n+1),"order_date":dates,"customer_id":r.integers(10001,25001,n),"city":city,"restaurant_type":typ,"restaurant_name":names,"order_value":value.round(2),"delivery_minutes":delivery.round(1),"order_status":r.choice(["Delivered","Cancelled","Refunded"],n,p=[.91,.06,.03]),"payment_method":r.choice(["UPI","Card","Cash","Wallet"],n),"items_count":items})
def validate_orders(df):
 if df.empty: raise ValueError("Orders data is empty")
 miss=REQUIRED-set(df.columns)
 if miss: raise ValueError(f"Missing required columns: {sorted(miss)}")
 if df.order_id.isna().any() or df.order_id.duplicated().any(): raise ValueError("order_id must be non-null and unique")
 if pd.to_datetime(df.order_date,errors="coerce").isna().any(): raise ValueError("order_date contains invalid dates")
 for c in ["order_value","delivery_minutes","items_count"]:
  x=pd.to_numeric(df[c],errors="coerce")
  if x.isna().any() or not np.isfinite(x).all() or (x<0).any(): raise ValueError(f"{c} must be finite and non-negative")
 if (df.order_value<=0).any() or (df.delivery_minutes<=0).any() or (df.items_count<1).any(): raise ValueError("order_value and delivery_minutes must be >0; items_count must be >=1")
 for c in ["city","restaurant_type","restaurant_name","order_status","payment_method"]:
  if df[c].isna().any() or (df[c].astype(str).str.strip()=="").any(): raise ValueError(f"{c} cannot be blank")
def prepare_dashboard_data(df):
 validate_orders(df); d=df.copy(); d["order_date"]=pd.to_datetime(d.order_date); done=d[d.order_status=="Delivered"]
 monthly=done.assign(month=done.order_date.dt.to_period("M").dt.to_timestamp()).groupby("month",as_index=False).agg(sales=("order_value","sum"),orders=("order_id","count"))
 city=done.groupby("city",as_index=False).agg(sales=("order_value","sum"),orders=("order_id","count")).sort_values("sales",ascending=False)
 types=done.groupby("restaurant_type",as_index=False).agg(sales=("order_value","sum"),orders=("order_id","count"))
 top=done.groupby("restaurant_name",as_index=False).agg(sales=("order_value","sum"),orders=("order_id","count")).sort_values("sales",ascending=False).head(10)
 k={"total_orders":len(d),"delivered_orders":len(done),"total_sales":float(done.order_value.sum()),"average_order_value":float(done.order_value.mean()) if len(done) else 0.0,"average_delivery_minutes":float(done.delivery_minutes.mean()) if len(done) else 0.0}
 return {"data":d,"kpis":k,"monthly":monthly,"city":city,"types":types,"top":top}
def run_benchmark(path="config/settings.json"):
 c=json.loads(Path(path).read_text()); records=[]; last=None
 for i in range(c["benchmark_repeats"]):
  t=time.perf_counter(); d=generate_orders(c["n_records"],c["random_seed"]+i,c["start_date"],c["end_date"]); gen=time.perf_counter()-t
  t=time.perf_counter(); result=prepare_dashboard_data(d); agg=time.perf_counter()-t
  records.append({"generation_seconds":gen,"validation_aggregation_seconds":agg,"total_seconds":gen+agg}); last=d
 out=Path(c["output_dir"]); out.mkdir(exist_ok=True,parents=True); last.to_csv(out/"food_delivery_orders.csv",index=False)
 kpis=prepare_dashboard_data(last)["kpis"]
 report={"records":len(last),"kpis":kpis,"timings":records,"median_generation_seconds":statistics.median(x["generation_seconds"] for x in records),"median_validation_aggregation_seconds":statistics.median(x["validation_aggregation_seconds"] for x in records),"median_total_seconds":statistics.median(x["total_seconds"] for x in records),"note":"Synthetic local benchmark; excludes Streamlit/browser rendering."}
 (out/"benchmark_report.json").write_text(json.dumps(report,indent=2)); return report
