#!/bin/bash

echo "🚀 Starting Complete NIDS System..."

# Go to project folder
cd "$(dirname "$0")"

# -------------------------------------------
# 1) Activate virtual environment
# -------------------------------------------
echo "📌 Activating virtual environment..."
source venv/bin/activate 2>/dev/null || {
    echo "❌ venv not found. Creating new venv..."
    python3 -m venv venv
    source venv/bin/activate
}

# -------------------------------------------
# 2) Install all dependencies
# -------------------------------------------
echo "📦 Installing required packages..."
pip install -q pandas numpy scapy scikit-learn flask joblib streamlit plotly pyarrow

# -------------------------------------------
# 3) Generate synthetic dataset (if missing)
# -------------------------------------------
if [ ! -f data/synthetic/synthetic_dataset.parquet ]; then
    echo "📁 Generating synthetic dataset..."
    python3 data/synthetic/generate_synthetic.py
else
    echo "✔ Synthetic dataset already exists."
fi

# -------------------------------------------
# 4) Preprocess features (creates processed/features.parquet)
# -------------------------------------------
echo "⚙️ Running preprocessing..."
python3 ml/preprocess.py

# -------------------------------------------
# 5) Train ML model (if missing)
# -------------------------------------------
if [ ! -f ml/model_rf.joblib ]; then
    echo "🧠 Training ML model..."
    python3 ml/train_pipeline.py
else
    echo "✔ ML model already trained."
fi

# -------------------------------------------
# 6) Start Model Server (Flask)
# -------------------------------------------
echo "🔥 Starting Flask model server on port 5001..."
nohup python3 server/serve_model.py > logs_server.txt 2>&1 &
sleep 2

# -------------------------------------------
# 7) Start Alert Engine
# -------------------------------------------
echo "🚨 Starting Alert Engine..."
nohup python3 server/alert_engine.py > logs_alert.txt 2>&1 &
sleep 2

# -------------------------------------------
# 8) Start Sniffer (optional)
# -------------------------------------------
echo ""
read -p "📡 Start packet sniffer? (y/n): " snif

if [ "$snif" = "y" ]; then
    echo "📡 Starting sniffer (requires sudo)..."
    sudo python3 sniffer/packet_sniffer.py
else
    echo "⏭ Skipping sniffer."
fi

# -------------------------------------------
# 9) Start Dashboard
# -------------------------------------------
echo "📊 Starting Streamlit Dashboard on port 8501..."
streamlit run dashboard/app.py
