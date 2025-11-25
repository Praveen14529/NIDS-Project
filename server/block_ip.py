# server/block_ip.py
import subprocess, shlex, os
def block_ip(ip):
    # insert DROP rule in INPUT chain
    cmd = f"sudo iptables -I INPUT -s {ip} -j DROP"
    print("Running:", cmd)
    subprocess.run(shlex.split(cmd))
def unblock_ip(ip):
    cmd = f"sudo iptables -D INPUT -s {ip} -j DROP"
    print("Running:", cmd)
    subprocess.run(shlex.split(cmd))

if __name__=='__main__':
    print("block_ip.py helper. Use block_ip('1.2.3.4') with care (requires sudo).")
