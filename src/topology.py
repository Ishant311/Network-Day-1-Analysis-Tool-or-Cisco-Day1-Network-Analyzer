import ipaddress
import networkx as nx
import matplotlib.pyplot as plt
from parser import parse_all_configs




def ip_to_network(ip, mask):
    """Convert IP + mask to a network object"""
    try:
        return ipaddress.ip_network(f"{ip}/{mask}", strict=False)
    except ValueError:
        return None


def build_topology(configs):
    G = nx.Graph()
    network_map = {}

    # Step 1: Add routers as nodes and collect subnets
    for router, details in configs.items():
        G.add_node(router, protocols=details["protocols"])
        for iface in details["interfaces"]:
            net = ip_to_network(iface.get("ip"), iface.get("mask"))
            if not net:
                continue
            network_map.setdefault(str(net), []).append(
                (router, iface.get("bandwidth", 0))
            )

    # Step 2: For each network, connect all routers that share it
    for subnet, routers in network_map.items():
        if len(routers) > 1:  # at least 2 routers share the subnet
            for i in range(len(routers)):
                for j in range(i + 1, len(routers)):
                    r1, bw1 = routers[i]
                    r2, bw2 = routers[j]
                    bw = min(bw1, bw2)  # bottleneck link
                    G.add_edge(r1, r2, subnet=subnet, bandwidth=bw)

    return G



def draw_topology(G):
    """
    Draw the topology using matplotlib.
    """
    pos = nx.spring_layout(G)  # auto layout
    nx.draw(G, pos, with_labels=True, node_color="lightblue",
            node_size=2000, font_size=10, font_weight="bold")

    # Draw edge labels (bandwidth + subnet)
    edge_labels = {
        (u, v): f"{d['subnet']} | {d['bandwidth']} kbps"
        for u, v, d in G.edges(data=True)
    }
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=8)

    plt.show()


# if __name__ == "__main__":
#     configs = parse_all_configs("../configs")
#     G = build_topology(configs)

#     print("\nRouters:", G.nodes())
#     print("Links:", G.edges(data=True))

#     draw_topology(G)
