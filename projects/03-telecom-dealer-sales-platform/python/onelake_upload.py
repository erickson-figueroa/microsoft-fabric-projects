"""Upload pre-cleaned files to the Lakehouse Files area, keeping the SharePoint folder tree.

OneLake speaks the ADLS Gen2 API, so the standard Azure SDK works against it. Authentication uses Microsoft Entra ID
(a service principal with Contributor on the workspace, or the signed-in user); no keys are stored in code.

Usage:
    python onelake_upload.py --workspace DEV --lakehouse dev_lakehouse --source ./clean --folder RecargaPrepago
"""
from __future__ import annotations

import argparse
import logging
from pathlib import Path

from azure.identity import DefaultAzureCredential
from azure.storage.filedatalake import DataLakeServiceClient

ONELAKE = "https://onelake.dfs.fabric.microsoft.com"
log = logging.getLogger("onelake_upload")


def upload(workspace: str, lakehouse: str, source: Path, folder: str) -> int:
    service = DataLakeServiceClient(ONELAKE, credential=DefaultAzureCredential())
    fs = service.get_file_system_client(workspace)
    base = f"{lakehouse}.Lakehouse/Files/{folder}"
    count = 0
    for path in sorted(p for p in source.rglob("*") if p.is_file()):
        target = f"{base}/{path.relative_to(source).as_posix()}"
        with path.open("rb") as fh:
            fs.get_file_client(target).upload_data(fh, overwrite=True)
        log.info("uploaded %s (%.1f MB)", target, path.stat().st_size / 1e6)
        count += 1
    return count


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--workspace", required=True)
    ap.add_argument("--lakehouse", required=True)
    ap.add_argument("--source", type=Path, required=True)
    ap.add_argument("--folder", required=True, help="same name as the SharePoint source folder")
    a = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    log.info("%d files uploaded", upload(a.workspace, a.lakehouse, a.source, a.folder))


if __name__ == "__main__":
    main()
