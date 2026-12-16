from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

# 用來暫存各系統送進來的最新數據
report_store = {}

# 1. 專門給「工單系統」用的資料格式
class TicketData(BaseModel):
    week_name: str
    tickets: list[str]

# 2. 專門給「雲端平台」用的資料格式
class MetricData(BaseModel):
    week_name: str
    cpu_usages: list[float]

@app.get("/")
def read_root():
    return {"service": "Ops Report Automation", "status": "running"}

@app.post("/tickets")
def receive_tickets(data: TicketData):
    summary = {}
    for status in data.tickets:
        summary[status] = summary.get(status, 0) + 1

    # 把算好的工單統計存進暫存區
    report_store["week_name"] = data.week_name
    report_store["tickets"] = summary
    return {
        "received_week": data.week_name, 
        "total_tickets": len(data.tickets), 
        "status_summary": summary
        }

@app.post("/metrics")
def receive_metrics(data: MetricData):
    max_cpu = max(data.cpu_usages)
    avg_cpu = round(sum(data.cpu_usages) / len(data.cpu_usages), 1)
    report_store["metrics"] = {"max_cpu": max_cpu, "avg_cpu": avg_cpu}

@app.get("/export-report")
def export_report():
    with open("weekly_report.md", "w", encoding="utf-8") as f:
        return {"message": "報告已生成", "data": report_store}