"""DNS record type enumeration."""

from enum import IntEnum


class DNSRecordType(IntEnum):
    """DNS record type enumeration."""
    A = 1
    CNAME = 5
