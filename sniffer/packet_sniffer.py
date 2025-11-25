import scapy.all as scapy
import pandas as pd
from pathlib import Path
import time
import signal
import sys

class PacketSniffer:
    def __init__(self, flush_size=500):
        self.flush_size = flush_size
        self.buffer = []
        self.running = True
        
        base = Path(__file__).resolve().parents[1]
        self.raw_dir = base / "data" / "raw"
        self.raw_dir.mkdir(parents=True, exist_ok=True)

        self.file_path = self.raw_dir / f"packets_{int(time.time())}.csv"
        print(f"[+] Saving packets to: {self.file_path}")

        signal.signal(signal.SIGINT, self.stop)

    def stop(self, sig=None, frame=None):
        print("\n[!] Stopping sniffer… Final flush…")
        self.running = False
        self.flush_buffer()
        sys.exit(0)

    def flush_buffer(self):
        if not self.buffer:
            return
        df = pd.DataFrame(self.buffer)
        df.to_csv(self.file_path, mode="a", index=False, header=not self.file_path.exists())
        print(f"[+] Flushed {len(self.buffer)} packets → {self.file_path}")
        self.buffer = []

    def extract_ip(self, pkt):
        """safe IP extraction"""
        if pkt.haslayer(scapy.IP):
            return pkt[scapy.IP].src, pkt[scapy.IP].dst, "IPv4"
        elif pkt.haslayer(scapy.IPv6):
            return pkt[scapy.IPv6].src, pkt[scapy.IPv6].dst, "IPv6"
        else:
            return None, None, None

    def extract_ports(self, pkt):
        """safe port extraction"""
        sport = None
        dport = None
        
        if pkt.haslayer(scapy.TCP):
            sport = pkt[scapy.TCP].sport
            dport = pkt[scapy.TCP].dport
        elif pkt.haslayer(scapy.UDP):
            sport = pkt[scapy.UDP].sport
            dport = pkt[scapy.UDP].dport
        
        return sport, dport

    def extract_proto(self, pkt):
        """protocol name"""
        if pkt.haslayer(scapy.TCP):
            return "TCP"
        if pkt.haslayer(scapy.UDP):
            return "UDP"
        if pkt.haslayer(scapy.ICMP):
            return "ICMP"
        return "OTHER"

    def process_packet(self, pkt):
        try:
            src, dst, ip_ver = self.extract_ip(pkt)
            sport, dport = self.extract_ports(pkt)
            proto = self.extract_proto(pkt)
            
            row = {
                "timestamp": time.time(),
                "src": src,
                "dst": dst,
                "proto": proto,
                "sport": sport,
                "dport": dport,
                "length": len(pkt),
                "flags": pkt.sprintf("%TCP.flags%") if pkt.haslayer("TCP") else "",
            }

            self.buffer.append(row)

            if len(self.buffer) >= self.flush_size:
                self.flush_buffer()

        except Exception as e:
            print("[Error parsing packet]", e)

    def start(self):
        print("[+] Starting live capture… Press CTRL+C to stop.")
        scapy.sniff(prn=self.process_packet, store=False)

if __name__ == "__main__":
    PacketSniffer().start()
