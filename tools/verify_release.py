#!/usr/bin/env python3
"""Verify the release firmware images and release manifest."""

import hashlib
import json
import re
import sys
from pathlib import Path

SIZE = 0x800000
SERIAL_LIKE = re.compile(rb"C02[0-9A-Z]{8,12}|D25[0-9A-Z]{8,12}|W8[0-9A-Z]{9,12}")
UUID_LIKE = re.compile(
    rb"[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}", re.IGNORECASE
)
INTEL_DESCRIPTOR_SIGNATURE = bytes.fromhex("5aa5f00f")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def main():
    root = Path(__file__).resolve().parents[1]
    manifest_path = root / "firmware" / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    images = manifest.get("images", [])
    errors = []

    if manifest.get("schema") != 3:
        errors.append(f"manifest schema is {manifest.get('schema')!r}, expected 3")
    if len(images) != 6:
        errors.append(f"manifest contains {len(images)} images, expected 6")

    manifest_files = {entry.get("file") for entry in images}
    actual_files = {str(path.relative_to(root)) for path in (root / "firmware").glob("*.bin")}
    for extra in sorted(actual_files - manifest_files):
        errors.append(f"{extra}: firmware image is present but not in the manifest")
    for missing in sorted(manifest_files - actual_files):
        errors.append(f"{missing}: listed in the manifest but missing")

    for entry in images:
        path = root / entry["file"]
        label = entry["file"]
        if not path.exists():
            errors.append(f"{label}: missing")
            continue
        data = path.read_bytes()
        if len(data) != SIZE:
            errors.append(f"{label}: size is {len(data)}, expected {SIZE}")
        expected_digest = entry.get("sha256") or entry.get("sanitized_sha256")
        digest = sha256(data)
        if digest != expected_digest:
            errors.append(f"{label}: sha256 mismatch")

        if entry.get("kind") == "coreboot":
            if data[0x10:0x14] != INTEL_DESCRIPTOR_SIGNATURE:
                errors.append(f"{label}: missing Intel flash-descriptor signature")
            if not entry.get("flashable_as_is"):
                errors.append(f"{label}: coreboot entry is not marked flashable as-is")
            if all(byte == 0xFF for byte in data[:0x600000]):
                errors.append(f"{label}: low 6 MiB is blank; this is not a flashable coreboot image")
            if entry.get("diagnostics_compiled_in") is False:
                for marker in (b"S3DIAG", b"S3CANARY", b"GPUPROBE"):
                    if marker in data:
                        errors.append(f"{label}: diagnostic marker {marker.decode()} is present")
        elif entry.get("kind") == "apple":
            if not entry.get("erased_ranges"):
                errors.append(f"{label}: Apple entry has no erased-range metadata")

        for region in entry.get("erased_ranges", []):
            lo = int(region["start"], 16)
            hi = int(region["end"], 16)
            if any(byte != 0xFF for byte in data[lo:hi]):
                errors.append(f"{label}: region {lo:#x}-{hi:#x} is not fully erased")
        serial_hits = len(SERIAL_LIKE.findall(data))
        uuid_hits = len(UUID_LIKE.findall(data))
        if serial_hits:
            errors.append(f"{label}: contains {serial_hits} Apple-serial-like ASCII strings")
        if uuid_hits:
            errors.append(f"{label}: contains {uuid_hits} UUID-like ASCII strings")

    for path in sorted(root.rglob("*")):
        if (
            not path.is_file()
            or path.suffix in {".bin", ".pyc"}
            or ".git" in path.parts
            or "__pycache__" in path.parts
        ):
            continue
        try:
            text = path.read_text(errors="ignore")
        except UnicodeDecodeError:
            continue
        local_home = "/home/" + "linux"
        if local_home in text:
            errors.append(f"{path.relative_to(root)}: contains a local absolute path")

    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print("PASS: 6 release images match the manifest; coreboot images have flash descriptors,")
    print("      Apple erased regions are blank, and no serial-like/UUID-like ASCII strings")
    print("      or local paths were found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
