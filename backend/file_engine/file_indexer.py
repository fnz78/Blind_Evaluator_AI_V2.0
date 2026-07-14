from pathlib import Path

from backend.file_engine.file_discovery import (
    scan_files
)


def build_file_index():

    files = scan_files()

    indexed_files = {}

    counter = 1

    for file_path in files:

        file_name = Path(file_path).stem

        friendly_name = (

            file_name
            .replace("_", " ")
            .replace("-", " ")
        )

        indexed_files[counter] = {

            "name": friendly_name,
            "path": file_path
        }

        counter += 1

    return indexed_files