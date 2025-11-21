# Generate Address List Application

A modern, high-performance Python application for resolving domain names to IP addresses with advanced filtering capabilities. This tool uses raw DNS queries over UDP sockets and supports parallel processing for efficient bulk domain resolution.

**Based on code from:** [py_cheat/dns_lookup.py](https://github.com/1ocalhost/py_cheat/blob/master/dns_lookup.py)  
**Modified by:** Kostiantyn Astakhov

## 🎯 Overview

This application resolves domain names to their IP addresses using custom DNS client implementation, filters out CDN IPs (specifically Cloudflare), and outputs results in multiple formats suitable for firewall configuration or analysis.

### Key Features

- **Zero External Dependencies** - Uses only Python standard library
- **Raw DNS Implementation** - Custom UDP socket-based DNS client
- **Parallel Processing** - Configurable thread pool for concurrent DNS lookups
- **Cloudflare Filtering** - Automatically detects and filters Cloudflare IPs
- **DNS Compression Support** - Handles compressed DNS responses
- **Multiple Output Formats** - Domain mappings, all IPs, and filtered IPs
- **Configurable Settings** - INI-based configuration with command-line overrides
- **Comprehensive Logging** - Detailed progress tracking and error reporting

## 🚀 Quick Start

### Basic Usage

```bash
python3 app.py domains.txt output.txt
```

### With Options

```bash
python3 app.py domains.txt output.txt \
    --dns-server 8.8.8.8 \
    --timeout 3.0 \
    --max-workers 20 \
    --config custom_config.ini
```

### Input File Format

Create a text file with one domain per line:

```text
example.com
github.com
stackoverflow.com
google.com
```

### Output Files

The application generates three output files:

1. **`output_domains.txt`** - Domain to IP mappings
   ```
   example.com: 93.184.216.34
   github.com: 140.82.121.3
   stackoverflow.com: 151.101.1.69, 151.101.65.69
   ```

2. **`output_all_ips.txt`** - All resolved IPs (deduplicated, sorted)
   ```
   93.184.216.34
   140.82.121.3
   151.101.1.69
   151.101.65.69
   ```

3. **`output_filtered_ips.txt`** - IPs with Cloudflare ranges removed
   ```
   93.184.216.34
   140.82.121.3
   151.101.1.69
   151.101.65.69
   ```

## ⚙️ Configuration

### Configuration File (`config.ini`)

```ini
[dns]
# DNS server to use for lookups
server = 1.1.1.1

# DNS lookup timeout in seconds
timeout = 2.0

# Maximum number of parallel workers
max_workers = 10

[logging]
# Logging level: DEBUG, INFO, WARNING, ERROR, CRITICAL
level = INFO

# Log format
format = %(asctime)s - %(levelname)s: %(message)s
```

### Command-Line Arguments

```
positional arguments:
  input_file            Input file containing domains (one per line)
  output_file           Output file for resolved IPs

optional arguments:
  -h, --help            Show help message and exit
  --config CONFIG       Path to configuration file (default: config.ini)
  --dns-server SERVER   DNS server to use (default: from config)
  --timeout SECONDS     DNS lookup timeout (default: from config)
  --max-workers NUM     Maximum parallel workers (default: from config)
```

## 🔧 Advanced Usage

### Add Custom IP Filters

Extend IP filtering to block other CDN providers:

```python
# Create new detector: libs/aws_detector.py
class AWSDetector:
    AWS_IP_RANGES_URL = "https://ip-ranges.amazonaws.com/ip-ranges.json"
    
    def __init__(self):
        self.networks = self._fetch_aws_ranges()
    
    def is_aws_ip(self, ip: str) -> bool:
        # Implementation here
        pass

# Update libs/ip_filter.py
class IPFilter:
    def __init__(self):
        self.cloudflare_detector = CloudflareDetector()
        self.aws_detector = AWSDetector()
    
    def filter_results(self, results):
        # Apply both filters
        pass
```

### Logging Configuration

Adjust logging levels for debugging:

```python
# config.ini
[logging]
level = DEBUG
format = %(asctime)s - %(name)s - %(levelname)s - %(message)s
```

**Log Levels:**
- `DEBUG` - Detailed resolution progress for each domain
- `INFO` - Summary information (default)
- `WARNING` - Issues that don't prevent operation
- `ERROR` - Serious problems requiring attention

### Batch Processing

Process multiple domain lists:

```bash
#!/bin/bash
for domain_list in lists/*.txt; do
    base_name=$(basename "$domain_list" .txt)
    echo "Processing $base_name..."
    python3 app.py "$domain_list" "output/${base_name}.txt"
done
```

## 📚 Dependencies

**None!** This application uses only Python standard library:

- `socket` - Raw UDP socket communication
- `ipaddress` - IP address validation and operations
- `requests` - HTTP requests for Cloudflare ranges *(only external dependency)*
- `concurrent.futures` - Thread pool executor
- `pathlib` - File path operations
- `argparse` - Command-line argument parsing
- `configparser` - INI file configuration
- `logging` - Application logging

**Minimal Installation:**
```bash
pip install requests
```

**Or use system Python:**
```bash
python3 app.py domains.txt output.txt  # Works out of the box on most systems
```

## 🔒 Security Considerations

### DNS Poisoning

The application uses UDP DNS queries which are susceptible to:
- Cache poisoning
- Man-in-the-middle attacks
- Response forgery

**Mitigations:**
- Use trusted DNS servers (Cloudflare 1.1.1.1, Google 8.8.8.8)
- Consider DNS-over-HTTPS (DoH) for sensitive environments
- Verify results against multiple DNS servers

### Rate Limiting

Respect DNS server rate limits:
- Don't set `max_workers` too high
- Add delays for large bulk operations
- Use local DNS resolver/cache if possible

## 📄 License

Apache License 2.0

## 🙏 Credits

- Original DNS lookup code: [py_cheat by 1ocalhost](https://github.com/1ocalhost/py_cheat/blob/master/dns_lookup.py)
- Cloudflare IP ranges: [Cloudflare IP Ranges](https://www.cloudflare.com/ips/)
- DNS Protocol: [RFC 1035](https://www.ietf.org/rfc/rfc1035.txt)

---

**Note:** This tool is designed for legitimate network administration and security purposes. Use responsibly and in accordance with your organization's policies and applicable laws.
