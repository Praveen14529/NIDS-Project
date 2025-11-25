# sniffer/pcap_reader.py - simple pcap to CSV reader using pyshark (optional)
import pyshark
import pandas as pd
from pathlib import Path

def read_pcap(pcap_path, out_csv):
    cap = pyshark.FileCapture(str(pcap_path))
    rows = []
    for pkt in cap:
        try:
            row = {
                'timestamp': float(pkt.sniff_time.timestamp()),
                'src': getattr(pkt.ip, 'src', None),
                'dst': getattr(pkt.ip, 'dst', None),
                'proto': pkt.transport_layer,
                'length': int(pkt.length),
                'sport': getattr(pkt[pkt.transport_layer], 'srcport', None) if pkt.transport_layer else None,
                'dport': getattr(pkt[pkt.transport_layer], 'dstport', None) if pkt.transport_layer else None,
                'flags': getattr(pkt.tcp, 'flags', '') if hasattr(pkt, 'tcp') else ''
            }
            rows.append(row)
        except Exception:
            continue
    df = pd.DataFrame(rows)
    df.to_csv(out_csv, index=False)
    print('Saved', out_csv)

if __name__ == '__main__':
    import sys, pathlib
    if len(sys.argv) < 3:
        print('Usage: python pcap_reader.py input.pcap output.csv')
    else:
        read_pcap(sys.argv[1], sys.argv[2])
