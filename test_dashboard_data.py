import pandas as pd
import pytest
from src.dashboard_data import generate_orders,validate_orders,prepare_dashboard_data
def test_40000_rows(): assert len(generate_orders(40000,42))==40000
def test_kpis(): assert prepare_dashboard_data(generate_orders(200,42))["kpis"]["total_orders"]==200
def test_monthly_chart_data(): assert len(prepare_dashboard_data(generate_orders(200,42))["monthly"])>0
def test_empty_input():
 with pytest.raises(ValueError): validate_orders(pd.DataFrame())
def test_duplicate_id():
 d=generate_orders(100,42); d.loc[1,"order_id"]=d.loc[0,"order_id"]
 with pytest.raises(ValueError): validate_orders(d)
def test_invalid_date():
 d=generate_orders(100,42); d["order_date"]=d.order_date.astype("object"); d.loc[0,"order_date"]="bad"
 with pytest.raises(ValueError): validate_orders(d)
def test_negative_value():
 d=generate_orders(100,42); d.loc[0,"order_value"]=-3
 with pytest.raises(ValueError): validate_orders(d)
def test_zero_delivery():
 d=generate_orders(100,42); d.loc[0,"delivery_minutes"]=0
 with pytest.raises(ValueError): validate_orders(d)
def test_blank_city():
 d=generate_orders(100,42); d.loc[0,"city"]=""
 with pytest.raises(ValueError): validate_orders(d)
def test_bad_date_range():
 with pytest.raises(ValueError): generate_orders(100,42,"2025-01-01","2024-01-01")
