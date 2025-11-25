import streamlit as st
import pandas as pd
import requests
import time
from pathlib import Path
import sys

# -------------------------
# Path Setup
# -------------------------
BASE = Path(__file__).resolve().parents[1]
sys.path.append(str(BASE))

RAW_DIR = BASE / "data" / "raw"
PROCESSED = BASE / "data" / "processed" / "features.parquet"
ALERT_LOG = BASE / "data" / "alerts.log"

st.set_page_config(page_title="NIDS Dashboard", layout="wide")
st.title("🚨 NIDS Dashboard By Praveen")

# Sidebar controls
st.sidebar.header("Controls")
api_url = st.sidebar.text_input("ML Model API URL", "http://localhost:5001/score")
alert_api = st.sidebar.text_input("Alert Engine URL", "http://localhost:5001/alert")
auto_refresh = st.sidebar.checkbox("Auto-refresh alerts", value=True)


# ======================================================
# FAST TAIL READER (no large memory crashes)
# ======================================================
def read_tail(file, n=200):
    """Read last N lines from a log file safely."""
    if not file.exists():
        return ["(Log file not found)"]

    with open(file, "rb") as f:
        f.seek(0, 2)
        end = f.tell()
        size = 1024
        data = []

        while len(data) < n and f.tell() > 0:
            seek = max(f.tell() - size, 0)
            f.seek(seek)
            chunk = f.read(size).decode(errors="ignore")
            lines = chunk.split("\n")
            data = lines + data
            f.seek(seek)

        return data[-n:]


# ======================================================
# LOAD LATEST PACKET CSV
# ======================================================
def get_latest_csv():
    files = sorted(RAW_DIR.glob("*.csv"))
    return files[-1] if files else None


def load_last_packets(limit=50):
    csv_file = get_latest_csv()
    if not csv_file:
        return pd.DataFrame()

    total = sum(1 for _ in open(csv_file))
    skip = max(0, total - limit - 1)

    try:
        df = pd.read_csv(csv_file, skiprows=range(1, skip))
        return df.tail(limit)
    except:
        return pd.DataFrame()


# ======================================================
# UI Layout
# ======================================================
col1, col2 = st.columns([2, 1])

# ======================================================
# LEFT SIDE — LIVE PACKETS + ML DETECTION + BLOCK IP
# ======================================================
with col1:

    # ---------- Live Packets ----------
    st.subheader("📡 Live Packets (Latest 50)")

    df = load_last_packets(50)
    if df.empty:
        st.info("No packets yet. Start sniffer.")
    else:
        st.dataframe(df, height=350)

    # ---------- ML Detection ----------
    st.markdown("### 🔍 Run ML Detection on Last Packet")

    if st.button("Run ML Detection"):
        try:
            if PROCESSED.exists():
                pf = pd.read_parquet(PROCESSED)
                if "label" in pf.columns:
                    pf = pf.drop(columns=["label"])
                sample = pf.tail(1).to_dict(orient="records")[0]
            else:
                sample = {"bytes": 500, "pkts": 10, "bps": 100, "pps": 2}

            r = requests.post(api_url, json=sample, timeout=5)
            st.success(r.json())

        except Exception as e:
            st.error(f"Detection failed: {e}")

    # ---------- Block IP Button (Now Below ML Detection) ----------
    st.markdown("### 🛑 Block IP")

    ip = st.text_input("Enter IP to Block")

    if st.button("Block IP"):
        if not ip.strip():
            st.warning("Enter a valid IP.")
        else:
            try:
                r = requests.post(alert_api, json={"action": "block", "ip": ip})
                st.success(f"Blocked: {ip}")
            except Exception as e:
                st.error(f"Failed: {e}")


# ======================================================
# RIGHT SIDE — COLORED ALERTS
# ======================================================
with col2:
    st.subheader("🚨  Alerts (Last 200 Lines)")

    logs = read_tail(ALERT_LOG, 200)

    colored = ""
    for ln in logs:
        l = ln.lower()
        if "syn_flood" in l:
            colored += f"<p style='color:red; font-weight:bold;'>🛑 SYN FLOOD → {ln}</p>"
        elif "portscan" in l:
            colored += f"<p style='color:orange; font-weight:bold;'>⚠️ PORTSCAN → {ln}</p>"
        elif "block" in l:
            colored += f"<p style='color:#cc00ff; font-weight:bold;'>🚫 BLOCKED → {ln}</p>"
        elif "alert" in l:
            colored += f"<p style='color:#ffaa00;'>🔔 ALERT → {ln}</p>"
        else:
            colored += f"<p style='color:gray;'>ℹ️ {ln}</p>"

    st.markdown(colored, unsafe_allow_html=True)


# ======================================================
# AUTO REFRESH
# ======================================================
if auto_refresh:
    time.sleep(2)
    st.rerun()
