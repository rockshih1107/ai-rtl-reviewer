import argparse
import shutil
import subprocess
from pathlib import Path

from fsm_detector import analyze_fsm


RULE_SEVERITY = {
    "case-missing-default": "HIGH",
    "always-comb": "MEDIUM",
    "explicit-parameter-storage-type": "LOW",
    "trailing-spaces": "LOW",
    "no-trailing-spaces": "LOW",
}


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run Verible lint and create a Markdown RTL review report."
    )
    parser.add_argument("rtl_file", nargs="?", default="rtl/wv_controller.v")
    parser.add_argument("-o", "--output", default="report.md")
    parser.add_argument("--dot-output", default="fsm.dot")
    parser.add_argument("--png-output", default="fsm.png")
    parser.add_argument("--no-png", action="store_true")
    return parser.parse_args()


def classify_lint_line(line):
    for rule, severity in RULE_SEVERITY.items():
        if rule in line:
            return severity
    return "INFO"


def run_verible(rtl_file):
    if shutil.which("verible-verilog-lint") is None:
        return "", "verible-verilog-lint was not found in PATH."

    result = subprocess.run(
        ["verible-verilog-lint", str(rtl_file)],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout + result.stderr, ""


def group_lint_findings(lint_output):
    findings = {"HIGH": [], "MEDIUM": [], "LOW": [], "INFO": []}

    for line in lint_output.splitlines():
        if not line.strip():
            continue
        findings[classify_lint_line(line)].append(line)

    return findings


def build_report(
    rtl_file,
    lint_output,
    tool_error,
    states,
    transitions,
    dot_output,
    png_output,
    png_status,
):
    findings = group_lint_findings(lint_output)
    report = [
        "# RTL Review Report",
        "",
        f"File: `{rtl_file}`",
        "",
        "## Tool Status",
        "",
    ]

    if tool_error:
        report.append(f"- {tool_error}")
    elif lint_output.strip():
        report.append("- Verible lint completed.")
    else:
        report.append("- No Verible lint issues found.")

    report.append("")

    for severity in ("HIGH", "MEDIUM", "LOW", "INFO"):
        report.extend([f"## {severity}", ""])
        if findings[severity]:
            report.extend(f"- {item}" for item in findings[severity])
        else:
            report.append("- None")
        report.append("")

    report.extend(["## FSM States", ""])
    report.extend(f"- {state}" for state in states)
    if not states:
        report.append("- None")

    report.extend(["", "## FSM Transitions", ""])
    report.extend(f"- {src} -> {dst}" for src, dst in transitions)
    if not transitions:
        report.append("- None")

    report.extend(["", "## FSM Graph", ""])
    report.append(f"- DOT: `{dot_output}`")
    if png_status:
        report.append(f"- PNG: not generated ({png_status})")
    else:
        report.append(f"- PNG: `{png_output}`")

    report.append("")
    return "\n".join(report)


def main():
    args = parse_args()
    rtl_path = Path(args.rtl_file)
    output_path = Path(args.output)

    if not rtl_path.exists():
        raise SystemExit(f"RTL file not found: {rtl_path}")

    lint_output, tool_error = run_verible(rtl_path)
    states, transitions, png_status = analyze_fsm(
        rtl_path,
        dot_output=args.dot_output,
        png_output=args.png_output,
        generate_png=not args.no_png,
    )

    if args.no_png:
        png_status = "disabled"

    output_path.write_text(
        build_report(
            rtl_path,
            lint_output,
            tool_error,
            states,
            transitions,
            args.dot_output,
            args.png_output,
            png_status,
        ),
        encoding="utf-8",
    )

    print(f"Generated {output_path}")
    print(f"Generated {args.dot_output}")
    if not png_status:
        print(f"Generated {args.png_output}")
    else:
        print(png_status)


if __name__ == "__main__":
    main()
