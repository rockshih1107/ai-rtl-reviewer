import argparse
import re
import shutil
import subprocess
from pathlib import Path


def parse_args():
    parser = argparse.ArgumentParser(
        description="Extract simple FSM states and next_state transitions from RTL."
    )
    parser.add_argument("rtl_file", nargs="?", default="rtl/wv_controller.v")
    parser.add_argument("-o", "--output", default="fsm_report.md")
    parser.add_argument("--dot-output", default="fsm.dot")
    parser.add_argument("--png-output", default="fsm.png")
    parser.add_argument("--no-png", action="store_true")
    return parser.parse_args()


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


def build_dot(transitions):
    lines = [
        "digraph FSM {",
        "    rankdir=LR;",
        "    node [shape=circle];",
    ]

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


def analyze_fsm(rtl_file, dot_output="fsm.dot", png_output="fsm.png", generate_png=True):
    rtl_path = Path(rtl_file)
    if not rtl_path.exists():
        raise FileNotFoundError(f"RTL file not found: {rtl_path}")

    rtl = rtl_path.read_text(encoding="utf-8")
    states = detect_states(rtl)
    transitions = detect_transitions(rtl, states)

    dot_path = Path(dot_output)
    png_path = Path(png_output)
    dot_path.write_text(build_dot(transitions), encoding="utf-8")

    png_status = ""
    if generate_png:
        png_status = render_png(dot_path, png_path)

    return states, transitions, png_status


def main():
    args = parse_args()

    try:
        states, transitions, png_status = analyze_fsm(
            args.rtl_file,
            dot_output=args.dot_output,
            png_output=args.png_output,
            generate_png=not args.no_png,
        )
    except FileNotFoundError as error:
        raise SystemExit(str(error))

    Path(args.output).write_text(
        build_report(
            args.rtl_file,
            states,
            transitions,
            args.dot_output,
            args.png_output,
            png_status if not args.no_png else "disabled",
        ),
        encoding="utf-8",
    )

    print(f"Generated {args.output}")
    print(f"Generated {args.dot_output}")
    if not args.no_png and not png_status:
        print(f"Generated {args.png_output}")
    elif png_status:
        print(png_status)


if __name__ == "__main__":
    main()
