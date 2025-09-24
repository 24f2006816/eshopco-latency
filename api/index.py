from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import numpy as np
import json
from pathlib import Path

app = FastAPI()

# Allow POST from any origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["POST"],
    allow_headers=["*"],
)

# Load telemetry data from root
with open(Path(__file__).parent.parent / "q-vercel-latency.json") as f:
    telemetry = pd.DataFrame(json.load(f))

@app.post("/")
async def check_latency(req: Request):
    body = await req.json()
    regions = body.get("regions", [])
    threshold = body.get("threshold_ms", 180)

    results = {}
    for region in regions:
        subset = telemetry[telemetry["region"] == region]
        if subset.empty:
            continue

        avg_latency = float(subset["latency_ms"].mean())
        p95_latency = float(np.percentile(subset["latency_ms"], 95))
        avg_uptime = float(subset["uptime_pct"].mean())
        breaches = int((subset["latency_ms"] > threshold).sum())

        results[region] = {
            "avg_latency": round(avg_latency, 2),
            "p95_latency": round(p95_latency, 2),
            "avg_uptime": round(avg_uptime, 3),
            "breaches": breaches,
        }

    return results
