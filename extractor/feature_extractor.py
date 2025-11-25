# extractor/feature_extractor.py
import pandas as pd
import numpy as np
from collections import defaultdict
import os, sys,pathlib

def byte_entropy(data: bytes):
    if not data:
        return 0.0
    probs = [data.count(c)/len(data) for c in set(data)]
    ent = -sum(p * np.log2(p) for p in probs)
    return float(ent)

def packet_features(df_packets):
    df = df_packets.copy()
    df['hour'] = pd.to_datetime(df['timestamp'], unit='s').dt.hour
    df['is_tcp'] = df['proto'].astype(str).str.contains('TCP', na=False).astype(int)
    df['is_udp'] = df['proto'].astype(str).str.contains('UDP', na=False).astype(int)
    df['flag_SYN'] = df['flags'].astype(str).str.contains('S', na=False).astype(int)
    df['flag_ACK'] = df['flags'].astype(str).str.contains('A', na=False).astype(int)
    df['payload_entropy'] = df['raw'].apply(lambda b: byte_entropy(b) if isinstance(b, (bytes,bytearray)) else 0)
    return df

def aggregate_flows(df_packets):
    flows = defaultdict(lambda: {'bytes':0, 'pkts':0, 'start':None, 'end':None})
    for _, row in df_packets.iterrows():
        key = (row.get('src'), row.get('dst'), row.get('sport'), row.get('dport'), row.get('proto'))
        f = flows[key]
        f['bytes'] += int(row.get('length') or 0)
        f['pkts'] += 1
        if f['start'] is None or float(row.get('timestamp') or 0) < f['start']:
            f['start'] = float(row.get('timestamp') or 0)
        if f['end'] is None or float(row.get('timestamp') or 0) > f['end']:
            f['end'] = float(row.get('timestamp') or 0)
    out = []
    for k,v in flows.items():
        duration = max(1.0, (v['end'] - v['start']) if (v['end'] and v['start']) else 1.0)
        out.append({
            'src':k[0],'dst':k[1],'sport':k[2],'dport':k[3],'proto':k[4],
            'bytes':v['bytes'],'pkts':v['pkts'],'bps': v['bytes']/duration,
            'pps': v['pkts']/duration
        })
    return pd.DataFrame(out)

if __name__ == '__main__':
    # Simple CLI to convert CSVs in data/raw to aggregated features in data/processed
    raw_dir = Path = pathlib.Path(__file__).resolve().parents[1] / 'data' / 'raw'
    out_dir = Path.parents[1] / 'data' / 'processed' if False else pathlib.Path(__file__).resolve().parents[1] / 'data' / 'processed'
    out_dir.mkdir(parents=True, exist_ok=True)
    all_csv = sorted(raw_dir.glob('*.csv'))
    if not all_csv:
        print('No raw CSVs found in', raw_dir)
        sys.exit(0)
    df_all = pd.concat([pd.read_csv(p) for p in all_csv], ignore_index=True)
    # ensure raw column is bytes if present
    if 'raw' in df_all.columns:
        df_all['raw'] = df_all['raw'].apply(lambda x: x.encode('utf-8') if isinstance(x, str) else b'')
    pkts = packet_features(df_all)
    flows = aggregate_flows(pkts)
    flows.to_parquet(out_dir / 'features.parquet', index=False)
    print('Wrote features to', out_dir / 'features.parquet')
