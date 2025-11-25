# ml/train_pipeline.py
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
import joblib
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPRegressor

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data" / "processed" / "features.parquet"
OUT_MODEL_RF = BASE / "ml" / "model_rf.joblib"
OUT_SCALER = BASE / "ml" / "scaler.joblib"
OUT_AE = BASE / "ml" / "autoencoder.joblib"

def train():
    df = pd.read_parquet(DATA)
    if 'label' not in df.columns:
        raise SystemExit("No label column found in features.parquet")
    X = df.drop(columns=['label'])
    y = df['label']
    # scale
    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)
    # train RF
    X_train, X_test, y_train, y_test = train_test_split(Xs, y, test_size=0.2, random_state=42, stratify=y)
    rf = RandomForestClassifier(n_estimators=200, n_jobs=-1, random_state=42)
    rf.fit(X_train, y_train)
    preds = rf.predict(X_test)
    print("RandomForest results:")
    print(classification_report(y_test, preds))
    # train simple autoencoder (MLP regressor) to reconstruct normal traffic only
    normal = df[df.label=='normal'].drop(columns=['label'])
    normal_scaled = scaler.transform(normal)
    # use MLPRegressor as autoencoder (shallow)
    ae = MLPRegressor(hidden_layer_sizes=(64,32,64), max_iter=300, random_state=42)
    ae.fit(normal_scaled, normal_scaled)
    # save
    joblib.dump(rf, OUT_MODEL_RF)
    joblib.dump(scaler, OUT_SCALER)
    joblib.dump(ae, OUT_AE)
    print("Saved RF, scaler, autoencoder to ml/")
    return rf, scaler, ae

if __name__=='__main__':
    train()
