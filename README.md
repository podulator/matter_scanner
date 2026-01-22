# Matter Device Scanner

A Python CLI application to scan your local network for Matter protocol IoT devices.

## Features

- Discovers Matter-compatible devices on your local network
- Lists device ID, name, vendor ID, product ID, and discriminator
- Configurable scan timeout
- CIDR block filtering to scan specific network ranges
- Simple command-line interface

## Installation

1. Install Python 3.8 or higher

2. Create virtual environment and install dependencies:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Note: The scanner uses mDNS/Bonjour to discover Matter devices on your local network.

## Usage

The easiest way to run the scanner is using the provided bash script (automatically handles venv):

Basic scan:
```bash
./run.sh
```

Scan with custom timeout (30 seconds):
```bash
./run.sh --timeout 30
```

Scan specific CIDR block:
```bash
./run.sh --cidr 192.168.1.0/24
```

Scan with both timeout and CIDR:
```bash
./run.sh --timeout 30 --cidr 10.0.0.0/16
```

Or run directly with venv activated:
```bash
source venv/bin/activate
python3 matter_scanner.py
```

## Options

- `-t, --timeout`: Scan timeout in seconds (default: 10)
- `-c, --cidr`: CIDR block to filter devices (e.g., 192.168.1.0/24)
- `-h, --help`: Show help message

## Requirements

- Python 3.8+
- zeroconf library (for mDNS discovery)
- Network access to local subnet
- Matter-compatible devices on the network

## Troubleshooting

If no devices are found:
- Ensure Matter devices are powered on and connected to the network
- Check that your firewall allows mDNS traffic (port 5353)
- Verify devices are in commissioning mode or already commissioned
- Try increasing the timeout value

## License

MIT
