import argparse
import shutil
import subprocess
from pathlib import Path

from fsm_detector import analyze_fsm, artifact_stem, find_rtl_files


RULE_SEVERITY = {
    "case-missing-default": "HIGH",
    "always-comb": "MEDIUM",
    "explicit-parameter-storage-type": "LOW",
    "trailing-spaces": "LOW",
    "no-trailing-spaces": "LOW",
}


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run Verible lint and create Markdown RTL review reports."
    )
    parser.add_argument("rtl_path", nargs="?", default="rtl/wv_controller.v")
    parser.add_argument("-o", "--output", default=None)
    parser.add_argument("--dot-output", default=None)
    parser.add_argument("--png-output", default=None)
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


def build_file_report(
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


def build_summary_report(results):
    report = [
        "# RTL Review Summary",
        "",
        "| File | High | Medium | Low | Info | FSM States | FSM Transitions | Report |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]

    for result in results:
        findings = result["findings"]
        report.append(
            f"| `{result['rtl_file']}` | {len(findings['HIGH'])} | "
            f"{len(findings['MEDIUM'])} | {len(findings['LOW'])} | "
            f"{len(findings['INFO'])} | {len(result['states'])} | "
            f"{len(result['transitions'])} | `{result['report']}` |"
        )

    report.extend(["", "## Notes", ""])
    report.append("- Per-file review reports and FSM graphs are generated under `reports/`.")
    report.append("- Files without an FSM will show zero states and transitions.")
    report.append("")
    return "\n".join(report)


def review_file(rtl_file, output, dot_output, png_output, generate_png):
    lint_output, tool_error = run_verible(rtl_file)
    states, transitions, png_status = analyze_fsm(
        rtl_file,
        dot_output=dot_output,
        png_output=png_output,
        generate_png=generate_png,
    )

    if not generate_png:
        png_status = "disabled"

    Path(output).parent.mkdir(parents=True, exist_ok=True)
    Path(output).write_text(
        build_file_report(
            rtl_file,
            lint_output,
            tool_error,
            states,
            transitions,
            dot_output,
            png_output,
            png_status,
        ),
        encoding="utf-8",
    )

    return {
        "rtl_file": str(rtl_file),
        "report": str(output),
        "dot_output": str(dot_output),
        "png_output": str(png_output),
        "png_status": png_status,
        "findings": group_lint_findings(lint_output),
        "tool_error": tool_error,
        "states": states,
        "transitions": transitions,
    }


def review_path(rtl_path, output=None, dot_output=None, png_output=None, generate_png=True):
    input_path = Path(rtl_path)
    rtl_files = find_rtl_files(input_path)
    if not rtl_files:
        raise FileNotFoundError(f"No RTL files found under: {input_path}")

    is_batch = input_path.is_dir() or len(rtl_files) > 1
    results = []

    for rtl_file in rtl_files:
        stem = artifact_stem(rtl_file, input_path)
        file_report = "reports/" + stem + "_review.md" if is_batch else (output or "report.md")
        file_dot = dot_output or ("reports/fsm/" + stem + ".dot" if is_batch else "fsm.dot")
        file_png = png_output or ("reports/fsm/" + stem + ".png" if is_batch else "fsm.png")

        results.append(
            review_file(
                rtl_file,
                output=file_report,
                dot_output=file_dot,
                png_output=file_png,
                generate_png=generate_png,
            )
        )

    if is_batch:
        summary_output = output or "reports/rtl_review.md"
        Path(summary_output).parent.mkdir(parents=True, exist_ok=True)
        Path(summary_output).write_text(build_summary_report(results), encoding="utf-8")

    return results


def main():
    args = parse_args()

    try:
        results = review_path(
            args.rtl_path,
            output=args.output,
            dot_output=args.dot_output,
            png_output=args.png_output,
            generate_png=not args.no_png,
        )
    except FileNotFoundError as error:
        raise SystemExit(str(error))

    if len(results) == 1:
        result = results[0]
        print(f"Generated {result['report']}")
        print(f"Generated {result['dot_output']}")
        if not result["png_status"]:
            print(f"Generated {result['png_output']}")
        else:
            print(result["png_status"])
    else:
        print(f"Analyzed {len(results)} RTL files")
        print(f"Generated {args.output or 'reports/rtl_review.md'}")


if __name__ == "__main__":
    main()
