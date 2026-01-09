# CodeReview CLI

A fast, terminal-based **code review and debugging CLI** powered by AI.  
Analyze source files, pasted code, or error tracebacks with clean console output and structured reports.

---

## Features

- Review source code files
- Paste code directly via stdin
- Analyze error tracebacks
- Colorized console output (errors, issues, success)
- Export results to **JSON** or **Markdown**
- Language-aware reviews
- Designed for scripting & CI pipelines

---

## Installation

```bash
pip install -r requirements.txt
```

## Required packages

- `colorama`

- `Python 3.9+`

## Usage

### Review a code file

```bash
codereview file example.py -l python -o output.json
```

### Paste code from stdin

```bash
codereview paste -l javascript -o output.json
```

### Analyze an error traceback

```bash
codereview error traceback.txt -l python -o report.md
```

## Commands

### Command → Description

- `file` → Review a source code file
- `paste` → Paste code via stdin
- `error` → Analyze a traceback
  
### Options

#### **Flag → Description**

- `-l, --lang` → Programming language (required)
- `-o, --output` → Output file path
- `-h, --help` → Show help Output Formats

### **JSON → structured machine-readable output**

### **Markdown → human-readable reports**

### **Console → instant colored feedback**

```bash
Project Structure
├── cli.py
├── review.py
├── README.md
├── LICENSE.md
└── requirements.txt
```

## Designed For

- `Competitive programmers`

- `Students & learners`

- `CI/CD pipelines`

- `Code quality automation`

- `Debugging assistants`

---

## Notes

- Internet access required for AI reviews

- Ensure API keys are properly configured

- Output files are written relative to where the CLI is run

## Author

`Ruhaan`
Built for speed, clarity, and developer ergonomics.

## License

This project is licensed under the `MIT License`.See `LICENSE.md`for details.

---
