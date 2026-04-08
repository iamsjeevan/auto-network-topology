from app.schemas.device import TopologyGraph, TopologyNode, TopologyEdge
from typing import List
from app.schemas.device import Device
import ipaddress

class TopologyBuilder:
    @staticmethod
    def build(devices: List[Device]) -> TopologyGraph:
        nodes = []
        edges = []
        
        # 1. Identify potential gateway
        # Strategy: Smallest IP or device classified as Router
        sorted_devices = sorted(devices, key=lambda x: ipaddress.IPv4Address(x.ip))
        
        gateway = None
        for d in sorted_devices:
            if d.type == "Network Infrastructure (Router/Switch)" or d.ip.endswith(".1"):
                gateway = d
                break
        
        if not gateway and sorted_devices:
            gateway = sorted_devices[0]

        # 2. Create Nodes
        for d in devices:
            nodes.append(TopologyNode(
                id=d.ip,
                label=f"{d.hostname}\n({d.ip})",
                type=d.type,
                metadata={"vendor": d.vendor, "os": d.os}
            ))

        # 3. Create Edges (Simple Star Topology Logic)
        # In a standard LAN without SNMP access to switches, we assume a star 
        # topology where everything connects to the gateway.
        if gateway:
            for d in devices:
                if d.ip != gateway.ip:
                    edges.append(TopologyEdge(
                        source=gateway.ip,
                        target=d.ip,
                        label="L3-Link"
                    ))
                    
        return TopologyGraph(nodes=nodes, edges=edges)