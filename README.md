📡 Network Day-1 Analysis Project

This project is built for the Cisco VIP 2025 Networking Industry Problem Statement.
It automates Day-1 network validation, topology discovery, ARP/OSPF simulation, load balancing analysis, and generates a professional PDF report with a network diagram.

🚀 Features

Config Parsing → Extract hostname, interfaces, IPs, MTU, bandwidth, routing protocols.

Topology Discovery → Build network graph automatically from router configs.

Validation Checks → Detect:

❌ Duplicate IPs

❌ MTU mismatches

⚠️ Network loops

Simulation → Day-1 protocol behavior:

ARP requests & replies

OSPF Hello adjacency formation

Pause / Resume & Link fault injection

Load Balancer → Traffic demand analysis with alternate path suggestions.

Report Generation → Professional PDF report containing:

Network topology visualization

Validation results

Simulation adjacency table

Load balancing recommendations

📂 Project Structure
network_project/
│── configs/              # Router config files (.dump)
│── traffic.json          # Example traffic matrix
│── src/
│   ├── parser.py         # Parse Cisco-style configs
│   ├── topology.py       # Build network graph
│   ├── validation.py     # Validation checks
│   ├── simulation.py     # ARP + OSPF Hello simulation
│   ├── load_balancer.py  # Traffic demand analysis
│   ├── report.py         # Generate PDF report
│   └── main.py           # Main entrypoint
│── requirements.txt
│── README.md

⚙️ Installation

Clone the repo and navigate inside:

git clone <your_repo_url>
cd network_project


Install dependencies:

pip install -r requirements.txt

▶️ Usage
Example Router Configs (configs/R1.dump)
hostname R1
interface Gig0/0
 ip address 192.168.1.1 255.255.255.0
 bandwidth 100000
 mtu 1500
interface Gig0/1
 ip address 10.0.0.1 255.255.255.252
 bandwidth 50000
 mtu 1400
router ospf 1

Example Traffic File (traffic.json)
{
  "R1-R2": {"demand": 60000, "app": "Video"},
  "R2-R3": {"demand": 20000, "app": "Browsing"},
  "R1-R3": {"demand": 80000, "app": "Backup"}
}

Run the Full Pipeline
python src/main.py --configs configs/ --traffic traffic.json --output report.pdf


✅ This will:

Parse configs

Build topology

Run validation checks

Simulate ARP/OSPF packets

Analyze load balancing

Generate report.pdf with all results + topology graph

📊 Example Output (report.pdf)

Page 1 → Title + Topology graph

Page 2 → Validation results (IP conflicts, MTU mismatches, loops)

Page 3 → Load balancer recommendations

Page 4 → OSPF adjacencies & ARP logs

👨‍💻 Author

Developed by Ishant (Engineering Student, Chitkara University)
as part of Cisco VIP 2025 Networking Industry Problem Statement.