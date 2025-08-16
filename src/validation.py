from collections import defaultdict
import networkx as nx
import ipaddress
from parser import parse_all_configs
from topology import build_topology


def check_duplicate_ips(configs):
    """
    Check if the same IP is used on multiple routers/interfaces.
    """
    ip_map = defaultdict(list)
    errors = []

    for router, details in configs.items():
        for iface in details["interfaces"]:
            ip = iface.get("ip")
            if ip:
                ip_map[ip].append(router)

    for ip, routers in ip_map.items():
        if len(routers) > 1:
            errors.append(f"❌ Duplicate IP {ip} found on routers {routers}")

    return errors



def check_mtu_mismatches(configs, G):
    """
    Check if MTU is mismatched on links.
    Matches interfaces correctly by checking if their IP belongs to the edge's subnet.
    """
    errors = []
    for u, v, data in G.edges(data=True):
        subnet = ipaddress.ip_network(data["subnet"])
        mtu_values = []

        # Check u's interfaces
        for iface in configs[u]["interfaces"]:
            if "ip" in iface:
                ip = ipaddress.ip_address(iface["ip"])
                if ip in subnet:
                    mtu_values.append(iface.get("mtu", 1500))

        # Check v's interfaces
        for iface in configs[v]["interfaces"]:
            if "ip" in iface:
                ip = ipaddress.ip_address(iface["ip"])
                if ip in subnet:
                    mtu_values.append(iface.get("mtu", 1500))

        # If both sides are present and MTUs differ → mismatch
        if len(mtu_values) == 2 and mtu_values[0] != mtu_values[1]:
            errors.append(
                f"❌ MTU mismatch on link {u} ↔ {v} in subnet {subnet}"
            )

    return errors



def check_loops(G):
    """
    Detect cycles in the network topology.
    """
    errors = []
    try:
        cycles = list(nx.find_cycle(G))
        if cycles:
            errors.append(f"⚠️ Network loop detected: {cycles}")
    except nx.NetworkXNoCycle:
        pass
    return errors


def validate_network(configs, G):
    """
    Run all validation checks.
    """
    errors = []
    errors.extend(check_duplicate_ips(configs))
    errors.extend(check_mtu_mismatches(configs, G))
    errors.extend(check_loops(G))

    if not errors:
        return ["✅ No major validation errors found."]
    return errors


# if __name__ == "__main__":
#     configs = parse_all_configs("../configs")
#     G = build_topology(configs)

#     results = validate_network(configs, G)
#     print("\n--- Validation Results ---")
#     for r in results:
#         print(r)
