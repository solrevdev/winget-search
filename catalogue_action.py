"""Build the existing search site for an independent local-manifest repository."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile

from build_site import build_site
from extract_packages import EnhancedJSONEncoder, extract_package_info, find_latest_version_dirs

SOURCE = Path(__file__).resolve().parent


def within(checkout, value):
    path = (checkout / value).resolve()
    if path == checkout or checkout not in path.parents:
        raise ValueError("source and output must be checkout subdirectories")
    return path


def generate(checkout, source, output, repository, base_url):
    checkout = Path(checkout).resolve()
    root = within(checkout, source)
    out = within(checkout, output)
    if not root.is_dir():
        raise ValueError("manifest directory does not exist")
    if root == out or root in out.parents or out in root.parents:
        raise ValueError("source and output must be separate")
    if out.exists() and any(out.iterdir()):
        raise ValueError("output directory must be empty")
    packages = []
    for _, directory in find_latest_version_dirs(root).values():
        info = extract_package_info(directory)
        if not info:
            continue
        relative = Path(directory).resolve().relative_to(checkout)
        # PowerShell single-quoted paths preserve literal characters and spaces.
        command_path = ".\\" + str(relative.as_posix()).replace("/", "\\")
        if any(ord(c) < 32 for c in command_path):
            raise ValueError("manifest path contains control characters")
        info["installCommand"] = "winget install --manifest '" + command_path.replace("'", "''") + "'"
        packages.append(info)
    packages.sort(key=lambda item: item["id"].casefold())
    catalog = {"packages": packages, "metadata": {
        "total": len(packages), "source": repository,
        "extracted_at": datetime.now(timezone.utc).isoformat()}}
    with tempfile.TemporaryDirectory() as tmp:
        data = Path(tmp) / "packages.json"
        data.write_text(json.dumps(catalog, cls=EnhancedJSONEncoder, ensure_ascii=False), encoding="utf-8")
        return build_site(SOURCE, out, data, base_url, local_repository=repository)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", type=Path, required=True)
    parser.add_argument("--source", default="manifests")
    parser.add_argument("--output", default="public")
    parser.add_argument("--repository", required=True)
    parser.add_argument("--base-url", required=True)
    args = parser.parse_args()
    generate(args.checkout, args.source, args.output, args.repository, args.base_url)


if __name__ == "__main__":
    main()
