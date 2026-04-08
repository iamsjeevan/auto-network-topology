import subprocess
import re
import ipaddress
from app.core.config import logger

def get_local_subnets():
    """
    Finds local subnets specifically optimized for macOS and Linux.
    """
    subnets = []
    
    try:
        # We run the system command 'ifconfig' which is standard on macOS
        output = subprocess.check_output(["ifconfig"]).decode()
        
        # This regex looks for 'inet 192.168.x.x netmask 0xffffff00'
        # which is how macOS displays network info
        matches = re.findall(r'inet (\d+\.\d+\.\d+\.\d+) netmask 0x([0-9a-fA-F]+)', output)
        
        for ip, hex_mask in matches:
            if ip == '127.0.0.1':
                continue
            
            # Convert hex mask (e.g. ffffff00) to CIDR (e.g. 24)
            mask_int = int(hex_mask, 16)
            cidr = bin(mask_int).count('1')
            
            # Use ipaddress to get the clean network address (e.g., 192.168.1.0/24)
            network = ipaddress.IPv4Network(f"{ip}/{cidr}", strict=False)
            
            # Ignore link-local addresses (169.254.x.x)
            if not network.is_link_local:
                subnets.append(str(network))
                
    except Exception as e:
        logger.error(f"Error detecting subnets with ifconfig: {e}")

    logger.info(f"Detected subnets: {subnets}")
    return list(set(subnets))