#!/usr/bin/env python3
"""
Matter Device Scanner - CLI tool to discover Matter IoT devices on local network
Uses mDNS/Bonjour to discover Matter devices advertising on the network
"""

import argparse
import ipaddress
import time
from zeroconf import ServiceBrowser, ServiceListener, Zeroconf


class MatterDeviceListener(ServiceListener):
    def __init__(self, cidr_filter=None):
        self.devices = {}
        self.cidr_filter = cidr_filter
    
    def add_service(self, zc: Zeroconf, type_: str, name: str) -> None:
        """Called when a service is discovered"""
        info = zc.get_service_info(type_, name)
        if info:
            # Extract device information
            device_id = name.split('.')[0]
            properties = {k.decode('utf-8'): v.decode('utf-8') if isinstance(v, bytes) else v 
                         for k, v in info.properties.items()}
            
            addresses = [addr for addr in info.parsed_addresses()]
            
            # Filter by CIDR if specified
            if self.cidr_filter:
                addresses = [addr for addr in addresses if self._is_in_cidr(addr)]
                if not addresses:
                    return  # Skip this device if no addresses match the CIDR
            
            device_info = {
                'id': device_id,
                'name': properties.get('DN', properties.get('D', 'Unknown Device')),
                'type': type_,
                'addresses': addresses,
                'port': info.port,
                'vendor_id': properties.get('VID', 'N/A'),
                'product_id': properties.get('PID', 'N/A'),
                'discriminator': properties.get('D', 'N/A'),
                'properties': properties
            }
            
            self.devices[name] = device_info
    
    def _is_in_cidr(self, ip_str):
        """Check if an IP address is within the CIDR block"""
        try:
            ip = ipaddress.ip_address(ip_str)
            return ip in self.cidr_filter
        except ValueError:
            return False
    
    def remove_service(self, zc: Zeroconf, type_: str, name: str) -> None:
        """Called when a service is removed"""
        pass
    
    def update_service(self, zc: Zeroconf, type_: str, name: str) -> None:
        """Called when a service is updated"""
        pass


class MatterScanner:
    # Matter service types for mDNS discovery
    MATTER_SERVICE_TYPES = [
        "_matter._tcp.local.",           # Matter operational devices
        "_matterc._udp.local.",          # Matter commissioning
        "_matterd._udp.local.",          # Matter device discovery
    ]
    
    def __init__(self, cidr=None):
        self.zeroconf = None
        self.cidr_filter = None
        
        if cidr:
            try:
                self.cidr_filter = ipaddress.ip_network(cidr, strict=False)
                print(f"Filtering devices in CIDR block: {self.cidr_filter}")
            except ValueError as e:
                print(f"Invalid CIDR notation: {e}")
                raise
        
        self.listener = MatterDeviceListener(self.cidr_filter)
        self.browsers = []
    
    def scan_devices(self, timeout=10):
        """Scan for Matter devices on the network"""
        print(f"\nScanning for Matter devices (timeout: {timeout}s)...")
        print("-" * 50)
        
        try:
            self.zeroconf = Zeroconf()
            
            # Start browsing for each Matter service type
            for service_type in self.MATTER_SERVICE_TYPES:
                browser = ServiceBrowser(self.zeroconf, service_type, self.listener)
                self.browsers.append(browser)
            
            # Wait for discovery
            time.sleep(timeout)
            
            return self.listener.devices
        
        except Exception as e:
            print(f"Error during device discovery: {e}")
            return {}
    
    def display_devices(self):
        """Display discovered devices"""
        devices = self.listener.devices
        
        if not devices:
            print("\nNo Matter devices found on the network.")
            print("\nTips:")
            print("- Ensure Matter devices are powered on and connected")
            print("- Check that devices are in commissioning mode or commissioned")
            print("- Verify your firewall allows mDNS traffic (port 5353)")
            print("- Try increasing the timeout with --timeout option")
            if self.cidr_filter:
                print(f"- Check that devices are in the specified CIDR block: {self.cidr_filter}")
            return
        
        print(f"\nFound {len(devices)} Matter device(s):\n")
        
        for idx, (service_name, device) in enumerate(devices.items(), 1):
            print(f"{idx}. Device ID: {device['id']}")
            print(f"   Name: {device['name']}")
            print(f"   Service Type: {device['type']}")
            print(f"   Addresses: {', '.join(device['addresses'])}")
            print(f"   Port: {device['port']}")
            print(f"   Vendor ID: {device['vendor_id']}")
            print(f"   Product ID: {device['product_id']}")
            print(f"   Discriminator: {device['discriminator']}")
            
            # Show additional properties if available
            if device['properties']:
                print(f"   Additional Properties:")
                for key, value in device['properties'].items():
                    if key not in ['DN', 'D', 'VID', 'PID']:
                        print(f"     {key}: {value}")
            print()
    
    def cleanup(self):
        """Cleanup resources"""
        if self.zeroconf:
            self.zeroconf.close()


def main():
    parser = argparse.ArgumentParser(
        description='Scan local network for Matter protocol IoT devices'
    )
    parser.add_argument(
        '-t', '--timeout',
        type=int,
        default=10,
        help='Scan timeout in seconds (default: 10)'
    )
    parser.add_argument(
        '-c', '--cidr',
        type=str,
        help='CIDR block to filter devices (e.g., 192.168.1.0/24)'
    )
    
    args = parser.parse_args()
    
    scanner = MatterScanner(cidr=args.cidr)
    
    try:
        scanner.scan_devices(timeout=args.timeout)
        scanner.display_devices()
    
    except KeyboardInterrupt:
        print("\n\nScan interrupted by user")
    
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        scanner.cleanup()


if __name__ == "__main__":
    main()
