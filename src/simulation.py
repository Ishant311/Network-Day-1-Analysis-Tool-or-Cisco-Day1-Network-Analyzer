import threading
import queue
import time
import ipaddress
from parser import parse_all_configs
from topology import build_topology


class RouterThread(threading.Thread):
    def __init__(self, name, neighbors, link_queues, iface_ips):
        super().__init__()
        self.name = name
        self.neighbors = neighbors      # {neighbor_name: queue}
        self.link_queues = link_queues  # shared queues for all links
        self.iface_ips = iface_ips      # list of this router's IPs
        self.running = True
        self.paused = False
        self.adjacency = set()          # OSPF neighbors discovered

    def log(self, message):
        print(f"[{self.name}] {message}")

    def send_packet(self, neighbor, packet):
        if (self.name, neighbor) in self.link_queues:
            self.link_queues[(self.name, neighbor)].put(packet)

    def receive_packets(self):
        # Read from all incoming links
        for (src, dst), q in list(self.link_queues.items()):
            if dst == self.name:
                while not q.empty():
                    packet = q.get()
                    ptype, src_router = packet["type"], packet["src"]

                    if ptype == "OSPF_HELLO":
                        self.log(f"OSPF_HELLO received from {src_router}")
                        self.adjacency.add(src_router)

                    elif ptype == "ARP":
                        target_ip = packet["payload"]
                        if target_ip in self.iface_ips:
                            reply = {
                                "src": self.name,
                                "dst": src_router,
                                "type": "ARP_REPLY",
                                "payload": f"{target_ip} belongs to {self.name}",
                            }
                            self.send_packet(src_router, reply)

                    elif ptype == "ARP_REPLY":
                        self.log(f"ARP_REPLY: {packet['payload']}")

    def run(self):
        while self.running:
            if self.paused:
                time.sleep(1)
                continue

            # Send discovery hello packets (OSPF Hello)
            for neighbor in self.neighbors:
                packet = {
                    "src": self.name,
                    "dst": neighbor,
                    "type": "OSPF_HELLO",
                    "payload": "Hello!",
                }
                self.send_packet(neighbor, packet)

            # Simulate ARP requests (ask neighbors about random IPs)
            for neighbor in self.neighbors:
                if self.iface_ips:
                    target_ip = self.iface_ips[0]  # just pick one for demo
                    packet = {
                        "src": self.name,
                        "dst": neighbor,
                        "type": "ARP",
                        "payload": target_ip,
                    }
                    self.send_packet(neighbor, packet)

            # Receive any incoming packets
            self.receive_packets()
            time.sleep(2)

    def stop(self):
        self.running = False

    def pause(self):
        self.paused = True

    def resume(self):
        self.paused = False


class NetworkSimulation:
    def __init__(self, configs, G):
        self.configs = configs
        self.G = G
        self.routers = {}
        self.link_queues = {}

        # Create a queue for every bidirectional link
        for u, v in G.edges():
            self.link_queues[(u, v)] = queue.Queue()
            self.link_queues[(v, u)] = queue.Queue()

        # Create router threads
        for router in G.nodes():
            iface_ips = [iface["ip"] for iface in configs[router]["interfaces"] if "ip" in iface]
            neighbors = list(G.neighbors(router))
            r = RouterThread(router, neighbors, self.link_queues, iface_ips)
            self.routers[router] = r

    def start(self):
        for r in self.routers.values():
            r.start()

    def stop(self):
        for r in self.routers.values():
            r.stop()
        for r in self.routers.values():
            r.join()

    def pause(self):
        for r in self.routers.values():
            r.pause()

    def resume(self):
        for r in self.routers.values():
            r.resume()

    def inject_fault(self, r1, r2):
        """Disable a link between r1 and r2 (simulate link failure)."""
        if (r1, r2) in self.link_queues:
            del self.link_queues[(r1, r2)]
        if (r2, r1) in self.link_queues:
            del self.link_queues[(r2, r1)]
        print(f"[SIM] Link between {r1} and {r2} has failed.")


# if __name__ == "__main__":
#     configs = parse_all_configs("../configs")
#     G = build_topology(configs)

#     sim = NetworkSimulation(configs, G)
#     print("Starting Day-1 simulation...")
#     sim.start()

#     try:
#         time.sleep(6)
#         print("\n[SIM] Injecting fault: breaking R1-R2 link\n")
#         sim.inject_fault("R1", "R2")
#         time.sleep(6)

#         print("\n[SIM] Pausing simulation...")
#         sim.pause()
#         time.sleep(4)

#         print("\n[SIM] Resuming simulation...")
#         sim.resume()
#         time.sleep(6)

#     except KeyboardInterrupt:
#         pass
#     finally:
#         print("Stopping simulation...")
#         sim.stop()
