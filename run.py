from src.dashboard_data import run_benchmark
if __name__=="__main__":
 r=run_benchmark()
 print("Food Delivery Tracker dashboard data pipeline")
 print(f"Records: {r['records']:,} | Delivered sales: INR {r['kpis']['total_sales']:,.2f}")
 print(f"Median generation: {r['median_generation_seconds']:.4f}s")
 print(f"Median validation + aggregation: {r['median_validation_aggregation_seconds']:.4f}s")
 print(f"Median total: {r['median_total_seconds']:.4f}s")
 print("Data and benchmark report saved in data/")
