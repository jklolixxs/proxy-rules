"""Render one classification at a time and compile Mihomo binary providers."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile

from .dat import Rules


def _write(path: Path, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as output:
        if path.suffix == ".yaml":
            output.write("payload:\n")
            # JSON strings are valid YAML scalars even for names like 'no' or '123'.
            for line in lines:
                output.write(f"  - {json.dumps(line, ensure_ascii=False)}\n")
        else:
            output.writelines(line + "\n" for line in lines)


def validate_mrs(binary: Path, text: Path, mihomo: str = "mihomo") -> bytes:
    """Verify the provider with its compiler and return the validated file digest."""
    data = binary.read_bytes()
    # Even a single checksummed block needs a frame header, block header and trailer.
    if len(data) < 14 or not data.startswith(bytes.fromhex("28b52ffd")):
        raise ValueError(f"invalid or truncated Mihomo MRS: {binary}")

    command = [mihomo, "convert-ruleset", text.parent.name]
    with tempfile.TemporaryDirectory(dir=binary.parent) as scratch:
        decoded = Path(scratch) / "decoded.txt"
        reference = Path(scratch) / "reference.mrs"
        try:
            subprocess.run([*command, "mrs", binary, decoded], check=True, timeout=180)
            if not decoded.read_text(encoding="utf-8").strip():
                raise ValueError(f"empty Mihomo MRS after decoding: {binary}")
            # Mihomo can stop reading before the zstd checksum or trailing junk.
            # Recompile the original text, since decoding may merge CIDRs or domains.
            subprocess.run([*command, "text", text, reference], check=True, timeout=180)
            if reference.read_bytes() != data:
                raise ValueError(f"Mihomo MRS differs from fresh compilation: {binary}")
        except (OSError, UnicodeError, subprocess.SubprocessError) as error:
            raise ValueError(f"cannot verify Mihomo MRS: {binary}") from error
    return sha256(data).digest()


def _provider(directory: Path, name: str, entries: list[str], mihomo: str) -> tuple[Path, bytes]:
    text = directory / f"{name}.txt"
    binary = directory / f"{name}.mrs"
    _write(text, entries)
    _write(directory / f"{name}.yaml", entries)
    with tempfile.TemporaryDirectory(dir=directory) as staging:
        candidate = Path(staging) / binary.name
        subprocess.run([
            mihomo, "convert-ruleset", directory.name, "text", text, candidate,
        ], check=True, timeout=180)
        digest = validate_mrs(candidate, text, mihomo)
        candidate.rename(binary)
    return binary, digest


def build_rules(directory: Path, categories: dict[str, Rules], mihomo: str) -> dict[Path, bytes]:
    directory.mkdir(parents=True)
    digests = {}
    for name, rules in sorted(categories.items()):
        full = sorted(rules.full)
        suffix = sorted(rules.suffix)
        networks = sorted(rules.networks, key=lambda n: (n.version, n))
        if full or suffix:
            path, digest = _provider(directory / "mihomo/domain", name,
                                     full + ["+." + d for d in suffix], mihomo)
            digests[path] = digest
            _write(directory / f"surge/domain/{name}.list", full + ["." + d for d in suffix])
        if networks:
            path, digest = _provider(directory / "mihomo/ipcidr", name, [str(n) for n in networks], mihomo)
            digests[path] = digest

        mixed = ["DOMAIN," + d for d in full]
        mixed.extend("DOMAIN-SUFFIX," + d for d in suffix)
        mixed.extend("DOMAIN-KEYWORD," + d for d in sorted(rules.keyword))
        for network in networks:
            kind = "IP-CIDR" if network.version == 4 else "IP-CIDR6"
            mixed.append(f"{kind},{network},no-resolve")
        if not mixed:
            raise ValueError(f"empty rule set: {name}")
        _write(directory / f"mihomo/classical/{name}.yaml", mixed)
        _write(directory / f"surge/ruleset/{name}.list", mixed)
        _write(directory / f"loon/ruleset/{name}.list", mixed)
    return digests
