"""Generate Markdown links only for artifacts present in a fresh snapshot."""

from hashlib import sha256
from pathlib import Path
from urllib.parse import quote

from .dat import Rules
from .geo import GEO_FILES
from .rules import validate_mrs


def _link(directory: Path, repository: str, path: str, label: str,
          mrs_digests: dict[Path, bytes] | None = None) -> str:
    artifact = directory / path
    if not artifact.is_file() or not artifact.stat().st_size:
        raise ValueError(f"missing or empty artifact: {artifact}")
    if artifact.suffix == ".mrs":
        if mrs_digests is None:  # Standalone index generation has no build record.
            validate_mrs(artifact, artifact.with_suffix(".txt"))
        elif sha256(artifact.read_bytes()).digest() != mrs_digests.get(artifact):
            raise ValueError(f"unverified or changed Mihomo MRS: {artifact}")
    url = f"https://raw.githubusercontent.com/{repository}/{directory.name}/{quote(path, safe='/!')}"
    return f"[{label}]({url})"


def _save(directory: Path, lines: list[str]) -> None:
    (directory / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def rules_index(directory: Path, repository: str, categories: dict[str, Rules],
                mrs_digests: dict[Path, bytes] | None = None) -> None:
    lines = [
        "# 分类规则集", "",
        "点击格式名可下载对应文件。纯域名集仅包含精确匹配和后缀匹配，纯 IP 集仅包含 CIDR。",
        "同名的域名、关键词和 IP 合并到 classical 和 RULE-SET。横线表示该分类没有此类规则。",
        "为兼容三个客户端，规则集跳过 GeoSite 正则表达式。最后一列列出跳过的条数。", "",
        "| 分类 | Mihomo domain | Mihomo ipcidr | Mihomo classical | Surge DOMAIN-SET | Surge RULE-SET | Loon RULE-SET | 跳过正则 |",
        "| --- | --- | --- | --- | --- | --- | --- | ---: |",
    ]
    for name, rules in sorted(categories.items()):
        def formats(folder: str, *extensions: str) -> str:
            return " · ".join(
                _link(directory, repository, f"{folder}/{name}.{ext}", f".{ext}", mrs_digests)
                for ext in extensions
            )

        domains = rules.full or rules.suffix
        row = [
            name,
            formats("mihomo/domain", "mrs", "yaml", "txt") if domains else "—",
            formats("mihomo/ipcidr", "mrs", "yaml", "txt") if rules.networks else "—",
            formats("mihomo/classical", "yaml"),
            formats("surge/domain", "list") if domains else "—",
            formats("surge/ruleset", "list"),
            formats("loon/ruleset", "list"),
            str(rules.regex_count),
        ]
        lines.append("| " + " | ".join(row) + " |")
    _save(directory, lines)


def geo_index(directory: Path, repository: str) -> None:
    lines = [
        "# Geo 数据库", "",
        "下载数据库和同名校验文件后，在下载目录执行 `sha256sum -c 文件名.sha256sum`。", "",
        "| 数据库 | SHA-256 校验文件 |", "| --- | --- |",
    ]
    for name in GEO_FILES:
        checksum = name + ".sha256sum"
        lines.append(f"| {_link(directory, repository, name, name)} | "
                     f"{_link(directory, repository, checksum, checksum)} |")
    _save(directory, lines)
