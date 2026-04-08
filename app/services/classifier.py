from app.schemas.device import Device

class DeviceClassifier:
    """Heuristic-based device classification engine."""
    
    @staticmethod
    def classify(device: Device) -> str:
        # 1. Check by common infrastructure ports
        ports = {p.port for p in device.open_ports}
        
        if any(p in ports for p in [53, 67, 161]):
            return "Network Infrastructure (Router/Switch)"
        
        if any(p in ports for p in [443, 80, 8080]):
            if 22 in ports or 3389 in ports:
                return "Server"
        
        if 631 in ports: # IPP
            return "Printer"
            
        # 2. Check by Vendor string
        vendor = device.vendor.lower()
        if "apple" in vendor:
            return "Mobile/Laptop (Apple)"
        if "samsung" in vendor or "google" in vendor:
            return "Mobile (Android)"
        if "cisco" in vendor or "ubiquiti" in vendor:
            return "Network Device"
        if "raspberry" in vendor:
            return "IoT/Single Board Computer"

        return "Generic Host"