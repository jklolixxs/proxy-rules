"""Read selected categories from V2Ray routercommon/common.proto databases.

Only embedded messages, strings/bytes and non-negative varints are needed.
GeoSite attributes are irrelevant for an entire category. Skip unknown fields.
"""

from dataclasses import dataclass, field
from ipaddress import IPv4Network, IPv6Network, ip_network
from pathlib import Path
import re
from typing import Iterator


@dataclass
class Rules:
    full: set[str] = field(default_factory=set)
    suffix: set[str] = field(default_factory=set)
    keyword: set[str] = field(default_factory=set)
    networks: set[IPv4Network | IPv6Network] = field(default_factory=set)
    regex_count: int = 0


def _varint(data: bytes, pos: int) -> tuple[int, int]:
    value = 0
    for shift in range(0, 64, 7):
        if pos >= len(data):
            raise ValueError("truncated protobuf varint")
        byte = data[pos]
        pos += 1
        if shift == 63 and byte > 1:
            raise ValueError("protobuf varint overflow")
        value |= (byte & 127) << shift
        if byte < 128:
            return value, pos
    raise ValueError("invalid protobuf varint")


def _fields(data: bytes) -> Iterator[tuple[int, int | bytes]]:
    pos = 0
    while pos < len(data):
        key, pos = _varint(data, pos)
        number, wire = divmod(key, 8)
        if not 0 < number < 2**29:
            raise ValueError("invalid protobuf field number")
        if wire == 0:
            value, pos = _varint(data, pos)
            yield number, value
            continue
        if wire == 2:
            size, pos = _varint(data, pos)
        elif wire in (1, 5):
            size = 8 if wire == 1 else 4
        else:
            raise ValueError(f"unsupported protobuf wire type {wire}")
        end = pos + size
        if end > len(data):
            raise ValueError("truncated protobuf field")
        if wire == 2:
            yield number, data[pos:end]
        pos = end


def _bytes(value: bytes | int) -> bytes:
    if not isinstance(value, bytes) or not value:
        raise ValueError("missing or invalid protobuf bytes")
    return value


def _add_site(rules: Rules, record: bytes) -> None:
    fields = dict(_fields(record))
    kind = fields.get(1, 0)  # proto3 omits the default Plain (keyword) value.
    value = _bytes(fields.get(2, b"")).decode("utf-8")
    if kind == 1:
        rules.regex_count += 1
        return
    if kind == 0:
        if not value.isprintable() or "," in value or value != value.strip():
            raise ValueError(f"invalid DOMAIN-KEYWORD {value!r}")
        rules.keyword.add(value)
        return
    if kind not in (2, 3):
        raise ValueError(f"unknown GeoSite domain type {kind!r}")
    domain = value.removesuffix(".").lower()
    if len(domain) > 253 or not all(re.fullmatch(r"[a-z0-9_-]{1,63}", label)
                                    for label in domain.split(".")):
        raise ValueError(f"invalid domain {value!r}")
    (rules.suffix if kind == 2 else rules.full).add(domain)


def _add_ip(rules: Rules, record: bytes) -> None:
    fields = dict(_fields(record))
    address = _bytes(fields.get(1, b""))
    prefix = fields.get(2, 0)
    if len(address) not in (4, 16) or not isinstance(prefix, int) or prefix > 8 * len(address):
        raise ValueError("invalid GeoIP address or prefix")
    rules.networks.add(ip_network((address, prefix), strict=False))


def load_categories(directory: Path, selection: dict) -> dict[str, Rules]:
    """Merge identically named site and IP categories for mixed rule sets."""
    if not isinstance(selection, dict) or set(selection) != {"geosite", "geoip"}:
        raise ValueError("expected geosite and geoip category lists")
    result = {}
    for source, add in (("geosite", _add_site), ("geoip", _add_ip)):
        names = selection[source]
        if not isinstance(names, list) or not all(
            isinstance(name, str) and re.fullmatch(r"[a-z0-9][a-z0-9_!.-]*", name)
            for name in names
        ):
            raise ValueError(f"invalid {source} category list")
        missing = set(names)
        if not missing:
            continue
        for number, data in _fields((directory / f"{source}.dat").read_bytes()):
            if number != 1:
                continue
            group = _bytes(data)
            code = next((_bytes(v) for n, v in _fields(group) if n == 1), b"")
            name = code.decode("ascii").lower()
            if name not in missing:
                continue
            rules = result.setdefault(name, Rules())
            for tag, value in _fields(group):
                if tag == 2:
                    add(rules, _bytes(value))
                elif tag == 3 and source == "geoip" and value:
                    raise ValueError(f"inverse GeoIP category not supported: {name}")
            usable = rules.networks if source == "geoip" else rules.full or rules.suffix or rules.keyword
            if not usable:
                raise ValueError(f"no exportable entries for {source}/{name}")
            missing.remove(name)
        if missing:
            raise ValueError(f"missing {source} categories: {sorted(missing)}")
    if not result:
        raise ValueError("empty category selection")
    return result
