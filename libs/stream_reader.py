"""Stream reader for DNS data."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .dns_parser import DNSParser


class StreamReader:
    """Reads DNS response data sequentially."""
    
    def __init__(self, data: bytes) -> None:
        self.data: bytes = data
        self.pos: int = 0

    def read(self, length: int) -> bytes:
        """Read specified number of bytes from current position."""
        pos = self.pos
        if pos >= len(self.data):
            raise IndexError("Attempted to read beyond data length")

        result = self.data[pos: pos + length]
        self.pos += length
        return result

    def reuse(self, pos: str) -> str:
        """Parse DNS string from a specific position (for compression)."""
        from .dns_parser import DNSParser
        
        position = int.from_bytes(pos.encode(), 'big')
        return DNSParser.parse_dns_string(None, self.data[position:])
