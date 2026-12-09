#!/usr/bin/env python3
"""skarma 星魔兽 —— 入口。只做分发，不含逻辑。"""
import subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COMMANDS = {
    "view": "sight/view/view.py",
}

def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print("用法: python skarma.py <命令> [参数...]\n")
        for k, v in COMMANDS.items():
            print(f"  {k:<6} {v}")
        return
    cmd, rest = sys.argv[1], sys.argv[2:]
    if cmd not in COMMANDS:
        sys.exit("未知命令: " + cmd)
    sys.exit(subprocess.run([sys.executable, str(ROOT / COMMANDS[cmd]), *rest]).returncode)

if __name__ == "__main__":
    main()