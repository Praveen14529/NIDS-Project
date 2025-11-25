# ml/preprocess.py
import pandas as pd
import numpy as np
from pathlib import Path
import joblib

BASE = Path(__file__).resolve().parents[1]
PROC_DIR = BASE / "data" / "processed"
PROC_DIR.mkdir(parents=True, exist_ok=True)

ENCODER_PATH = BASE / "ml" / "encoders.joblib"

def ip_to_int(ip):
    try:
        parts = ip.split('.')
        parts = [int(p) for p in parts]
        return parts[0]<<24 | parts[1]<<16 | parts[2]<<8 | parts[3]
    except:
        return 0

def prepare(df):
    df = df.copy()
    # fill missing
    df['sport'] = pd.to_numeric(df.get('sport',0), errors='coerce').fillna(0).astype(int)
    df['dport'] = pd.to_numeric(df.get('dport',0), errors='coerce').fillna(0).astype(int)
    df['bytes'] = pd.to_numeric(df.get('bytes',0), errors='coerce').fillna(0)
    df['pkts'] = pd.to_numeric(df.get('pkts',0), errors='coerce').fillna(0)
    df['bps'] = pd.to_numeric(df.get('bps',0), errors='coerce').fillna(0)
    df['pps'] = pd.to_numeric(df.get('pps',0), errors='coerce').fillna(0)
    df['payload_entropy'] = pd.to_numeric(df.get('payload_entropy',0), errors='coerce').fillna(0)
    # flags to numeric bits
    df['flag_SYN'] = df.get('flags','').astype(str).str.contains('S').astype(int)
    df['flag_ACK'] = df.get('flags','').astype(str).str.contains('A').astype(int)
    # encode proto
    df['proto'] = df.get('proto','').astype(str).str.upper()
    proto_map = {'TCP':1,'UDP':2,'ICMP':3}
    df['proto_num'] = df['proto'].map(proto_map).fillna(0).astype(int)
    # convert IPs to ints
    df['src_int'] = df.get('src','').astype(str).apply(ip_to_int)
    df['dst_int'] = df.get('dst','').astype(str).apply(ip_to_int)
    # final feature set
    features = ['src_int','dst_int','sport','dport','proto_num','bytes','pkts','bps','pps','payload_entropy','flag_SYN','flag_ACK']
    return df, features

def save_processed(df, out_path):
    df.to_parquet(out_path, index=False)

if __name__=='__main__':
    # example usage reading synthetic dataset
    SYN = BASE / "data" / "synthetic" / "synthetic_dataset.parquet"
    if not SYN.exists():
        print("No synthetic dataset found. Run generator first.")
    else:
        df = pd.read_parquet(SYN)
        df_pre, features = prepare(df)
        out = BASE / "data" / "processed" / "features.parquet"
        out.parent.mkdir(parents=True, exist_ok=True)
        save_processed(df_pre[features+(['label'] if 'label' in df_pre.columns else [])], out)
        print("Saved processed features to:", out)
