# Nmap Intelligence Console (NIC) - Walkthrough

## Overview
The Nmap Intelligence Console (NIC) is now fully implemented. It provides a GUI interface to interact with `nmap` using Google's Gemini AI as an intermediary.

## Features Implemented
- **Modern UI**: Built with `customtkinter` (Dark mode default).
- **AI Integration**: Uses `google-generativeai` (Gemini 2.0 Flash Exp) to interpret prompts and analyze results.
- **Threaded Execution**: Runs `nmap` scans in the background without freezing the UI.
- **Database**: Stores API Key and Theme settings in `nic_app.db`.
- **Autonomy Control**: Toggle between "Human-in-the-loop" (Ask for approval) and "Auto-Pilot".
- **Modes & Styles**: Supports Task/Agent modes and Educational/Focus analysis styles.

## How to Run
1.  **Set up Virtual Environment (Recommended for Kali Linux)**:
    ```bash
    # Create a virtual environment
    python3 -m venv venv

    # Activate the virtual environment
    source venv/bin/activate
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Launch the App**:
    ```bash
    python main.py
    ```

3.  **Configuration**:
    - Enter your Google Gemini API Key in the top bar.
    - Click "Save". The status should change to "Key Saved".

4.  **Usage**:
    - Enter a prompt in the sidebar (e.g., "Scan localhost for open ports").
    - Select Mode (Task/Agent) and Style (Educational/Focus).
    - Click "EXECUTE".
    - **If Autonomy is OFF**: A popup will ask you to approve the command.
    - **If Autonomy is ON**: The command runs immediately.
    - Watch the "Debug Console" for logs.
    - View results in "Raw Output" and AI analysis in "AI Insight".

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
