"""IP filter for filtering out Cloudflare and other CDN IPs."""

from typing import Dict, List

from .cloudflare_detector import CloudflareDetector
from .log_config import logger


class IPFilter:
    """Filters IP addresses based on various criteria."""
    
    def __init__(self) -> None:
        """Initialize the IP filter.
        """
        self.cloudflare_detector = CloudflareDetector()
    
    def filter_results(self, results: Dict[str, List[str]]) -> Dict[str, List[str]]:
        """Filter IP addresses from results based on configured rules.
        
        Args:
            results: Dictionary mapping domain names to lists of IP addresses
            
        Returns:
            Filtered dictionary with IPs removed based on filter rules
        """
        filtered_results = {}
        
        for domain, ips in results.items():
            if not ips:
                continue
            
            filtered_ips = ips
            
            # Filter Cloudflare IPs
            original_count = len(filtered_ips)
            filtered_ips = self.cloudflare_detector.filter_cloudflare_ips(filtered_ips)
            filtered_count = original_count - len(filtered_ips)
            
            if filtered_count > 0:
                logger.info(f"Filtered {filtered_count} Cloudflare IP(s) from {domain}")
            
            # Only add domain if it has IPs after filtering
            if filtered_ips:
                filtered_results[domain] = filtered_ips
        
        return filtered_results
