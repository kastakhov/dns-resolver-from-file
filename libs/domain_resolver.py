"""Domain resolver for resolving domain names to IP addresses."""

import sys
from pathlib import Path
from typing import List, Dict
from concurrent.futures import ThreadPoolExecutor, as_completed

from .dns_client import DNSClient
from .log_config import logger


class DomainResolver:
    """Resolves domain names to IP addresses."""
    
    def __init__(self, dns_server: str = "8.8.8.8", timeout: float = 2.0, max_workers: int = 10) -> None:
        """Initialize the domain resolver.
        
        Args:
            dns_server: DNS server to use for lookups
            timeout: Timeout in seconds for DNS queries
            max_workers: Maximum number of parallel workers for DNS lookups
        """
        self.dns_server: str = dns_server
        self.timeout: float = timeout
        self.max_workers: int = max_workers
    
    def read_domains(self, input_file: Path) -> List[str]:
        """Read domains from input file, one per line.
        
        Args:
            input_file: Path to file containing domains
            
        Returns:
            List of domain names
            
        Raises:
            SystemExit: If file cannot be read
        """
        try:
            with open(input_file, 'r') as f:
                domains = [line.strip() for line in f if line.strip()]
            return domains
        except FileNotFoundError:
            logger.error(f"Input file '{input_file}' not found.")
            sys.exit(1)
        except Exception as e:
            logger.error(f"Error reading input file: {e}")
            sys.exit(1)
    
    def _resolve_single_domain(self, domain: str) -> tuple[str, List[str]]:
        """Resolve a single domain to IP addresses.
        
        Args:
            domain: Domain name to resolve
            
        Returns:
            Tuple of (domain_name, list of ip_addresses)
        """
        ips: List[str] = []
        
        # Create a new client for each thread
        client = DNSClient(self.dns_server, timeout=self.timeout)
        
        try:
            logger.debug(f"Resolving {domain}...")
            lookup_result = client.lookup(domain)
            
            if lookup_result and 'A' in lookup_result:
                ips = lookup_result['A']
            else:
                logger.warning(f"Could not resolve {domain}")
        except Exception as e:
            logger.error(f"Error resolving {domain}: {e}")
        
        return (domain, ips)
    
    def resolve_domains(self, domains: List[str]) -> Dict[str, List[str]]:
        """Resolve domains to IP addresses in parallel.
        
        Args:
            domains: List of domain names to resolve
            
        Returns:
            Dictionary mapping domain names to lists of IP addresses
        """
        results: Dict[str, List[str]] = {}
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all domain resolution tasks
            future_to_domain = {
                executor.submit(self._resolve_single_domain, domain): domain 
                for domain in domains
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_domain):
                domain = future_to_domain[future]
                try:
                    domain_name, ips = future.result()
                    if ips:  # Only add if we got IPs
                        results[domain_name] = ips
                except Exception as e:
                    logger.error(f"Exception for {domain}: {e}")
        
        return results
    
    def process(self, input_file: Path) -> Dict[str, List[str]]:
        """Process domains from input file and return results.
        
        Args:
            input_file: Path to file containing domains
            
        Returns:
            Dictionary mapping domain names to lists of IP addresses
        """
        # Read domains from input file
        domains = self.read_domains(input_file)
        logger.info(f"Read {len(domains)} domains from '{input_file}'")
        
        # Resolve domains
        results = self.resolve_domains(domains)
        
        return results