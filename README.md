# PCB-Checker
project made to read and analyse gerber files and give feedback to the user. It is using PCB tools library to read and parse geometrical data of traces and drill holes in the board, then using custom logic it will assess the distances between elements and compare t0 current standards. It features a simple text menu for users ease of use, step by step instructions and feedback after the analysis is done.
# 🛠️ PCB Checker

<!-- Badges - fill in as you set up CI, PyPI, etc. -->
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![Build](https://img.shields.io/github/actions/workflow/status/bananbabiker/pcb-checker/ci.yml)
![License](https://img.shields.io/github/license/bananbabiker/pcb-checker)


A Python-based PCB (Printed Circuit Board) analysis tool built to automate the review of Gerber files. This project validates trace and drill spacing, checks for manufacturing rule violations, and offers transparent feedback—designed to help engineers speed up hardware design quality checks.

## Features

- Reads and parses Gerber files with [pcb-tools](https://github.com/curzona/pcb-tools)
- Analyzes traces and drill holes using geometric algorithms
- Customizable rules for trace spacing, drill spacing, and diameter
- Detailed console feedback—shows pass/fail status, smallest spacings, and violation details
- CLI workflow for interactive use

## Why I Built This

As an electrical and electronic engineering student focusing on data-driven design, I created this project to understand PCB design constraints and quality control processes. It forms part of my portfolio for applying to automotive and F1 teams—demonstrating both software and hardware awareness.

## How It Works

1. **Input:** Accepts Gerber files with traces or drill info.
2. **Analysis:** Calculates all pairwise spacings between traces/arcs/drills, flags violations, and prints actionable results.
3. **User Choices:** Menu-driven command-line interface lets you select which file and which analysis (traces or drills) to run.

## Usage
To analyze a PCB Gerber file, run: 
```python main.py```


Follow the interactive menu to select trace or drill analysis.  
When prompted, enter the absolute path to your Gerber file.  
The tool will automatically check spacing, report any violations, and print a summary.

**Example session:**
```Welcome to python gerber analyser!.
Select an option:
1 - Analyse traces 
2 - Analyse drill holes Type 
“quit” to exit program
Please enter absolute path to gerber file with traces:
/home/user/project/board.GTL
TRACE ANALYSIS Analysing 75 lines and 5 arcs
… Minimum required spacing: 0.20 mm 
ALL TRACES PASS SPACING REQUIREMENTS!
Pass rate: 100.0% 
Smallest spacing between any two traces: 0.25 mm
```









