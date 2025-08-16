import time
import argparse
import json
from parser import parse_all_configs
from topology import build_topology
from validation import validate_network
from load_balancer import analyze_link_utilization
from simulation import NetworkSimulation
from report import generate_pdf_report


def load_traffic_matrix(file_path):
    """Load traffic matrix from JSON file and convert keys into tuples."""
    with open(file_path, "r") as f:
        raw = json.load(f)

    traffic_matrix = {}
    for key, value in raw.items():
        src, dst = key.split("-")
        traffic_matrix[(src, dst)] = value
    return traffic_matrix


def main():
    parser = argparse.ArgumentParser(description="Network Day-1 Analysis Tool")
    parser.add_argument("--configs", type=str, required=True, help="Path to router configs folder")
    parser.add_argument("--traffic", type=str, required=True, help="Path to traffic matrix JSON file")
    parser.add_argument("--output", type=str, default="report.pdf", help="Output PDF filename")
    args = parser.parse_args()

    print("🚀 Starting Network Analysis Project...")

    # 1. Parse configs
    print("\n[STEP 1] Parsing configs...")
    configs = parse_all_configs(args.configs)
    print(f" Routers found: {list(configs.keys())}")

    # 2. Build topology
    print("\n[STEP 2] Building topology...")
    G = build_topology(configs)

    # 3. Validation
    print("\n[STEP 3] Running validation...")
    validation_results = validate_network(configs, G)
    for v in validation_results:
        print(" ", v)

    # 4. Simulation
    print("\n[STEP 4] Running Day-1 Simulation...")
    sim = NetworkSimulation(configs, G)
    sim.start()
    time.sleep(5)
    sim_adjacencies = {r.name: r.adjacency for r in sim.routers.values()}
    sim.stop()

    # 5. Load Balancer
    print("\n[STEP 5] Load Balancer Analysis...")
    traffic_matrix = load_traffic_matrix(args.traffic)
    lb_results = analyze_link_utilization(G, traffic_matrix)
    for lb in lb_results:
        print(" ", lb)

    # 6. Report
    print("\n[STEP 6] Generating PDF report...")
    generate_pdf_report(configs, G, validation_results, lb_results, sim_adjacencies, output=args.output)

    print(f"\n✅ All steps complete! Report saved as {args.output}")


if __name__ == "__main__":
    main()
