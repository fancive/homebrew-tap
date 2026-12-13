import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import release


class TestRelease(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)

    def fixtures(self, product, version):
        names = release.assets(product, version)
        for path in names.values():
            (self.out/path).write_text(path)
        return names

    def test_tap_urls_and_digests(self):
        for product in ("disk-map", "panelet"):
            names = self.fixtures(product, "99.9.9")
            changed = release.tap_changes(product, "99.9.9", self.out)
            self.assertEqual(len(changed), 2 if product == "disk-map" else 1)
            for key, name in names.items():
                folder = "Casks" if key.startswith("app") else "Formula"
                body = changed[release.TAP/folder/f"{product}.rb"]
                self.assertIn(hashlib.sha256(name.encode()).hexdigest(), body)
                self.assertIn('version "99.9.9"', body)
            if product == "disk-map":
                text = changed[release.TAP/"Casks/disk-map.rb"]
                self.assertLess(text.index(release.sha(self.out/names["apparm64"])),
                                text.index(release.sha(self.out/names["appx64"])))

    def test_no_downgrade(self):
        with self.assertRaisesRegex(SystemExit, "increase"):
            release.tap_changes("panelet", "0.0.1", self.out)

    def test_no_unknown_files_or_wrong_checksum(self):
        self.fixtures("panelet", "2.0.0")
        (self.out/"SHA256SUMS").write_text("incorrect")
        with self.assertRaisesRegex(SystemExit, "Checksum"):
            release.verify(self.out, "panelet", "2.0.0", "TEAM")
        (self.out/"private.pem").write_text("fake")
        with self.assertRaisesRegex(SystemExit, "Unexpected"):
            release.verify(self.out, "panelet", "2.0.0", "TEAM")

    def test_reject_mismatched_draft(self):
        self.fixtures("panelet", "2.0.0")
        bad = json.dumps(dict(isDraft=True, targetCommitish="abc", assets=[]))
        with patch.object(release, "output", return_value=bad), patch.object(release, "run") as run:
            with self.assertRaisesRegex(SystemExit, "verification failed"):
                release.publish("fancive/panelet", "v2.0.0", "abc", self.out, "notes", {})
            self.assertEqual(run.call_count, 1)
            self.assertIn("--draft", run.call_args.args)

    def test_draft_before_publish_and_tap(self):
        self.fixtures("disk-map", "3.0.0")
        files = [dict(name=p.name, digest="sha256:"+release.sha(p)) for p in self.out.iterdir()]
        responses = [json.dumps(dict(isDraft=d, targetCommitish="abc", assets=files)) for d in (True, False)]
        dest = self.out/"tap.rb"
        with patch.object(release, "output", side_effect=responses+["xyz"]), \
             patch.object(release, "api", return_value={"object":{"sha":"abc"}}), \
             patch.object(release, "checkout", return_value="xyz"), patch.object(release, "run") as run:
            release.publish("fancive/disk-map", "3.0.0", "abc", self.out, "notes", {dest:"verified"})
            self.assertEqual(dest.read_text(), "verified")
            self.assertEqual(run.call_args_list[1].args[:3], ("gh", "release", "edit"))
            self.assertEqual(run.call_args.args[-1], "xyz:refs/heads/main")


if __name__ == "__main__":
    unittest.main()
