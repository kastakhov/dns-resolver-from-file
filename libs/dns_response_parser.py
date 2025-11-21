"""DNS response packet parser."""

from typing import Optional

from .dns_parser import DNSParser
from .dns_response import DNSResponse
from .dns_record_type import DNSRecordType
from .stream_reader import StreamReader


class DNSResponseParser:
    """Parses DNS response packets."""
    
    def __init__(self, response: bytes, query_length: int, request: bytes) -> None:
        self.response: bytes = response
        self.query_length: int = query_length
        self.request: bytes = request
        self.reader: StreamReader = StreamReader(response)

    def _get_query(self, data: bytes) -> bytes:
        """Extract query portion from DNS packet."""
        return data[12:12 + self.query_length]

    def parse(self) -> DNSResponse:
        """Parse the DNS response and return structured data."""
        data = self.reader.read(len(self.request))
        
        # Verify query matches request
        assert self._get_query(data) == self._get_query(self.request)

        dns_response = DNSResponse()
        response_count = DNSParser.bytes_to_int(data[6:8])
        
        for _ in range(response_count):
            self.reader.read(2)  # Skip name pointer
            type_num = DNSParser.bytes_to_int(self.reader.read(2))

            # Determine record type
            record_type: Optional[str] = None
            if type_num == DNSRecordType.A:
                record_type = 'A'
            elif type_num == DNSRecordType.CNAME:
                record_type = 'CNAME'

            self.reader.read(6)  # Skip class and TTL
            data_length = DNSParser.bytes_to_int(self.reader.read(2))
            record_data = self.reader.read(data_length)
            
            if record_type:
                dns_response.add_record(record_type, record_data, self.reader)

        return dns_response
