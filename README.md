# AI RTL Reviewer

AI RTL Reviewer is a small experiment that combines Verible lint output with
lightweight Python analysis for SystemVerilog/Verilog review workflows.

The current prototype can:

- run `verible-verilog-lint` on an RTL file
- classify selected lint rules by severity
- generate a Markdown RTL review report
- detect simple FSM states and `next_state` transitions
- generate Graphviz DOT and PNG FSM diagrams
- analyze either a single RTL file or a whole RTL directory

## Project Layout

```text
.
├── review.py              # Verible lint wrapper and Markdown report generator
├── fsm_detector.py        # Simple FSM state/transition extractor
├── rtl/                   # Example RTL inputs
├── reports/               # Example generated reports
├── fsm.dot                # Latest FSM graph in Graphviz DOT format
├── fsm.png                # Latest FSM graph image
├── report.md              # Latest lint report
├── fsm_report.md          # Latest FSM report
└── reports/               # Batch reports and per-file FSM graphs
```

## Requirements

- Python 3.9+
- Verible, especially `verible-verilog-lint`
- Graphviz, for generating `fsm.png` from `fsm.dot`

Install Verible from the official project:

https://github.com/chipsalliance/verible

There are currently no third-party Python package dependencies.

## Usage

Generate an RTL lint review:

```bash
python3 review.py rtl/wv_controller.v -o report.md
```

Generate a review for every RTL file under a directory:

```bash
python3 review.py rtl/
```

This creates a summary at `reports/rtl_review.md`, plus per-file reports and FSM
graphs under `reports/`.

Generate an FSM analysis report:

```bash
python3 fsm_detector.py rtl/wv_controller.v -o fsm_report.md
```

Generate FSM analysis for every RTL file under a directory:

```bash
python3 fsm_detector.py rtl/
```

If Graphviz is not installed, you can still generate text reports and DOT files:

```bash
python3 review.py rtl/wv_controller.v --no-png
python3 fsm_detector.py rtl/wv_controller.v --no-png
```

You can also run the tools on another RTL file:

```bash
python3 review.py path/to/design.sv -o reports/design_review.md
python3 fsm_detector.py path/to/design.sv -o reports/design_fsm.md
```

## Example Output

- `report.md` shows Verible lint findings grouped into HIGH, MEDIUM, LOW, and INFO.
- `fsm_report.md` lists detected FSM states and transitions.
- `fsm.dot` and `fsm.png` show the detected FSM graph.
- `reports/rtl_review.md` summarizes directory-wide review results.

## Roadmap

- Add an AI summarizer for lint findings
- Improve Verilog parsing with a structured parser instead of regular expressions
- Export reports with richer review recommendations
- Add tests for lint classification and FSM extraction

## License

No license has been selected yet. Add a license before publishing if you want
others to reuse or modify the project.
