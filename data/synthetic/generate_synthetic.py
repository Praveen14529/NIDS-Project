# data/synthetic/generate_synthetic.py
import pandas as pd
import numpy as np
from pathlib import Path
import random, os

OUT = Path(__file__).resolve().parent / "synthetic_dataset.parquet"
OUT.parent.mkdir(parents=True, exist_ok=True)

def gen_normal(n=2000):
    rows=[]
    for i in range(n):
        src=f"10.0.{random.randint(0,5)}.{random.randint(1,254)}"
        dst=f"10.0.{random.randint(6,10)}.{random.randint(1,254)}"
        sport=random.choice([80,443,53,123,random.randint(1024,65535)])
        dport=random.choice([80,443,53,22,random.randint(1024,65535)])
        bytes_len=random.randint(40,1500)
        pkts=random.randint(1,10)
        bps = bytes_len/ max(1, random.uniform(0.01, 2.0))
        pps = pkts / max(1, random.uniform(0.01, 2.0))
        proto=random.choice(["TCP","UDP","ICMP"])
        flags = random.choice(["S","A","PA",""]) if proto=="TCP" else ""
        entropy = random.uniform(0.1, 4.0)
        rows.append({'src':src,'dst':dst,'sport':sport,'dport':dport,'proto':proto,
                     'bytes':bytes_len,'pkts':pkts,'bps':bps,'pps':pps,'flags':flags,
                     'payload_entropy':entropy,'label':'normal'})
    return pd.DataFrame(rows)

def gen_portscan(n=200):
    rows=[]
    for i in range(n):
        src=f"192.168.1.{random.randint(2,250)}"
        dst=f"10.0.10.{random.randint(1,254)}"
        sport=random.randint(1024,65535)
        # scanning many dst ports → emulate as many small flows per src
        dport=random.randint(1,1024)
        bytes_len=random.randint(40,80)
        pkts=random.randint(1,3)
        bps = bytes_len / max(0.001, random.uniform(0.0005,0.05))
        pps = pkts / max(0.001, random.uniform(0.0005,0.05))
        proto="TCP"
        flags="S"
        entropy=random.uniform(0.0,1.5)
        rows.append({'src':src,'dst':dst,'sport':sport,'dport':dport,'proto':proto,
                     'bytes':bytes_len,'pkts':pkts,'bps':bps,'pps':pps,'flags':flags,
                     'payload_entropy':entropy,'label':'portscan'})
    return pd.DataFrame(rows)

def gen_syn_flood(n=200):
    rows=[]
    target="10.0.10.50"
    for i in range(n):
        src=f"203.0.{random.randint(1,254)}.{random.randint(1,254)}"
        dst=target
        sport=random.randint(1024,65535)
        dport=80
        bytes_len=random.randint(40,70)
        pkts=random.randint(20,200)
        bps = (bytes_len*pkts) / max(0.1, random.uniform(0.1,2.0))
        pps = pkts / max(0.1, random.uniform(0.1,2.0))
        proto="TCP"
        flags="S"
        entropy=random.uniform(0.0,1.0)
        rows.append({'src':src,'dst':dst,'sport':sport,'dport':dport,'proto':proto,
                     'bytes':bytes_len,'pkts':pkts,'bps':bps,'pps':pps,'flags':flags,
                     'payload_entropy':entropy,'label':'syn_flood'})
    return pd.DataFrame(rows)

if __name__=='__main__':
    normal = gen_normal(2500)
    scan = gen_portscan(800)
    syn = gen_syn_flood(800)
    df = pd.concat([normal, scan, syn], ignore_index=True).sample(frac=1.0).reset_index(drop=True)
    df.to_parquet(OUT, index=False)
    print("Synthetic dataset saved to:", OUT)
