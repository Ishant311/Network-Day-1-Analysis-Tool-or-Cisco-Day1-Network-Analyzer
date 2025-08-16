import networkx as nx
from itertools import islice


def find_alternate_path(G, src, dst, exclude_path):
    """
    Find an alternate path different from exclude_path.
    Uses k-shortest simple paths and picks the first one that's different.
    """
    try:
        paths = nx.shortest_simple_paths(G, src, dst, weight="bandwidth")
        for p in islice(paths, 5):  # look at up to 5 possible paths
            if p != exclude_path:
                return p
    except nx.NetworkXNoPath:
        return None
    return None


def analyze_link_utilization(G, traffic_matrix):
    """
    Analyze if links can handle the required traffic.
    - G: NetworkX graph with edges having 'bandwidth'
    - traffic_matrix: dict { (src, dst): {"demand": int, "app": str} }
    Returns: list of recommendations
    """
    recommendations = []

    for (src, dst), traffic in traffic_matrix.items():
        demand = traffic["demand"]
        app = traffic["app"]

        try:
            # Primary path
            path = nx.shortest_path(G, src, dst, weight="bandwidth")
        except nx.NetworkXNoPath:
            recommendations.append(f"❌ No path from {src} to {dst}")
            continue

        # Bottleneck bandwidth
        min_bw = min(G[u][v]["bandwidth"] for u, v in zip(path[:-1], path[1:]))

        if demand > min_bw:
            recommendations.append(
                f"⚠️ Traffic demand {demand}kbps ({app}) from {src}→{dst} "
                f"exceeds link capacity {min_bw}kbps on path {path}"
            )

            # Alternate path check
            alt_path = find_alternate_path(G, src, dst, path)
            if alt_path:
                recommendations.append(
                    f"👉 Suggest using alternate path {alt_path} for low-priority traffic"
                )
            else:
                recommendations.append(
                    f"❌ No alternate path available for {src}→{dst}"
                )

        else:
            recommendations.append(
                f"✅ Demand {demand}kbps ({app}) from {src}→{dst} "
                f"fits in capacity {min_bw}kbps on path {path}"
            )

    return recommendations


# if __name__ == "__main__":
#     import parser, topology

#     configs = parser.parse_all_configs("../configs")
#     G = topology.build_topology(configs)

#     # Example traffic matrix
#     traffic_matrix = {
#         ("R1", "R2"): {"demand": 60000, "app": "Video"},
#         ("R2", "R3"): {"demand": 20000, "app": "Browsing"},
#         ("R1", "R3"): {"demand": 80000, "app": "Backup"},
#     }

#     results = analyze_link_utilization(G, traffic_matrix)
#     print("\n--- Load Balancer Recommendations ---")
#     for r in results:
#         print(r)
