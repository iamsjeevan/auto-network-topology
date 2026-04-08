import asyncio
import nmap
import time
from app.core.config import settings, logger
from app.schemas.device import Device, PortInfo
from app.services.classifier import DeviceClassifier

class NetworkScanner:
    def __init__(self):
        self.nm = nmap.PortScanner()

    async def run_scan(self, scan_id: str, subnets: list):
        settings.SCAN_STORAGE[scan_id]["status"] = "running"
        all_discovered = []

        loop = asyncio.get_event_loop()
        
        for subnet in subnets:
            try:
                logger.info(f"Scanning subnet: {subnet}")
                # -F (Fast), -sV (Service Version), -O (OS Guess)
                args = "-F -sV --version-intensity 0"
                
                scan_data = await loop.run_in_executor(
                    None, lambda: self.nm.scan(hosts=subnet, arguments=args)
                )

                for host in self.nm.all_hosts():
                    dev = self._parse_host(host)
                    dev.type = DeviceClassifier.classify(dev)
                    
                    if not any(d.ip == dev.ip for d in all_discovered):
                        all_discovered.append(dev)

            except Exception as e:
                logger.error(f"Subnet {subnet} failed: {e}")

        settings.SCAN_STORAGE[scan_id].update({
            "status": "completed",
            "devices": all_discovered,
            "progress": 100
        })

    def _parse_host(self, host: str) -> Device:
        nm_host = self.nm[host]
        ports = []
        for proto in nm_host.all_protocols():
            for port, data in nm_host[proto].items():
                ports.append(PortInfo(
                    port=port, protocol=proto,
                    service=data['name'], state=data['state']
                ))

        addresses = nm_host.get('addresses', {})
        mac = addresses.get('mac', 'Unknown')
        vendor = nm_host.get('vendor', {}).get(mac, 'Unknown')
        os_name = nm_host.get('osmatch', [{"name": "Unknown"}])[0]['name']

        return Device(
            ip=host, mac=mac, vendor=vendor,
            hostname=nm_host.hostname() or "Unknown",
            os=os_name, open_ports=ports, last_seen=time.time()
        )