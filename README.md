# Nmap Intelligence Console (NIC)

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Nmap](https://img.shields.io/badge/Nmap-required-4682B4)
![Gemini](https://img.shields.io/badge/LLM-Google%20Gemini-8E75B2?logo=googlegemini&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green.svg)

A desktop GUI for Nmap with an AI analyst built in. You describe a scan in plain English, NIC runs the matching Nmap command, streams the output live, and Google Gemini explains what the results mean and what to look at next.

Built as an ethical-hacking course project (2025).

## Features

- **Plain-English scans.** Type "scan localhost for open ports" and NIC builds and runs the Nmap command.
- **AI analysis.** Gemini explains open ports, services and likely weaknesses, and suggests next steps.
- **Two modes.**
  - *Task mode* runs a single command.
  - *Agent mode* chains steps on its own: find the local interface, scan the subnet, then analyze each host.
- **Single scanning tool.** The model is given one tool, `execute_nmap`, plus a reporting tool.
- **Conversational follow-ups.** Ask questions about the last scan; the chat keeps context.
- **Live console.** Raw Nmap output streams in real time next to the AI insight.
- **Two analysis styles.** *Educational* (explains as it goes) or *Focus* (short report).
- **Model choice.** Pick between Gemini Flash and Pro models from a dropdown.
- **Dark UI** built with `customtkinter`. Settings persist in a local SQLite file.

## Requirements

- Python 3.10+
- Nmap on your `PATH` (`sudo apt install nmap` on Debian/Kali)
- A Google Gemini API key
- Linux (Kali recommended) or macOS. Windows is not supported (the executor uses `os.setsid`).

## Installation

```bash
git clone https://github.com/ammarazez11/NIC-Project.git
cd NIC-Project
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
./start_nic.sh        # or: python3 main.py
```

1. Paste your Gemini API key in the top bar and click **Save**.
2. Pick a model (default `gemini-2.5-flash`).
3. Type a request such as *"Discover devices on my local network"* and click **EXECUTE**.
4. Read the **Raw Output** and **AI Insight** tabs, then ask follow-up questions in the chat.

Some scan types (for example `-sS`) need root. Run with `sudo` or stick to unprivileged scans.

## Project structure

```
core/
  ai_handler.py   Gemini client, tool calling and agent loop
  executor.py     Runs Nmap and streams output
  prompts.py      System prompts for each analysis style
ui/
  main_window.py  customtkinter interface
database.py       Local settings (API key, theme, model)
main.py           Entry point
```

## Security notes

- Your API key is stored only in a local `nic_app.db` file, which is git-ignored. Never commit it.
- **Known limitation:** the command the model returns is run through a shell (`shell=True`) without checking that it is an Nmap command. Treat NIC as a lab tool and run it in an isolated VM. Validating commands against an allow-list is on the roadmap.
- **Only scan networks you own or have written permission to test.** Unauthorized scanning is illegal in many countries.

## Troubleshooting

- **"Malformed function call"**: switch to a stronger model (for example `gemini-2.5-flash`) or simplify the prompt.
- **Permission denied**: the scan type needs root privileges.

## License

[MIT](LICENSE)
