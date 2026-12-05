"""Run the required checks in order and save their output as Markdown."""

from datetime import datetime, timezone
import os
from pathlib import Path
import shlex
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "reports" / "ci"
CHECKS = {
    "Black": [
        "black",
        "--check",
        "--diff",
        "src",
        "tests",
        "scripts",
        "vulture_whitelist.py",
    ],
    "Flake8": ["flake8", "src", "--extend-ignore=E203,CCR001"],
    "Когнитивная сложность": [
        "flake8",
        "src",
        "--select=CCR001",
        "--max-cognitive-complexity=7",
    ],
    "Pyrefly": ["pyrefly", "check"],
    "Vulture": ["vulture", "src", "tests", "vulture_whitelist.py"],
    "Bandit": ["bandit", "-r", "src"],
    "Pytest": ["pytest", "-v"],
}


def keyboard_text(text):
    return "".join(
        (
            char
            if char in "\n\r\t"
            or " " <= char <= "~"
            or "А" <= char <= "я"
            or char in "Ёё"
            else char.encode("unicode_escape").decode("ascii")
        )
        for char in text
    )


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    report = OUTPUT / "report.md"
    report.write_text(
        "# Результаты проверок\n\n"
        f"Дата (UTC): {datetime.now(timezone.utc).isoformat()}\n\n"
        f"Коммит: `{os.getenv('GITHUB_SHA', 'локальный запуск')}`\n\n"
        f"Python: {sys.version.split()[0]}\n\n"
        "Проверки выполнены по порядку из задания. "
        "Полный вывод каждой проверки можно раскрыть ниже.\n",
        encoding="utf-8",
    )
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    for number, (name, arguments) in enumerate(CHECKS.items(), start=1):
        command = [sys.executable, "-m", *arguments]
        print(f"\n{number}. {name}", flush=True)
        result = subprocess.run(
            command,
            cwd=ROOT,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding="utf-8",
            errors="replace",
        )
        output = keyboard_text(result.stdout)
        print(output, end="", flush=True)
        (OUTPUT / f"{number}.txt").write_text(output, encoding="utf-8")
        status = "Пройдено" if result.returncode == 0 else "Не пройдено"
        shown_command = shlex.join(["python", "-m", *arguments])
        with report.open("a", encoding="utf-8") as file:
            file.write(
                f"\n## {number}. {name}\n\n"
                f"{status}. Код возврата: **{result.returncode}**.\n\n"
                f"Команда: `{shown_command}`\n\n"
                "<details>\n<summary>Полный вывод</summary>\n\n~~~~text\n"
                + (output or "Замечаний нет, вывод пуст.\n")
                + "~~~~\n\n</details>\n"
            )
        if result.returncode:
            return result.returncode
    with report.open("a", encoding="utf-8") as file:
        file.write("\nВсе шесть проверок и pytest пройдены.\n")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
