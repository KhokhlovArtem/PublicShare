#!/usr/bin/env python3

import json
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import quote

# Укажите владельца репозитория, его название и ветку.
OWNER = "KhokhlovArtem"
REPO = "PublicShare"
BRANCH = "main"

api_url = (
    f"https://api.github.com/repos/{quote(OWNER)}/{quote(REPO)}"
    f"/contents/tool?ref={quote(BRANCH)}"
)


def download(url):
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "server-bootstrap",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


try:
    entries = json.loads(download(api_url))
    playbooks = sorted(
        (
            item for item in entries
            if item["type"] == "file"
            and item["name"].lower().endswith((".yml", ".yaml"))
        ),
        key=lambda item: item["name"],
    )

    if not playbooks:
        sys.exit("В каталоге tool нет файлов .yml или .yaml.")

    print("Доступные playbook-файлы:")
    for number, item in enumerate(playbooks, start=1):
        print(f"  {number}. {item['name']}")

    choice = input("\nВведите номер файла: ").strip()

    if not choice.isdigit() or not 1 <= int(choice) <= len(playbooks):
        sys.exit("Некорректный номер.")

    selected = playbooks[int(choice) - 1]
    print(f"\nЗапуск: {selected['name']}\n", flush=True)

    with tempfile.TemporaryDirectory() as temp_dir:
        playbook_path = Path(temp_dir) / selected["name"]
        playbook_path.write_bytes(download(selected["download_url"]))

        result = subprocess.run(
            [
                "ansible-playbook",
                "-i", "localhost,",
                "-c", "local",
                "-e", "ansible_python_interpreter=/usr/bin/python3",
                str(playbook_path),
            ],
            check=False,
        )

    sys.exit(result.returncode)

except (urllib.error.URLError, OSError, ValueError) as error:
    sys.exit(f"Ошибка: {error}")
