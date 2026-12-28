from ipaddress import ip_network
import json
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts.build import build, DEFAULT_CONFIG, DEFAULT_REPOSITORY
from scripts.dat import Rules, load_categories
from scripts.index import rules_index
from scripts.rules import build_rules


# Small V2Ray wire fixtures, independent of the production decoder.
# Each embedded value in these fixtures fits in a single length byte.
def group(name, *records, extra=b""):
    data = b"\x0a" + bytes([len(name)]) + name + extra
    for record in records:
        data += b"\x12" + bytes([len(record)]) + record
    assert len(data) < 128
    return b"\x0a" + bytes([len(data)]) + data


SITE = group(b"TEST",
             b"\x08\x03\x12\x0bExample.COM",
             b"\x08\x02\x12\x0agoogle.com",
             b"\x08\x02\x12\x0agoogle.com\x1a\x04\x0a\x02cn",
             b"\x12\x06google",
             b"\x08\x01\x12\x02.*")
IP = group(b"Test",
           b"\x0a\x10" + bytes.fromhex("20010db8" + "00" * 12) + b"\x10\x20",
           b"\x0a\x04\x01\x01\x01\x03\x10\x18")
MIXED = [
    "DOMAIN,example.com", "DOMAIN-SUFFIX,google.com", "DOMAIN-KEYWORD,google",
    "IP-CIDR,1.1.1.0/24,no-resolve", "IP-CIDR6,2001:db8::/32,no-resolve",
]

# Actual output of Mihomo v1.19.36 for the two TEST providers above.
MRS = {
    "domain": bytes.fromhex(
        "28b52ffd04009d010004024d52530100020320000755554aaa116d6f632e656c"
        "67706f6d6f6167782e652b070020ebcc09e0ceca809a0458c825735abee7f851"),
    "ipcidr": bytes.fromhex(
        "28b52ffd04008d010094014d52530101000200000000ffff01ff20010db80020"
        "010db8ff0900382b9c1780d19917c082a50a4d73a20a660c0e0eb75d8722"),
}


class RuleTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=Path(__file__).parent)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.out = self.root / "release-rules"
        (self.root / "geosite.dat").write_bytes(SITE)
        (self.root / "geoip.dat").write_bytes(IP)
        self.categories = load_categories(self.root, {"geosite": ["test"], "geoip": ["test"]})

    def render(self):
        def compile_mrs(cmd, *, check, timeout):
            self.assertTrue(check)
            self.assertGreater(timeout, 0)
            if cmd[3] == "mrs":
                self.assertEqual(cmd[:2], ["mihomo", "convert-ruleset"])
                self.assertEqual(cmd[4].read_bytes(), MRS[cmd[2]])
                cmd[5].write_text("example.com" if cmd[2] == "domain" else "1.1.1.0/24")
                return
            self.assertEqual(cmd[:4], ["mihomo", "convert-ruleset", cmd[4].parent.name, "text"])
            self.assertEqual(cmd[4].suffix, ".txt")
            self.assertEqual(cmd[5].suffix, ".mrs")
            self.assertTrue(cmd[4].read_bytes())
            cmd[5].write_bytes(MRS[cmd[2]])

        with patch("scripts.rules.subprocess.run", side_effect=compile_mrs) as run:
            self.digests = build_rules(self.out, self.categories, "mihomo")
            calls = [call.args[0] for call in run.call_args_list]
            self.assertEqual([cmd[3] for cmd in calls], ["text", "mrs", "text"] * len(self.digests))
            return [cmd[2] for cmd in calls[::3]]

    def lines(self, path):
        return (self.out / path).read_text(encoding="utf-8").splitlines()

    def payload(self, path):
        header, *items = self.lines(path)
        self.assertEqual(header, "payload:")
        self.assertTrue(all(item.startswith("  - ") for item in items))
        return [json.loads(item[4:]) for item in items]

    def test_mihomo_providers_and_classical(self):
        self.assertEqual(self.render(), ["domain", "ipcidr"])
        for kind, expected in [("domain", ["example.com", "+.google.com"]),
                               ("ipcidr", ["1.1.1.0/24", "2001:db8::/32"])]:
            path = f"mihomo/{kind}/test"
            self.assertEqual(self.lines(path + ".txt"), expected)
            self.assertEqual(self.payload(path + ".yaml"), expected)
            self.assertTrue((self.out / (path + ".mrs")).is_file())
        self.assertEqual(self.payload("mihomo/classical/test.yaml"), MIXED)
        self.assertEqual(self.categories["test"].regex_count, 1)

    def test_surge_domain_set_and_both_rule_sets(self):
        self.render()
        self.assertEqual(self.lines("surge/domain/test.list"), ["example.com", ".google.com"])
        for client in ("surge", "loon"):
            self.assertEqual(self.lines(f"{client}/ruleset/test.list"), MIXED)

    def test_index_links_and_absent_formats(self):
        self.categories["ip-only"] = Rules(networks={ip_network("::/0")})
        self.categories["word"] = Rules(keyword={"sample"})
        self.categories["site"] = Rules(full={"example.org"})
        self.assertEqual(self.render(), ["ipcidr", "domain", "domain", "ipcidr"])
        rules_index(self.out, DEFAULT_REPOSITORY, self.categories, self.digests)
        readme = (self.out / "README.md").read_text(encoding="utf-8")
        prefix = "https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-rules/"
        links = re.findall(r"\]\(([^)]+)\)", readme)
        expected = {prefix + p.relative_to(self.out).as_posix() for p in self.out.rglob("*")
                    if p.is_file() and p.name != "README.md"}
        self.assertCountEqual(links, expected)
        self.assertEqual(len(links), 10 + 6 + 3 + 7)
        self.assertNotIn("domain/ip-only", readme)
        self.assertNotIn("ipcidr/site", readme)
        self.assertNotIn("domain/word", readme)
        self.assertIn("Surge DOMAIN-SET", readme)
        self.assertIn("Loon RULE-SET", readme)
        for path in ("mihomo/domain/test.mrs", "mihomo/ipcidr/test.yaml",
                     "mihomo/classical/test.yaml", "surge/domain/test.list",
                     "surge/ruleset/test.list", "loon/ruleset/test.list"):
            self.assertIn(prefix + path, links)

    def test_compiler_failure_or_invalid_output_stops_build(self):
        with patch("scripts.rules.subprocess.run", side_effect=subprocess.CalledProcessError(2, "mihomo")):
            with self.assertRaises(subprocess.CalledProcessError):
                build_rules(self.out, self.categories, "mihomo")
        with patch("scripts.rules.subprocess.run", side_effect=lambda cmd, **kw: cmd[-1].write_bytes(b"")):
            with self.assertRaisesRegex(ValueError, "Mihomo"):
                build_rules(self.root / "empty", self.categories, "mihomo")

    def test_magic_only_mrs_never_published_or_indexed(self):
        def truncate(cmd, **kwargs):
            cmd[-1].write_bytes(bytes.fromhex("28b52ffd"))

        with patch("scripts.build.build_geo"), \
             patch("scripts.build.load_categories", return_value=self.categories), \
             patch("scripts.rules.subprocess.run", side_effect=truncate) as run, \
             patch("scripts.build.rules_index") as index:
            with self.assertRaisesRegex(ValueError, "truncated Mihomo MRS"):
                build(self.root, DEFAULT_CONFIG, DEFAULT_REPOSITORY, "geo", "mihomo")
            run.assert_called_once()
            index.assert_not_called()
        self.assertFalse(self.out.exists())
        self.assertFalse((self.root / "release-geo").exists())

    def test_mrs_decode_failure_or_empty_output_rejected(self):
        for fail in (True, False):
            def convert(cmd, **kwargs):
                if cmd[3] == "text":
                    cmd[-1].write_bytes(MRS["domain"][:-1])
                elif fail:
                    raise subprocess.CalledProcessError(2, cmd)
                else:
                    cmd[-1].write_bytes(b"\n")

            out = self.root / f"decode-{fail}"
            with self.subTest(fail=fail), patch("scripts.rules.subprocess.run", side_effect=convert):
                with self.assertRaisesRegex(ValueError, "Mihomo MRS"):
                    build_rules(out, self.categories, "mihomo")
                self.assertFalse(list(out.rglob("*.mrs")))

    def test_corrupt_trailer_rejected_even_if_mihomo_decodes_it(self):
        valid = MRS["domain"]
        for i, damaged in enumerate([valid[:-1], valid[:-1] + b"\x00", valid + b"junk"]):
            outputs = iter([damaged, b"example.com\n+.google.com\n", valid])
            out = self.root / f"damaged-{i}"
            with self.subTest(i=i), patch("scripts.rules.subprocess.run",
                                         side_effect=lambda cmd, **kw: cmd[-1].write_bytes(next(outputs))):
                with self.assertRaisesRegex(ValueError, "differs from fresh compilation"):
                    build_rules(out, self.categories, "mihomo")
                self.assertFalse(list(out.rglob("*.mrs")))

    def test_index_rejects_mrs_modified_after_build(self):
        self.render()
        binary = self.out / "mihomo/domain/test.mrs"
        valid = binary.read_bytes()
        for damaged in [valid[:-1] + b"\x00", valid[:4]]:
            binary.write_bytes(damaged)
            with self.assertRaisesRegex(ValueError, "changed Mihomo MRS"):
                rules_index(self.out, DEFAULT_REPOSITORY, self.categories, self.digests)
        with self.assertRaisesRegex(ValueError, "truncated Mihomo MRS"):
            rules_index(self.out, DEFAULT_REPOSITORY, self.categories)
        self.assertFalse((self.out / "README.md").exists())

    def test_reject_bad_categories(self):
        for names in ([], ["../escape"], ["missing"], [None], "test"):
            with self.subTest(names=names), self.assertRaises(ValueError):
                load_categories(self.root, {"geosite": names, "geoip": []})

    def test_reject_malformed_data_and_unsupported_semantics(self):
        for source, data in [
            ("geosite", b"\x0a\x80"), ("geosite", SITE[:-1]), ("geosite", b"\x00"),
            ("geosite", group(b"test", b"\x08\x04\x12\x01a")),
            ("geosite", group(b"test", b"\x08\x02\x12\x04a..b")),
            ("geosite", group(b"test", b"\x12\x03a,b")),
            ("geosite", group(b"test", b"\x12\x03a\nb")),
            ("geosite", group(b"test", b"\x08\x01\x12\x02.*")),
            ("geoip", group(b"test", b"\x0a\x04abcd\x10\x21")),
            ("geoip", group(b"test", b"\x0a\x03abc")),
            ("geoip", group(b"test", b"\x0a\x04abcd", extra=b"\x18\x01")),
        ]:
            with self.subTest(source=source, data=data), self.assertRaises(ValueError):
                (self.root / (source + ".dat")).write_bytes(data)
                load_categories(self.root, {"geosite": [], "geoip": [], source: ["test"]})

    def test_zero_prefix_and_unknown_fields(self):
        data = group(b"ANY", b"\x0a\x04abcd", extra=b"\x3d1234")
        (self.root / "geoip.dat").write_bytes(data)
        entries = load_categories(self.root, {"geosite": [], "geoip": ["any"]})
        self.assertEqual(entries["any"].networks, {ip_network("0.0.0.0/0")})
