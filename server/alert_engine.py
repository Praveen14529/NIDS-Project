# server/alert_engine.py
import time, joblib, pandas as pd, os
from pathlib import Path
from block_ip import block_ip

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data" / "processed" / "features.parquet"
MODEL_PATH = BASE / "ml" / "model_rf.joblib"
SCALER_PATH = BASE / "ml" / "scaler.joblib"
AE_PATH = BASE / "ml" / "autoencoder.joblib"

ALERTS_LOG = BASE / "data" / "alerts.log"

# config
SCORE_INTERVAL = 5  # seconds
AUTO_BLOCK = False   # set True to enable blocking

def load_models():
    print("Loading models...")
    rf = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)
    ae = joblib.load(AE_PATH)
    return rf, scaler, ae

def is_anomalous(ae, scaler, row):
    # reconstruction error
    X = scaler.transform([row])
    recon = ae.predict(X)
    mse = ((X - recon)**2).mean()
    return float(mse)

def process():
    if not MODEL_PATH.exists():
        print("Train model first.")
        return
    rf, scaler, ae = load_models()
    seen = set()
    while True:
        if DATA.exists():
            try:
                df = pd.read_parquet(DATA)
            except Exception as e:
                print("reading error:", e)
                time.sleep(SCORE_INTERVAL)
                continue
            # consider the last N flows
            for idx, row in df.iterrows():
                key = (row.get('src',None), row.get('dst',None), row.get('sport',None), row.get('dport',None))
                if key in seen:
                    continue
                seen.add(key)
                # prepare numeric vector (using same feature order as training)
                _, features = __import__('ml.preprocess').preprocess_prepare_for_worker(row) if False else (None,None)
                # easier: load full preprocessed df and use the row slice
            # simpler approach: classify entire df at once
            X = df.drop(columns=['label']) if 'label' in df.columns else df
            Xs = scaler.transform(X)
            preds = rf.predict(Xs)
            # autoencoder anomaly scores
            recon_errors = []
            for i in range(len(Xs)):
                recon = ae.predict([Xs[i]])
                mse = ((Xs[i] - recon[0])**2).mean()
                recon_errors.append(mse)
            # log alerts where model says attack OR recon_error high
            for i,p in enumerate(preds):
                if p != 'normal' or recon_errors[i] > 0.5:  # threshold tuneable
                    src = df.iloc[i].get('src','')
                    dst = df.iloc[i].get('dst','')
                    dport = df.iloc[i].get('dport','')
                    label = p
                    score = recon_errors[i]
                    log = f"{time.ctime()} ALERT src={src} dst={dst} dport={dport} label={label} recon={score}\n"
                    ALERTS_LOG.parent.mkdir(parents=True, exist_ok=True)
                    with open(ALERTS_LOG, 'a') as f:
                        f.write(log)
                    print(log.strip())
                    # optional auto-block
                    if AUTO_BLOCK and src:
                        block_ip(src)
        time.sleep(SCORE_INTERVAL)

if __name__=='__main__':
    process()
