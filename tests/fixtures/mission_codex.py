"""Binario Codex simulado mediante el intérprete Python de las pruebas."""

import json
import os
import sys


VERSION = b"codex-cli 0.166.0\n"
HELP = b"--model --config --sandbox workspace-write --cd --json stdin\n"
FEATURES = b"multi_agent stable false\n"
USAGE = {
    "input_tokens": 180, "cached_input_tokens": 50, "output_tokens": 24,
    "reasoning_output_tokens": 8,
}


def main(argv):
    if argv == ["--version"]:
        sys.stdout.buffer.write(VERSION)
    elif argv == ["-c", "features.multi_agent=false", "features", "list"]:
        sys.stdout.buffer.write(FEATURES)
    elif argv[-1:] == ["--help"]:
        sys.stdout.buffer.write(HELP)
    else:
        stdin = sys.stdin.buffer.read().decode("utf-8")
        print(json.dumps({"type": "fixture.input", "argv": argv, "cwd": os.getcwd(), "stdin": stdin}))
        print(json.dumps({"type": "turn.completed", "usage": USAGE}), flush=True)
        if argv[0] == "--flood":
            sys.stdout.buffer.write(b" " * 2048)
            sys.stderr.buffer.write(b"E" * 2048)


if __name__ == "__main__":
    main(sys.argv[1:])
