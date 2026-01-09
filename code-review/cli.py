import argparse
import sys
import json
from pathlib import Path
from colorama import Fore, Style, init

init(autoreset=True)


def run_review(code: str, mode: str, lang: str):
    from review import getReviewFromGemini

    return getReviewFromGemini(code, lang, mode)


def read_file(file_path: str) -> str:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    return path.read_text(encoding="utf-8")


def resolve_output_path(output_file: str) -> Path:
    path = Path(output_file)
    return path if path.is_absolute() else Path.cwd() / path


def write_json(output: dict, output_file: str):
    output_path = resolve_output_path(output_file)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=4)
    print(Fore.GREEN + f"\nOutput saved to {output_path}")


def write_md(output: dict, output_file: str):
    from review import json_to_markdown

    output_path = resolve_output_path(output_file)
    md_str = json_to_markdown(output)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(md_str)

    print(Fore.GREEN + f"\nOutput saved to {output_path}")


def print_console_output(result: dict):
    printed = False

    if result.get("errors"):
        printed = True
        print(Fore.RED + Style.BRIGHT + "\nERRORS:")
        for err in result["errors"]:
            print(
                Fore.RED
                + f"  • Line {err.get('line', '?')}: {err.get('message', 'Unknown error')}"
            )

    if result.get("issues"):
        printed = True
        print(Fore.YELLOW + Style.BRIGHT + "\nISSUES:")
        for issue in result["issues"]:
            msg = issue.get("message") or issue.get("description", "Issue detected")
            print(Fore.YELLOW + f"  • {msg}")

    if not printed:
        print(Fore.GREEN + Style.BRIGHT + "\nNo issues found 🎉")


def review_file(file_path: str, output_file: str, lang: str):
    code = read_file(file_path)
    result = run_review(code, mode="review", lang=lang)
    print_console_output(result)
    write_json(result, output_file)


def review_paste(output_file: str, lang: str):
    print(
        Fore.CYAN
        + "Paste your code below. End input with Ctrl+D (Linux/Mac) or Ctrl+Z (Windows) + Enter:\n"
    )
    code = sys.stdin.read()

    if not code.strip():
        raise ValueError("No input provided")

    result = run_review(code, mode="review", lang=lang)
    print_console_output(result)
    write_json(result, output_file)


def debug_traceback(trace_file: str, output_file: str, lang: str):
    traceback_content = read_file(trace_file)
    result = run_review(traceback_content, mode="debug", lang=lang)
    print_console_output(result)
    write_md(result, output_file)


def print_banner():

    print(
        Fore.GREEN
        + """
    ██████╗ ██████╗ ██████╗ ███████╗██████╗ ███████╗██╗   ██╗██╗███████╗██╗    ██╗
    ██╔════╝██╔═══██╗██╔══██╗██╔════╝██╔══██╗██╔════╝██║   ██║██║██╔════╝██║    ██║
    ██║     ██║   ██║██║  ██║█████╗  ██████╔╝█████╗  ██║   ██║██║█████╗  ██║ █╗ ██║
    ██║     ██║   ██║██║  ██║██╔══╝  ██╔══██╗██╔══╝  ╚██╗ ██╔╝██║██╔══╝  ██║███╗██║
    ╚██████╗╚██████╔╝██████╔╝███████╗██║  ██║███████╗ ╚████╔╝ ██║███████╗╚███╔███╔╝
    ╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝╚═╝  ╚═╝╚══════╝  ╚═══╝  ╚═╝╚══════╝ ╚══╝╚══╝ 
                                                                                    
                        Analyze • Debug • Improve Code
    """
        + Style.RESET_ALL
    )


def main():
    print_banner()

    parser = argparse.ArgumentParser(description="CodeReview / CodeDebug CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    file_parser = subparsers.add_parser("file", help="Review a code file")
    file_parser.add_argument("file_path")
    file_parser.add_argument("-l", "--lang", required=True)
    file_parser.add_argument("-o", "--output", default="output.json")

    paste_parser = subparsers.add_parser("paste", help="Paste code from stdin")
    paste_parser.add_argument("-l", "--lang", required=True)
    paste_parser.add_argument("-o", "--output", default="output.json")

    error_parser = subparsers.add_parser("error", help="Analyze error traceback")
    error_parser.add_argument("trace_file")
    error_parser.add_argument("-l", "--lang", required=True)
    error_parser.add_argument("-o", "--output", default="output.md")

    args = parser.parse_args()

    try:
        if args.command == "file":
            review_file(args.file_path, args.output, args.lang)
        elif args.command == "paste":
            review_paste(args.output, args.lang)
        elif args.command == "error":
            debug_traceback(args.trace_file, args.output, args.lang)
    except Exception as e:
        print(Fore.RED + Style.BRIGHT + f"\nFatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
