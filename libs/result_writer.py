"""Writer for domain resolution results."""

import sys
from pathlib import Path
from typing import Dict, List, Set

from .log_config import logger


class ResultWriter:
    """Writes domain resolution results to files."""
    
    @staticmethod
    def write_domain_ip_mapping(output_file: Path, results: Dict[str, List[str]]) -> None:
        """Write resolved IPs to output file in format: domain: ip1, ip2, ip3
        
        Args:
            output_file: Path to output file
            results: Dictionary mapping domain names to lists of IP addresses
            
        Raises:
            SystemExit: If file cannot be written
        """
        try:
            total_entries = sum(len(ips) for ips in results.values())
            with open(output_file, 'w') as f:
                for domain, ips in results.items():
                    if ips:  # Only write domains that have IPs
                        ip_list = ', '.join(ips)
                        f.write(f"{domain}: {ip_list}\n")
            logger.info(f"Successfully wrote {len(results)} domains with {total_entries} total IPs to '{output_file}'")
        except Exception as e:
            logger.error(f"Error writing output file: {e}")
            sys.exit(1)
    
    @staticmethod
    def write_ip_list(output_file: Path, results: Dict[str, List[str]]) -> None:
        """Write all IPs to output file, one per line (deduplicated).
        
        Args:
            output_file: Path to output file
            results: Dictionary mapping domain names to lists of IP addresses
            
        Raises:
            SystemExit: If file cannot be written
        """
        try:
            # Collect all unique IPs
            all_ips: Set[str] = set()
            for ips in results.values():
                all_ips.update(ips)
            
            # Sort IPs for consistent output
            sorted_ips = sorted(all_ips)
            
            with open(output_file, 'w') as f:
                for ip in sorted_ips:
                    f.write(f"{ip}\n")
            
            logger.info(f"Successfully wrote {len(sorted_ips)} unique IPs to '{output_file}'")
        except Exception as e:
            logger.error(f"Error writing IP list file: {e}")
            sys.exit(1)
