"""Configure the actual macOS plist template without a compiler or Apple SDK.

This checks template substitution and the frozen three-variant metadata contract;
it does not stand in for native CMake generation, loading, signing or packaging.
"""
from __future__ import annotations

from pathlib import Path
import plistlib
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / "plugins/vst3/resources/Info.plist.in"
CMAKE = shutil.which("cmake")
VARIANTS = (
    ("RhodesResearch", "org.rhodesresearch.experimental", "0.1.0"),
    ("RhodesResearchFiltered", "org.rhodesresearch.filtered", "0.2.0"),
    ("RhodesResearchQuadrature", "org.rhodesresearch.quadrature", "0.3.0"),
)


@unittest.skipUnless(CMAKE, "CMake is required to configure the real plist template")
class MacOSBundleMetadataTests(unittest.TestCase):
    def test_configured_plists_preserve_all_three_variant_identities(self):
        with tempfile.TemporaryDirectory(prefix="rhodes-macos-plist-") as directory:
            root = Path(directory)
            script = root / "configure-plist.cmake"
            script.write_text(
                'configure_file("${TEMPLATE}" "${OUTPUT}")\n', encoding="utf-8")
            for stem, identifier, version in VARIANTS:
                with self.subTest(variant=stem):
                    output = root / f"{stem}.plist"
                    result = subprocess.run(
                        [CMAKE, f"-DTEMPLATE={TEMPLATE.as_posix()}",
                         f"-DOUTPUT={output.as_posix()}",
                         f"-DMACOSX_BUNDLE_EXECUTABLE_NAME={stem}",
                         f"-DMACOSX_BUNDLE_BUNDLE_NAME={stem}",
                         f"-DMACOSX_BUNDLE_GUI_IDENTIFIER={identifier}",
                         f"-DMACOSX_BUNDLE_BUNDLE_VERSION={version}",
                         f"-DMACOSX_BUNDLE_SHORT_VERSION_STRING={version}",
                         "-P", str(script)],
                        capture_output=True, text=True, check=False, timeout=30)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    raw = output.read_bytes()
                    self.assertNotRegex(raw.decode("utf-8"), r"\$\{|\$\(|@[A-Za-z_]\w*@")
                    info = plistlib.loads(raw)
                    self.assertEqual(info["CFBundlePackageType"], "BNDL")
                    self.assertEqual(info["CFBundleExecutable"], stem)
                    self.assertEqual(info["CFBundleName"], stem)
                    self.assertEqual(info["CFBundleIdentifier"], identifier)
                    self.assertEqual(info["CFBundleVersion"], version)
                    self.assertEqual(info["CFBundleShortVersionString"], version)
                    self.assertEqual(info["CFBundleInfoDictionaryVersion"], "6.0")


if __name__ == "__main__":
    unittest.main()
