from hashlib import sha256
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts.build import build, DEFAULT_CONFIG, DEFAULT_REPOSITORY
from scripts.geo import build_geo, fetch, IP, LITE
from scripts.index import geo_index


DATABASES = {
    "geoip.dat", "geosite.dat", "geoip.metadb", "country.mmdb",
    "geoip-lite.dat", "geosite-lite.dat", "geoip-lite.metadb", "country-lite.mmdb",
    "geoip.db", "geosite.db", "GeoLite2-ASN.mmdb",
}


class GeoTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=Path(__file__).parent)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.geo = self.root / "release-geo"

    def test_sources_conversions_checksums_and_index(self):
        conversions = set()

        def convert(cmd, *, check, timeout):
            self.assertTrue(check)
            self.assertGreater(timeout, 0)
            self.assertEqual(cmd[:2], ["geo", "convert"])
            self.assertEqual(cmd[3:6], ["-i", "v2ray", "-o"])
            self.assertEqual(cmd[7], "-f")
            conversions.add((cmd[2], cmd[6], cmd[8].name, cmd[9].name))
            cmd[8].write_bytes(b"converted " + cmd[9].read_bytes())

        with patch("scripts.geo.fetch", side_effect=lambda repo, name: f"{repo}/{name}".encode()), \
             patch("scripts.geo.subprocess.run", side_effect=convert):
            build_geo(self.geo, "geo")
        self.assertEqual(conversions, {
            ("ip", "meta", "geoip.metadb", "geoip.dat"),
            ("ip", "meta", "geoip-lite.metadb", "geoip-lite.dat"),
            ("ip", "sing", "geoip.db", "geoip.dat"),
            ("site", "sing", "geosite.db", "geosite.dat"),
        })
        self.assertEqual((self.geo / "geoip.dat").read_bytes(), b"Loyalsoldier/geoip/geoip.dat")
        self.assertEqual((self.geo / "country.mmdb").read_bytes(), b"Loyalsoldier/geoip/Country.mmdb")
        self.assertEqual((self.geo / "country-lite.mmdb").read_bytes(), b"xishang0128/geoip/Country.mmdb")
        self.assertEqual((self.geo / "geoip-lite.dat").read_bytes(), b"xishang0128/geoip/geoip.dat")
        self.assertEqual((self.geo / "GeoLite2-ASN.mmdb").read_bytes(), b"xishang0128/geoip/GeoLite2-ASN.mmdb")
        for name in ("geosite.dat", "geosite-lite.dat"):
            self.assertEqual((self.geo / name).read_text(), "MetaCubeX/meta-rules-dat/" + name)
        geo_index(self.geo, DEFAULT_REPOSITORY)
        readme = (self.geo / "README.md").read_text(encoding="utf-8")
        prefix = "https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/"
        self.assertEqual(readme.count(prefix), 22)
        for name in DATABASES:
            self.assertIn(f"]({prefix}{name})", readme)
            self.assertIn(f"]({prefix}{name}.sha256sum)", readme)
            digest = sha256((self.geo / name).read_bytes()).hexdigest()
            self.assertEqual((self.geo / (name + ".sha256sum")).read_bytes(),
                             f"{digest}  {name}\n".encode())

    def test_missing_or_empty_outputs_are_not_indexed(self):
        self.geo.mkdir()
        (self.geo / "geosite.dat").write_bytes(b"")
        with self.assertRaises(ValueError):
            geo_index(self.geo, DEFAULT_REPOSITORY)
        self.assertFalse((self.geo / "README.md").exists())

    @patch("scripts.geo.time.sleep")
    def test_retry_transient_errors_and_verify_checksum(self, sleep):
        data = b"geoip"
        checksum = (sha256(data).hexdigest() + "  geoip.dat\n").encode()
        with patch("scripts.geo._download", side_effect=[TimeoutError(), data, checksum]) as get:
            self.assertEqual(fetch(IP, "geoip.dat"), data)
            self.assertEqual(get.call_args.args[0],
                             "https://raw.githubusercontent.com/Loyalsoldier/geoip/release/geoip.dat.sha256sum")
        sleep.assert_called_once()
        with patch("scripts.geo._download", return_value=b"corrupt"):
            with self.assertRaisesRegex(RuntimeError, "geoip.dat"):
                fetch(IP, "geoip.dat")
            with self.assertRaisesRegex(RuntimeError, "ASN"):
                fetch(LITE, "GeoLite2-ASN.mmdb")

    def test_failed_conversion_leaves_neither_branch(self):
        with patch("scripts.geo.fetch", return_value=b"input"), \
             patch("scripts.geo.subprocess.run", side_effect=subprocess.CalledProcessError(1, "geo")):
            with self.assertRaises(subprocess.CalledProcessError):
                build(self.root, DEFAULT_CONFIG, DEFAULT_REPOSITORY, "geo", "mihomo")
        self.assertEqual(list(self.root.iterdir()), [])

    def test_existing_snapshot_is_preserved(self):
        self.geo.mkdir()
        target = self.geo / "README.md"
        target.write_bytes(b"keep")
        with self.assertRaises(FileExistsError):
            build(self.root, DEFAULT_CONFIG, DEFAULT_REPOSITORY, "geo", "mihomo")
        self.assertEqual(target.read_bytes(), b"keep")
