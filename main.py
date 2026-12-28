
import argparse
import sys

from parser import parse_text, write_dot


def main():
    cli = argparse.ArgumentParser(
        description="Syntax analyzer"
    )

    cli.add_argument(
        "input",
        help="Input source file"
    )

    cli.add_argument(
        "output",
        help="Output DOT file"
    )

    args = cli.parse_args()

    try:
        with open(args.input, "r", encoding="utf-8") as f:
            source = f.read()

    except OSError as exc:
        print(
            f"Ошибка чтения файла '{args.input}': {exc}",
            file=sys.stderr
        )
        sys.exit(1)

    tree, errors = parse_text(source)

    if errors:
        for error in errors:
            print(error, file=sys.stderr)

        sys.exit(1)

    try:
        write_dot(tree, args.output)

    except OSError as exc:
        print(
            f"Ошибка записи файла '{args.output}': {exc}",
            file=sys.stderr
        )
        sys.exit(1)

    print(f"Разбор успешно завершён.")
    print(f"Дерево записано в файл: {args.output}")


if __name__ == "__main__":
    main()
