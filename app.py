import json
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
from src.dashboard_data import generate_orders,validate_orders
st.set_page_config(page_title="Food Delivery Tracker",page_icon="🍱",layout="wide")
st.title("🍱 Food Delivery Tracker")
st.caption("Historical sales and delivery analysis | Synthetic demonstration data")
@st.cache_data
def load_data():
 p=Path("data/food_delivery_orders.csv")
 if p.exists(): d=pd.read_csv(p,parse_dates=["order_date"])
 else:
  c=json.loads(Path("config/settings.json").read_text())
  d=generate_orders(c["n_records"],c["random_seed"],c["start_date"],c["end_date"])
 validate_orders(d); d["order_date"]=pd.to_datetime(d.order_date); return d
try: df=load_data()
except Exception as e: st.error(f"Unable to load data: {e}"); st.stop()
st.sidebar.header("Filters")
lo,hi=df.order_date.min().date(),df.order_date.max().date()
dates=st.sidebar.date_input("Order date range",(lo,hi),min_value=lo,max_value=hi)
cities=sorted(df.city.unique()); city_sel=st.sidebar.multiselect("City",cities,default=cities)
types=sorted(df.restaurant_type.unique()); type_sel=st.sidebar.multiselect("Restaurant type",types,default=types)
statuses=sorted(df.order_status.unique()); status_sel=st.sidebar.multiselect("Order status",statuses,default=["Delivered"])
if isinstance(dates,(tuple,list)) and len(dates)==2: start,end=dates
else: start=end=dates
f=df[(df.order_date.dt.date>=start)&(df.order_date.dt.date<=end)&df.city.isin(city_sel)&df.restaurant_type.isin(type_sel)&df.order_status.isin(status_sel)]
if f.empty: st.warning("No records match these filters. Change the filters."); st.stop()
deliv=f[f.order_status=="Delivered"]; sales=deliv.order_value.sum()
a,b,c,d=st.columns(4)
a.metric("Filtered orders",f"{len(f):,}"); b.metric("Delivered sales",f"₹{sales:,.0f}")
c.metric("Average order value",f"₹{deliv.order_value.mean():,.0f}" if len(deliv) else "₹0")
d.metric("Average delivery",f"{deliv.delivery_minutes.mean():.1f} min" if len(deliv) else "0 min")
st.caption(f"Showing {len(f):,} records | Cancellation rate: {(f.order_status=='Cancelled').mean()*100:.1f}%")
if deliv.empty: st.info("No delivered orders in this selection; sales charts are unavailable.")
else:
 m=deliv.assign(month=deliv.order_date.dt.to_period("M").dt.to_timestamp()).groupby("month",as_index=False).order_value.sum()
 x,y=st.columns(2)
 x.plotly_chart(px.line(m,x="month",y="order_value",markers=True,title="Monthly delivered sales"),use_container_width=True)
 city=deliv.groupby("city",as_index=False).order_value.sum().sort_values("order_value",ascending=False)
 y.plotly_chart(px.bar(city,x="city",y="order_value",title="Delivered sales by city"),use_container_width=True)
 x,y=st.columns(2)
 rt=deliv.groupby("restaurant_type",as_index=False).order_value.sum()
 x.plotly_chart(px.pie(rt,names="restaurant_type",values="order_value",title="Sales by restaurant type"),use_container_width=True)
 top=deliv.groupby("restaurant_name",as_index=False).order_value.sum().nlargest(10,"order_value")
 y.plotly_chart(px.bar(top,x="order_value",y="restaurant_name",orientation="h",title="Top 10 restaurants"),use_container_width=True)
st.subheader("Filtered order details")
st.dataframe(f.sort_values("order_date",ascending=False),use_container_width=True,hide_index=True)
st.download_button("Download filtered CSV",f.to_csv(index=False).encode("utf-8"),"food_delivery_filtered.csv","text/csv")
