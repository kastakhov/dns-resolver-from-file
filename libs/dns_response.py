"""DNS response representation."""

import ipaddress
from typing import Dict, List, Optional

from .dns_parser import DNSParser
from .stream_reader import StreamReader


class DNSResponse:
    """Represents a parsed DNS response."""
    
    def __init__(self) -> None:
        self.records: Dict[str, List[str]] = {}

    def add_record(self, record_type: str, data: bytes, reader: StreamReader) -> None:
        """Add a DNS record to the response."""
        item: Optional[str] = None
        
        if record_type == 'A':
            item = str(ipaddress.IPv4Address(data))
        elif record_type == 'CNAME':
            item = DNSParser.parse_dns_string(reader, data)
        else:
            return

        if item:
            self.records.setdefault(record_type, []).append(item)

    def get_records(self) -> Dict[str, List[str]]:
        """Get all DNS records."""
        return self.records
