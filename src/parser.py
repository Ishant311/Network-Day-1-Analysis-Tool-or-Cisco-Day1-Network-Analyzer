import re
import os

def parse_config(file_path):
    """
    Parse a Cisco-style config file and extract:
    - Hostname
    - Interfaces (name, ip, mask, bandwidth, mtu)
    - Routing protocols
    """
    data = {
        "hostname": None,
        "interfaces": [],
        "protocols": []
    }

    current_iface = None

    with open(file_path, "r") as f:
        lines = f.readlines()

    for line in lines:
        line = line.strip()

        # Hostname
        if line.startswith("hostname"):
            data["hostname"] = line.split()[1]

        # Interface
        elif line.startswith("interface"):
            current_iface = {"name": line.split()[1]}
            data["interfaces"].append(current_iface)

        # IP address inside interface
        elif line.startswith("ip address") and current_iface:
            parts = line.split()
            current_iface["ip"] = parts[2]
            current_iface["mask"] = parts[3]

        # Bandwidth inside interface
        elif line.startswith("bandwidth") and current_iface:
            current_iface["bandwidth"] = int(line.split()[1])

        # MTU inside interface
        elif line.startswith("mtu") and current_iface:
            current_iface["mtu"] = int(line.split()[1])

        # Routing protocol
        elif line.startswith("router"):
            proto = line.split()[1]
            data["protocols"].append(proto)

    return data


def parse_all_configs(config_dir="../configs"):
    """
    Parse all config files in the given directory.
    Returns a dict with router hostname as key.
    """
    all_configs = {}
    for file in os.listdir(config_dir):
        if file.endswith(".dump"):
            file_path = os.path.join(config_dir, file)
            parsed = parse_config(file_path)
            all_configs[parsed["hostname"]] = parsed
    return all_configs


# if __name__ == "__main__":
#     configs = parse_all_configs("../configs")
#     for router, details in configs.items():
#         print(f"\nRouter: {router}")
#         print(details)
