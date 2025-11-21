"""Cloudflare IP range detector."""

import ipaddress
import requests
from typing import List

from .log_config import logger


class CloudflareDetector:
    """Detects if an IP address belongs to Cloudflare's network."""
    
    CLOUDFLARE_IPV4_URL = "https://www.cloudflare.com/ips-v4"
    
    # Fallback IPv4 ranges in case URL fetch fails
    FALLBACK_IPV4_RANGES = [
        "173.245.48.0/20",
        "103.21.244.0/22",
        "103.22.200.0/22",
        "103.31.4.0/22",
        "141.101.64.0/18",
        "108.162.192.0/18",
        "190.93.240.0/20",
        "188.114.96.0/20",
        "197.234.240.0/22",
        "198.41.128.0/17",
        "162.158.0.0/15",
        "104.16.0.0/13",
        "104.24.0.0/14",
        "172.64.0.0/13",
        "131.0.72.0/22"
    ]
    
    def __init__(self) -> None:
        """Initialize the Cloudflare detector with IP ranges."""
        self.networks: List[ipaddress.IPv4Network] = []
        
        # Try to fetch latest ranges from Cloudflare
        ranges = self._fetch_cloudflare_ranges()
        
        # Parse and store IP networks
        for cidr in ranges:
            try:
                self.networks.append(ipaddress.IPv4Network(cidr))
            except ValueError as e:
                logger.warning(f"Invalid CIDR range {cidr}: {e}")
    
    def _fetch_cloudflare_ranges(self) -> List[str]:
        """Fetch Cloudflare IP ranges from their official URL.
        
        Returns:
            List of CIDR ranges
        """
        try:
            logger.info(f"Fetching Cloudflare IP ranges from {self.CLOUDFLARE_IPV4_URL}...")
            ranges = requests.get(self.CLOUDFLARE_IPV4_URL, timeout=10).text.rstrip('\n').split('\n')
            logger.info(f"Successfully fetched {len(ranges)} Cloudflare IP ranges")
            return ranges
        except Exception as e:
            logger.warning(f"Could not fetch Cloudflare IP ranges from URL: {e}")
            logger.info(f"Using fallback list of {len(self.FALLBACK_IPV4_RANGES)} ranges")
            return self.FALLBACK_IPV4_RANGES
    
    def is_cloudflare_ip(self, ip: str) -> bool:
        """Check if an IP address belongs to Cloudflare.
        
        Args:
            ip: IP address string to check
            
        Returns:
            True if the IP is in Cloudflare's ranges, False otherwise
        """
        try:
            ip_addr = ipaddress.IPv4Address(ip)
            return any(ip_addr in network for network in self.networks)
        except ValueError:
            # Invalid IP address
            return False
    
    def filter_cloudflare_ips(self, ips: List[str]) -> List[str]:
        """Filter out Cloudflare IPs from a list.
        
        Args:
            ips: List of IP addresses
            
        Returns:
            List of IP addresses with Cloudflare IPs removed
        """
        return [ip for ip in ips if not self.is_cloudflare_ip(ip)]
