#!/usr/bin/env python3

import json
import readline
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

    names = [item["name"] for item in playbooks]

    print("Доступные playbook-файлы:")
    for name in names:
        print(f"  - {name}")

    def complete(text, state):
        matches = [name for name in names if name.startswith(text)]
        return matches[state] if state < len(matches) else None

    readline.set_completer(complete)
    readline.set_completer_delims("")
    readline.parse_and_bind("set show-all-if-ambiguous off")
    readline.parse_and_bind("set menu-complete-display-prefix off")
    readline.parse_and_bind("tab: menu-complete")

    choice = input("\nВведите имя файла (Tab — следующий вариант, Enter — запуск): ").strip()

    selected = next(
        (item for item in playbooks if item["name"] == choice),
        None,
    )

    if selected is None:
        sys.exit("Файл не найден в каталоге tool.")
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
