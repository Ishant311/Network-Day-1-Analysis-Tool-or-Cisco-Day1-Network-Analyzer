import os
import time
import matplotlib.pyplot as plt
import networkx as nx
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4

from parser import parse_all_configs
from topology import build_topology
from validation import validate_network
from load_balancer import analyze_link_utilization
from simulation import NetworkSimulation


def save_topology_graph(G, output="topology.png"):
    """Draw topology graph and save as PNG."""
    plt.figure(figsize=(6, 4))
    pos = nx.spring_layout(G, seed=42)
    nx.draw(G, pos, with_labels=True, node_size=2000, node_color="lightblue", font_size=10, font_weight="bold")
    nx.draw_networkx_edges(G, pos, width=2, edge_color="gray")
    plt.title("Network Topology")
    plt.savefig(output, format="PNG")
    plt.close()
    return output


def generate_pdf_report(configs, G, validation_results, lb_results, sim_adjacencies, output="report.pdf"):
    """Generate a professional PDF report with topology + results."""
    doc = SimpleDocTemplate(output, pagesize=A4)
    styles = getSampleStyleSheet()
    flowables = []

    # Title
    flowables.append(Paragraph("<b>Day-1 Network Report</b>", styles["Title"]))
    flowables.append(Spacer(1, 20))

    # Topology Section
    flowables.append(Paragraph("<b>Topology</b>", styles["Heading2"]))
    flowables.append(Paragraph(f"Routers: {list(G.nodes())}", styles["Normal"]))
    flowables.append(Paragraph(f"Links: {list(G.edges())}", styles["Normal"]))
    flowables.append(Spacer(1, 10))

    # Save and insert topology graph
    topo_img = save_topology_graph(G)
    flowables.append(Image(topo_img, width=400, height=300))
    flowables.append(Spacer(1, 20))

    # Validation Section
    flowables.append(Paragraph("<b>Validation Results</b>", styles["Heading2"]))
    if validation_results:
        for v in validation_results:
            flowables.append(Paragraph(v, styles["Normal"]))
    else:
        flowables.append(Paragraph("✅ No major validation errors found.", styles["Normal"]))
    flowables.append(Spacer(1, 20))

    # Load Balancer Section
    flowables.append(Paragraph("<b>Load Balancer Recommendations</b>", styles["Heading2"]))
    for lb in lb_results:
        flowables.append(Paragraph(lb, styles["Normal"]))
    flowables.append(Spacer(1, 20))

    # Simulation Section
    flowables.append(Paragraph("<b>Simulation Adjacencies (OSPF)</b>", styles["Heading2"]))
    for r, adj in sim_adjacencies.items():
        flowables.append(Paragraph(f"{r}: {list(adj)}", styles["Normal"]))
    flowables.append(Spacer(1, 20))

    # Build PDF
    doc.build(flowables)
    print(f"[REPORT] PDF generated: {output}")


# # if __name__ == "__main__":
#     # Parse configs & build topology
#     configs = parse_all_configs("../configs")
#     G = build_topology(configs)

#     # Validation
#     validation_results = validate_network(configs, G)

#     # Load Balancing Example
#     traffic_matrix = {
#         ("R1", "R2"): {"demand": 60000, "app": "Video"},
#         ("R2", "R3"): {"demand": 20000, "app": "Browsing"},
#         ("R1", "R3"): {"demand": 80000, "app": "Backup"},
#     }
#     lb_results = analyze_link_utilization(G, traffic_matrix)

#     # Run short Simulation
#     sim = NetworkSimulation(configs, G)
#     sim.start()
#     time.sleep(5)
#     sim_adjacencies = {r.name: r.adjacency for r in sim.routers.values()}
#     sim.stop()

#     # Generate PDF report
#     generate_pdf_report(configs, G, validation_results, lb_results, sim_adjacencies)
