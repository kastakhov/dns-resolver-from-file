"""DNS client for performing DNS lookups."""

import socket
from typing import Dict, List, Optional

from .dns_parser import DNSParser
from .dns_response_parser import DNSResponseParser


class DNSClient:
    """DNS client for performing lookups."""
    
    def __init__(self, dns_server: str, timeout: float = 2.0) -> None:
        self.dns_server: str = dns_server
        self.timeout: float = timeout

    def lookup(self, domain: str) -> Optional[Dict[str, List[str]]]:
        """Perform DNS lookup for a domain."""
        dns_query = DNSParser.make_dns_query_domain(domain)
        query_length = len(dns_query)

        request = DNSParser.make_dns_request_data(dns_query)
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(self.timeout)

        try:
            sock.sendto(request, (self.dns_server, 53))
            response, _ = sock.recvfrom(1024 * 4)
            
            parser = DNSResponseParser(response, query_length, request)
            dns_response = parser.parse()
            return dns_response.get_records()
            
        except Exception:
            return None
        finally:
            sock.close()
