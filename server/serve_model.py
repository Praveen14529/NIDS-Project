# server/serve_model.py
from flask import Flask, request, jsonify
import joblib, pandas as pd
from pathlib import Path
import numpy as np

BASE = Path(__file__).resolve().parents[1]
MODEL_PATH = BASE / "ml" / "model_rf.joblib"
SCALER_PATH = BASE / "ml" / "scaler.joblib"
AE_PATH = BASE / "ml" / "autoencoder.joblib"

print("Loading model from:", MODEL_PATH)
model = joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None
scaler = joblib.load(SCALER_PATH) if SCALER_PATH.exists() else None
ae = joblib.load(AE_PATH) if AE_PATH.exists() else None

app = Flask(__name__)

def ensure_features(df):
    # Use model.feature_names_in_ if present else fallback
    expected = None
    if hasattr(model, 'feature_names_in_'):
        expected = list(model.feature_names_in_)
    else:
        expected = list(df.columns)  # best-effort
    # Add missing
    for c in expected:
        if c not in df.columns:
            df[c] = 0
    df = df[expected]
    return df

@app.route("/score", methods=["POST"])
def score():
    if model is None:
        return jsonify({"error":"model not loaded"}), 500
    payload = request.get_json()
    df = pd.DataFrame([payload])
    df = ensure_features(df)
    # scale
    if scaler is not None:
        Xs = scaler.transform(df)
    else:
        Xs = df.values
    pred = model.predict(Xs)[0]
    proba = float(model.predict_proba(Xs).max()) if hasattr(model,'predict_proba') else 0.0
    # autoencoder recon error
    recon_err = None
    if ae is not None and scaler is not None:
        recon = ae.predict(Xs)
        recon_err = float(((Xs - recon)**2).mean())
    return jsonify({"prediction":str(pred), "confidence":proba, "recon_error":recon_err})

@app.route("/alert", methods=["POST"])
def alert():
    # Accepts {'src':..., 'dst':..., 'dport':..., 'action':'block'} and triggers block
    data = request.get_json()
    if data.get('action') == 'block':
        ip = data.get('ip')
        from server.block_ip import block_ip
        if ip:
            block_ip(ip)
            return jsonify({"status":"blocked", "ip":ip})
    return jsonify({"status":"ignored"})

if __name__=="__main__":
    app.run(host="0.0.0.0", port=5001)
