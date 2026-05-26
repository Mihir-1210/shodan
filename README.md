# Nexus Recon: High-Velocity OSINT & Asset Discovery Engine

Nexus Recon is a standalone, high-performance tactical asset discovery tool designed for defensive security auditing and bug bounty scope mapping. Built entirely in Python using an asynchronous networking architecture, it bypasses the need for costly, rate-limited public APIs by utilizing parallel DNS mass-resolution pipelines alongside passive OSINT harvesting layers. 

Designed with a sleek, dark cyberpunk graphical interface matching modern security operations centers, the tool maps out comprehensive corporate digital footprints at enterprise speed without freezing or stalling.

## ⚡ Features

* **High-Velocity Concurrent Resolution:** Powered by `asyncio` and `dns.asyncresolver` to safely execute up to 120 parallel lookups per batch queue, completing intensive scope tracking in seconds.
* **API-Keyless Intelligence Gathering:** Integrates robust web scraping modules to pull live infrastructure data blocks from active passive DNS channels (`Anubis`, `HackerTarget`).
* **Bulletproof Dynamic Wildcard Filtration:** Automatically fingerprints target name-servers to map out rotating Anycast/CDN round-robin IP pools, filtering out intrusive catch-all false positives.
* **Modern Thread-Safe UX/UI:** Designed with a striking tech palette (`#222831`, `#393E46`, `#00ADB5`, `#EEEEEE`) featuring a native asynchronous progress bar monitoring real-time execution states without blocking main thread interactions.
* **Bounty-Ready Logistics Drawer:** Clean single-cell data copying via inline hooks, instant newline-separated plain text (`.txt`) extraction for automated browser expansion extensions (e.g., Open Multiple URLs), and full structural object database mapping dumps (`.json`).

## 🛠️ Required Dependencies

* Python 3.10+
* `dnspython`
* `aiohttp`

## 🚀 Quick Start

```bash
# Clone the repository
git clone [https://github.com/your-username/nexus-recon.git](https://github.com/your-username/nexus-recon.git)

# Navigate to the project directory
cd nexus-recon

# Install requirements
pip install -r requirements.txt

# Run the platform
python shodan.py
