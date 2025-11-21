#!/usr/bin/env python3

# Based on a code from https://github.com/1ocalhost/py_cheat/blob/master/dns_lookup.py
# Modified by Kostiantyn Astakhov
"""Application to generate address list from domain names."""

import argparse
from pathlib import Path

from libs import DomainResolver
from libs.ip_filter import IPFilter
from libs.result_writer import ResultWriter
from libs.log_config import setup_logger
from libs.config import Config


def main() -> None:
    """Main entry point."""
    # First, create a basic argument parser to get config file path
    pre_parser = argparse.ArgumentParser(add_help=False)
    pre_parser.add_argument(
        '--config',
        type=Path,
        default=Path(__file__).parent / 'config.ini',
        help='Path to configuration file (default: config.ini)'
    )
    pre_args, _ = pre_parser.parse_known_args()
    
    # Load configuration from INI file
    config = Config(pre_args.config)
    
    # Setup logger with config values
    setup_logger(
        level=config.get_log_level(),
        log_format=config.get_log_format()
    )
    
    # Create main argument parser with defaults from config
    parser = argparse.ArgumentParser(
        description='Resolve domain names to IP addresses and write results to a file.',
        parents=[pre_parser]
    )
    parser.add_argument(
        'input_file',
        type=Path,
        help='Input file containing domains (one per line)'
    )
    parser.add_argument(
        'output_file',
        type=Path,
        help='Output file for resolved IPs (format: domain: ip1, ip2, ip3)'
    )
    parser.add_argument(
        '--dns-server',
        type=str,
        default=config.get('dns', 'server'),
        help=f'DNS server to use (default: {config.get("dns", "server")})'
    )
    parser.add_argument(
        '--timeout',
        type=float,
        default=config.getfloat('dns', 'timeout'),
        help=f'DNS lookup timeout in seconds (default: {config.getfloat("dns", "timeout")})'
    )
    parser.add_argument(
        '--max-workers',
        type=int,
        default=config.getint('dns', 'max_workers'),
        help=f'Maximum number of parallel workers (default: {config.getint("dns", "max_workers")})'
    )
    

    args = parser.parse_args()
    
    # Create resolver and process domains
    resolver = DomainResolver(
        dns_server=args.dns_server, 
        timeout=args.timeout,
        max_workers=args.max_workers
    )
    
    # Resolve all domains
    all_results = resolver.process(args.input_file)
    
    # Create output file paths
    output_base = args.output_file.parent / args.output_file.stem
    
    # 1. Write domain to IP mapping (domain: ip1, ip2, ip3)
    domain_mapping_file = Path(f"{output_base}_domains{args.output_file.suffix}")
    ResultWriter.write_domain_ip_mapping(domain_mapping_file, all_results)
    
    # 2. Write all IPs list (one IP per line, deduplicated)
    all_ips_file = Path(f"{output_base}_all_ips{args.output_file.suffix}")
    ResultWriter.write_ip_list(all_ips_file, all_results)
    
    # 3. Filter results and write filtered IPs list
    ip_filter = IPFilter()
    filtered_results = ip_filter.filter_results(all_results)
    
    filtered_ips_file = Path(f"{output_base}_filtered_ips{args.output_file.suffix}")
    ResultWriter.write_ip_list(filtered_ips_file, filtered_results)


if __name__ == '__main__':
    main()
