"""DNS query and response parsing utilities."""

from typing import Optional

from .stream_reader import StreamReader


class DNSParser:
    """Handles DNS query and response parsing."""
    
    @staticmethod
    def parse_dns_string(reader: Optional[StreamReader], data: bytes) -> str:
        """Parse DNS domain name string with compression support."""
        result = ''
        to_reuse: Optional[int] = None
        bytes_left = 0

        for ch in data:
            if not ch:
                break

            if to_reuse is not None:
                reuse_pos = chr(to_reuse) + chr(ch)
                if reader is not None:
                    result += reader.reuse(reuse_pos)
                break

            if bytes_left:
                result += chr(ch)
                bytes_left -= 1
                continue

            if (ch >> 6) == 0b11 and reader is not None:
                to_reuse = ch - 0b11000000
            else:
                bytes_left = ch

            if result:
                result += '.'

        return result

    @staticmethod
    def make_dns_query_domain(domain: str) -> bytes:
        """Convert domain name to DNS query format."""
        def encode_part(s: str) -> str:
            return chr(len(s)) + s

        parts = domain.split('.')
        encoded_parts = list(map(encode_part, parts))
        return ''.join(encoded_parts).encode()

    @staticmethod
    def make_dns_request_data(dns_query: bytes) -> bytes:
        """Create DNS request packet."""
        request = b'\xaa\xbb\x01\x00\x00\x01\x00\x00\x00\x00\x00\x00'
        request += dns_query
        request += b'\x00\x00\x01\x00\x01'
        return request

    @staticmethod
    def bytes_to_int(bytes_: bytes) -> int:
        """Convert bytes to integer (big-endian)."""
        return int.from_bytes(bytes_, 'big')
