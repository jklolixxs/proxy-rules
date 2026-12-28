"""Fetch upstream release assets, convert Geo databases and write checksums."""

from hashlib import sha256
from http.client import HTTPException
from pathlib import Path
import subprocess
import time
from urllib.request import urlopen

# MetaCubeX builds these two files from v2fly/domain-list-community and
# cokebar/gfwlist2dnsmasq, including its own patches and lite selection.
SITE = "MetaCubeX/meta-rules-dat"
IP = "Loyalsoldier/geoip"
LITE = "xishang0128/geoip"
SOURCES = {
    "geosite.dat": (SITE, "geosite.dat"),
    "geosite-lite.dat": (SITE, "geosite-lite.dat"),
    "geoip.dat": (IP, "geoip.dat"),
    "country.mmdb": (IP, "Country.mmdb"),
    "geoip-lite.dat": (LITE, "geoip.dat"),
    "country-lite.mmdb": (LITE, "Country.mmdb"),
    "GeoLite2-ASN.mmdb": (LITE, "GeoLite2-ASN.mmdb"),
}
CONVERSIONS = {
    "geoip.metadb": ("ip", "meta", "geoip.dat"),
    "geoip-lite.metadb": ("ip", "meta", "geoip-lite.dat"),
    "geoip.db": ("ip", "sing", "geoip.dat"),
    "geosite.db": ("site", "sing", "geosite.dat"),
}
GEO_FILES = (*SOURCES, *CONVERSIONS)


def _download(url: str, limit: int = 100 * 1024 * 1024) -> bytes:
    with urlopen(url, timeout=90) as response:
        data = response.read(limit + 1)
        size = response.headers.get("Content-Length")
    if not data or len(data) > limit or (size and int(size) != len(data)):
        raise ValueError(f"empty, oversized or incomplete download: {url}")
    return data


def fetch(repository: str, filename: str) -> bytes:
    url = f"https://raw.githubusercontent.com/{repository}/release/{filename}"
    for attempt in range(4):
        try:
            data = _download(url)
            # xishang0128/geoip does not publish a checksum for the ASN file.
            if filename != "GeoLite2-ASN.mmdb":
                checksum = _download(url + ".sha256sum", 1024).decode("ascii").split()
                if checksum != [sha256(data).hexdigest(), filename]:
                    raise ValueError(f"upstream checksum mismatch: {url}")
            if filename.endswith(".mmdb") and b"\xab\xcd\xefMaxMind.com" not in data[-131072:]:
                raise ValueError(f"invalid MaxMind database: {url}")
            return data
        except (OSError, HTTPException, ValueError) as error:
            if attempt == 3:
                raise RuntimeError(f"failed to fetch {url}") from error
            print(f"Retrying {url} after {error}", flush=True)
            time.sleep(2 ** attempt)


def build_geo(directory: Path, geo: str) -> None:
    directory.mkdir(parents=True)
    for name, (repository, filename) in SOURCES.items():
        print(f"Fetching {repository}/{filename} as {name}", flush=True)
        (directory / name).write_bytes(fetch(repository, filename))
    for name, (kind, fmt, source) in CONVERSIONS.items():
        subprocess.run([
            geo, "convert", kind, "-i", "v2ray", "-o", fmt, "-f",
            directory / name, directory / source,
        ], check=True, timeout=600)
    for name in GEO_FILES:
        path = directory / name
        if not path.is_file() or not path.stat().st_size:
            raise ValueError(f"missing or empty database: {name}")
        digest = sha256(path.read_bytes()).hexdigest()
        (directory / (name + ".sha256sum")).write_text(
            f"{digest}  {name}\n", encoding="ascii", newline="\n"
        )
