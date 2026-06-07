import argparse
import re
import shutil
import subprocess
from pathlib import Path


RTL_EXTENSIONS = {".v", ".sv", ".vh", ".svh"}


def parse_args():
    parser = argparse.ArgumentParser(
        description="Extract simple FSM states and next_state transitions from RTL."
    )
    parser.add_argument("rtl_path", nargs="?", default="rtl/wv_controller.v")
    parser.add_argument("-o", "--output", default=None)
    parser.add_argument("--dot-output", default=None)
    parser.add_argument("--png-output", default=None)
    parser.add_argument("--no-png", action="store_true")
    return parser.parse_args()


def find_rtl_files(path):
    rtl_path = Path(path)
    if rtl_path.is_file():
        if rtl_path.name.endswith("_backup.v"):
            return []
        return [rtl_path]
    if rtl_path.is_dir():
        return sorted(
            item
            for item in rtl_path.rglob("*")
            if item.is_file()
            and item.suffix.lower() in RTL_EXTENSIONS
            and not item.name.endswith("_backup.v")
        )
    raise FileNotFoundError(f"RTL path not found: {rtl_path}")


def artifact_stem(rtl_file, base_path):
    base = Path(base_path)
    rtl_path = Path(rtl_file)

    if base.is_dir():
        stem = rtl_path.relative_to(base).with_suffix("").as_posix()
    else:
        stem = rtl_path.with_suffix("").name

    return stem.replace("/", "__").replace(" ", "_")


def detect_states(rtl):
    states = re.findall(r"\b([A-Z][A-Z0-9_]*)\s*=\s*\d+'[dDhH][0-9a-fA-F]+", rtl)
    return list(dict.fromkeys(states))


def find_matching_end(text, begin_pos):
    depth = 1

    for match in re.finditer(r"\b(begin|end)\b", text[begin_pos:], re.IGNORECASE):
        keyword = match.group(1).lower()
        absolute_end = begin_pos + match.end()

        if keyword == "begin":
            depth += 1
        elif keyword == "end":
            depth -= 1

        if depth == 0:
            return absolute_end

    return None


def extract_state_block(rtl, state):
    label = re.search(rf"\b{re.escape(state)}\s*:\s*begin\b", rtl)
    if not label:
        return ""

    begin_end = label.end()
    block_end = find_matching_end(rtl, begin_end)
    if block_end is None:
        return ""

    return rtl[begin_end:block_end]


def detect_transitions(rtl, states):
    transitions = []

    for state in states:
        block = extract_state_block(rtl, state)
        next_states = re.findall(r"\bnext_state\s*=\s*([A-Z][A-Z0-9_]*)", block)

        for next_state in next_states:
            transition = (state, next_state)
            if transition not in transitions:
                transitions.append(transition)

    return transitions


def build_dot(states, transitions):
    lines = [
        "digraph FSM {",
        "    rankdir=LR;",
        "    node [shape=circle];",
    ]

    if not states and not transitions:
        lines.append('    no_fsm [label="No FSM detected", shape=box];')

    for state in states:
        lines.append(f"    {state};")

    for src, dst in transitions:
        lines.append(f"    {src} -> {dst};")

    lines.append("}")
    return "\n".join(lines) + "\n"


def render_png(dot_path, png_path):
    if shutil.which("dot") is None:
        return "Graphviz 'dot' was not found; PNG was not generated."

    result = subprocess.run(
        ["dot", "-Tpng", str(dot_path), "-o", str(png_path)],
        capture_output=True,
        text=True,
        check=False,
    )

    if result.returncode != 0:
        return (result.stderr or result.stdout).strip()

    return ""


def build_report(rtl_file, states, transitions, dot_output, png_output, png_status):
    report = [
        "# FSM Analysis",
        "",
        f"File: `{rtl_file}`",
        "",
        "## Detected States",
        "",
    ]

    report.extend(f"- {state}" for state in states)
    if not states:
        report.append("- None")

    report.extend(["", "## Detected Transitions", ""])
    report.extend(f"- {src} -> {dst}" for src, dst in transitions)
    if not transitions:
        report.append("- None")

    report.extend(["", "## Graph Outputs", ""])
    report.append(f"- DOT: `{dot_output}`")
    if png_status:
        report.append(f"- PNG: not generated ({png_status})")
    else:
        report.append(f"- PNG: `{png_output}`")

    report.append("")
    return "\n".join(report)


def build_summary_report(results):
    report = [
        "# FSM Analysis Summary",
        "",
        "| File | States | Transitions | DOT | PNG |",
        "| --- | ---: | ---: | --- | --- |",
    ]

    for result in results:
        png = "not generated" if result["png_status"] else f"`{result['png_output']}`"
        report.append(
            f"| `{result['rtl_file']}` | {len(result['states'])} | "
            f"{len(result['transitions'])} | `{result['dot_output']}` | {png} |"
        )

    report.append("")
    return "\n".join(report)


def analyze_fsm(rtl_file, dot_output="fsm.dot", png_output="fsm.png", generate_png=True):
    rtl_path = Path(rtl_file)
    if not rtl_path.exists():
        raise FileNotFoundError(f"RTL file not found: {rtl_path}")

    dot_path = Path(dot_output)
    png_path = Path(png_output)
    dot_path.parent.mkdir(parents=True, exist_ok=True)
    png_path.parent.mkdir(parents=True, exist_ok=True)

    rtl = rtl_path.read_text(encoding="utf-8")
    states = detect_states(rtl)
    transitions = detect_transitions(rtl, states)

    dot_path.write_text(build_dot(states, transitions), encoding="utf-8")

    png_status = ""
    if generate_png:
        png_status = render_png(dot_path, png_path)

    return states, transitions, png_status


def analyze_path(rtl_path, output=None, dot_output=None, png_output=None, generate_png=True):
    input_path = Path(rtl_path)
    rtl_files = find_rtl_files(input_path)
    if not rtl_files:
        raise FileNotFoundError(f"No RTL files found under: {input_path}")

    is_batch = input_path.is_dir() or len(rtl_files) > 1
    results = []

    for rtl_file in rtl_files:
        stem = artifact_stem(rtl_file, input_path)
        file_dot = dot_output or ("reports/fsm/" + stem + ".dot" if is_batch else "fsm.dot")
        file_png = png_output or ("reports/fsm/" + stem + ".png" if is_batch else "fsm.png")
        file_report = "reports/fsm/" + stem + "_fsm.md" if is_batch else (output or "fsm_report.md")

        states, transitions, png_status = analyze_fsm(
            rtl_file,
            dot_output=file_dot,
            png_output=file_png,
            generate_png=generate_png,
        )

        Path(file_report).parent.mkdir(parents=True, exist_ok=True)
        Path(file_report).write_text(
            build_report(
                rtl_file,
                states,
                transitions,
                file_dot,
                file_png,
                png_status if generate_png else "disabled",
            ),
            encoding="utf-8",
        )

        results.append(
            {
                "rtl_file": str(rtl_file),
                "states": states,
                "transitions": transitions,
                "report": file_report,
                "dot_output": file_dot,
                "png_output": file_png,
                "png_status": png_status if generate_png else "disabled",
            }
        )

    if is_batch:
        summary_output = output or "fsm_report.md"
        Path(summary_output).write_text(build_summary_report(results), encoding="utf-8")

    return results


def main():
    args = parse_args()

    try:
        results = analyze_path(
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
        elif result["png_status"] != "disabled":
            print(result["png_status"])
    else:
        print(f"Analyzed {len(results)} RTL files")
        print(f"Generated {args.output or 'fsm_report.md'}")


if __name__ == "__main__":
    main()
