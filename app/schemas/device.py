from pydantic import BaseModel, Field
from typing import List, Optional, Dict

class PortInfo(BaseModel):
    port: int
    protocol: str
    service: str
    state: str

class Device(BaseModel):
    ip: str
    mac: Optional[str] = "Unknown"
    vendor: Optional[str] = "Unknown"
    hostname: Optional[str] = "Unknown"
    os: Optional[str] = "Unknown"
    type: str = "Unknown"  # Router, Server, IoT, etc.
    open_ports: List[PortInfo] = []
    last_seen: float

class ScanResult(BaseModel):
    scan_id: str
    status: str  # pending, running, completed, failed
    progress: int = 0
    devices: List[Device] = []

class TopologyNode(BaseModel):
    id: str
    label: str
    type: str
    metadata: Dict

class TopologyEdge(BaseModel):
    source: str
    target: str
    label: str = "connected"

class TopologyGraph(BaseModel):
    nodes: List[TopologyNode]
    edges: List[TopologyEdge]