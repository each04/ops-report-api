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
    return {
        "received_week": data.week_name,
        "max_cpu": max_cpu,
        "avg_cpu": avg_cpu
    }

@app.get("/export-report")
def export_report():
    # 先把 report_store 裡的資料排版成 Markdown 文字
    week = report_store.get("week_name", "未提供")
    tickets = report_store.get("tickets", {})
    # 把字典轉成漂亮的 Markdown 條列
    ticket_lines = []
    for status, count in tickets.items():
        ticket_lines.append(f"- {status}: {count} 張")

    # 如果有資料就用換行接起來，沒有資料就顯示「- 無資料」
    tickets_text = "\n".join(ticket_lines) if ticket_lines else "- 無資料"

    metrics = report_store.get("metrics", {})

    content = f"""# 週報：{week}

## 1. 工單統計
{tickets_text}

## 2. 雲端 CPU 使用率
- 最高峰值 (Max): {metrics.get("max_cpu", "無資料")}%
- 平均使用率 (Avg): {metrics.get("avg_cpu", "無資料")}%
"""

    with open("weekly_report.md", "w", encoding="utf-8") as f:
        f.write(content)

        return {"message": "報告已生成", "data": report_store}