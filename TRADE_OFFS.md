# Trade-offs
CSV + pandas is simple but less scalable than a database. Streamlit accelerates dashboard delivery but offers less frontend control. Synthetic results are not actual business evidence. In-memory filtering works for 40k rows; larger datasets need database pushdown and pagination. Browser render latency is excluded from the benchmark. Cancellation rate changes with selected statuses.
