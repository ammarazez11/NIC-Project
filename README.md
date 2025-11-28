# Nmap Intelligence Console (NIC) - Walkthrough
# Nmap Intelligence Console (NIC)

NIC is a modern, AI-powered graphical interface for Nmap, designed to bridge the gap between raw network scanning and actionable intelligence. It leverages Google's Gemini models to analyze scan results, provide educational insights, and even autonomously execute multi-step security assessments.

## Features

*   **AI-Powered Analysis**: Integrates Google Gemini (Flash/Pro) to explain Nmap results, identify vulnerabilities, and suggest next steps.
*   **Conversational Interface**: Chat with the AI about your scan results. The agent remembers context, allowing for deep-dive discussions.
*   **Real-Time Execution**: Watch Nmap commands execute in real-time with a streaming debug console.
*   **Smart Autonomy**:
    *   **Task Mode**: Executes single commands with precision.
    *   **Agent Mode**: Autonomous problem solving (e.g., "Scan network" -> Discovers IP -> Scans Subnet -> Analyzes Hosts).
    *   **Dynamic Discovery**: Automatically identifies local network interfaces and subnets before scanning.
*   **Flexible Configuration**:
    *   **Model Selection**: Choose between `gemini-2.5-flash`, `gemini-2.0-flash`, and others.
    *   **Analysis Styles**: Switch between "Educational" (verbose teaching) and "Focus" (concise reporting).
*   **Modern UI**: Built with `customtkinter` for a sleek, dark-themed experience.
*   **Persistent Settings**: API keys, themes, and model preferences are saved locally in SQLite.

## Requirements

### System Requirements
*   **Operating System**: Linux (Kali Linux recommended), macOS, or Windows.
*   **Nmap**: The core network scanning tool. Must be installed and accessible in your system's PATH.
    *   *Install on Debian/Kali*: `sudo apt install nmap`
*   **SQLite3**: Used for the local database. (Usually pre-installed on most systems).

### Python Requirements
*   **Python 3.10+**: Required for modern features.
*   **Dependencies**: Listed in `requirements.txt`.
    *   `customtkinter`: For the modern GUI.
    *   `google-generativeai`: For interacting with Gemini models.

## Installation

1.  **Clone the repository**:
    ```bash
    git clone <repository_url>
    cd EH_Project
    ```

2.  **Set up Virtual Environment** (Recommended):
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Install Nmap**:
    Ensure `nmap` is installed on your system and accessible in your PATH.
    *   Kali/Debian: `sudo apt install nmap`

## Usage

### Quick Start
Simply run the startup script:
```bash
./start_nic.sh
```

### Manual Start
```bash
source venv/bin/activate
python3 main.py
```

### Getting Started
1.  **API Key**: On first launch, enter your Google Gemini API Key in the top bar and click **Save**.
2.  **Select Model**: Choose your preferred AI model from the dropdown (default: `gemini-2.5-flash`).
3.  **Run a Scan**:
    *   Type a prompt like *"Scan localhost for open ports"* or *"Discover devices on my local network"*.
    *   Click **EXECUTE**.
4.  **Interact**:
    *   View raw Nmap output in the **Raw Output** tab.
    *   Read the AI's analysis in the **AI Insight** tab.
    *   Ask follow-up questions in the chat!

## Configuration

*   **Database**: Settings are stored in `nic_app.db`. You can inspect it with `sqlite3 nic_app.db`.
*   **Models**: The app supports various Gemini models. If you encounter errors with "Lite" models, try switching to the standard Flash model.

## Troubleshooting

*   **"Malformed Function Call"**: If the AI fails to execute a command, try switching to a more capable model (e.g., `gemini-2.5-flash`) or simplifying your prompt.
*   **Permission Denied**: Some Nmap scans (like `-sS`) require root privileges. Run the app with `sudo` if needed, or stick to unprivileged scans.

## Verification Steps
- [ ] Launch the app and verify the UI loads.
- [ ] Save a dummy API key and restart to verify persistence.
- [ ] Run a simple command (e.g., "list files in current dir" -> AI should try to run `ls` or similar if allowed, or just ask for nmap). *Note: The tool is restricted to `execute_nmap`, so ask for a network scan.*
- [ ] Try "Scan 127.0.0.1" and verify the flow.

## Database Access
The application stores configuration settings (API Key, Theme) in a local SQLite database file named `nic_app.db`.

To inspect the data:
1.  **Using Command Line**:
    ```bash
    sqlite3 nic_app.db
    sqlite> .headers on
    sqlite> .mode column
    sqlite> SELECT * FROM settings;
    sqlite> .quit
    ```
2.  **Data Stored**:
    - `id`: Primary Key (always 1 for single-user config).
    - `api_key`: The saved Google Gemini API Key.
    - `theme_mode`: Current UI theme ('Dark' or 'Light').
