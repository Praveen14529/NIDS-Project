# Intelligent Network Intrusion Detection System (NIDS)

This project contains a full scaffold for a NIDS: live packet capture, feature extraction,
ML training, a model server, and a Streamlit dashboard.

## Contents
- sniffer/: live capture scripts
- extractor/: feature extraction and flow aggregation
- ml/: training and evaluation scripts
- server/: model serving and optional blocking utilities
- dashboard/: Streamlit UI
- data/: place your pcaps and processed features here
- requirements.txt, Dockerfile, .env.example

## Quick start (developer)
1. Create virtualenv and install deps:

   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. Capture traffic (needs root):

   ```bash
   sudo python sniffer/packet_sniffer.py
   ```

3. Extract features (adjust paths if needed):

   ```bash
   python extractor/feature_extractor.py
   ```

4. Train model:

   ```bash
   python ml/train_model.py
   ```

5. Serve model:

   ```bash
   python server/serve_model.py
   ```

6. Run dashboard:

   ```bash
   streamlit run dashboard/app.py
   ```

## Warning
Running packet capture and iptables commands can affect your system. Use an isolated VM for testing.

⚠️ Disclaimer

This project is for educational, learning, and research purposes only.
Do NOT run it on networks you do not own or have permission to monitor.

Unauthorized packet sniffing is illegal.


🤝 Contributing

Pull requests and feature suggestions are welcome!

⭐ Support

If this project helped you, please give it a star ⭐ on GitHub — it motivates development!

👤 Author

Praveen Kumar
Cybersecurity & Network Security Enthusiast
