\# 🔍 # 🔍 Home Lab Network Audit

Lightweight Python scripts to scan and verify active devices on my home network (`192.168.0.x`) across both **Linux/macOS** and **Windows**.

---

## 📂 Scripts in This Repo

| Script | Shell / OS | What It Does |
| :--- | :--- | :--- |
| **`network_ping.py`** | **Linux / macOS** (`bash` / `zsh`) | Scans `192.168.0.1–254` using Linux `ping` (`-c 1 -W 1`) and lists online IP addresses. |
| **`Powershellnetwork_ping.py`** | **Windows** (`PowerShell` / `CMD`) | Fast parallel scan using Windows `ping` (`-n 1`) + ARP table (`arp -a`) to list every active device's **IP Address** and **MAC Address**. |
