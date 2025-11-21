# Project Specification: Nmap Intelligence Console (NIC)

## 1. Project Overview
**Title:** Nmap Intelligence Console (NIC)
**Description:** A desktop-based GUI application that acts as an AI-intermediary between the user and the Kali Linux `nmap` tool. It leverages Google's Gemini 2.5 Flash model to interpret user intent, execute network scans, and analyze results. The app handles state management, execution logic, and detailed error handling, while the AI focuses on reasoning and analysis.

## 2. Technology Stack
*   **Language:** Python 3.10+
*   **GUI Framework:** `customtkinter` (Modern, Dark-mode friendly)
*   **AI Provider:** `google-generativeai` (Gemini 2.5 Flash API)
*   **Database:** `sqlite3` (Local storage for settings)
*   **Process Management:** `subprocess` (for command execution) & `threading` (to keep GUI responsive during scans).

---

## 3. Database Design (SQLite)
**File Name:** `nic_app.db`

### Table: `settings`
*Stores persistent user configuration so they don't need to re-enter data.*
| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | INTEGER PK | Single row enforcement (ID always 1). |
| `api_key` | TEXT | The Google Gemini API Key. |
| `theme_mode` | TEXT | "Dark" or "Light" (Default: Dark). |

---

## 4. User Interface (UI) Architecture
The UI must be divided into clear sections using `CTFrames`.

### A. Top Bar (Configuration)
*   **API Key Field:** Input field (masked with `*`).
*   **Save Button:** Commits key to SQLite.
*   **Connection Status:** A small label indicating if the Gemini API connection is valid.

### B. Control Panel (Left Sidebar or Top Section)
*   **Prompt Input:** Large text entry for user commands (e.g., "Scan 192.168.1.5").
*   **Mode Switch 1: Operational Mode** (Segmented Button or Switch)
    *   **State A (Task Mode):** Single-shot execution. AI receives instruction -> Executes -> Reports.
    *   **State B (Agent Mode):** Planning execution. AI creates a step-by-step plan.
*   **Mode Switch 2: Analysis Style** (Dropdown)
    *   **Option A (Educational):** Explains flags, theory, and deep details.
    *   **Option B (Focus):** Brief summary, raw results, next steps only.
*   **Mode Switch 3: Autonomy** (Switch)
    *   **OFF (Human-in-the-loop):** Application pauses before running `subprocess`. Requires User click "Approve".
    *   **ON (Auto-Pilot):** Application runs commands immediately without confirmation.

### C. Debug Console (Bottom/Footer)
*   **Component:** Scrollable Text Box (Read-only).
*   **Function:** Logs **everything**.
*   **Log Format:** `[TIMESTAMP] [SOURCE] Message`
    *   *Example:* `[10:00:01] [SYSTEM] Mode switched to Agent.`
    *   *Example:* `[10:00:05] [AI_STATE] Processing prompt...`
    *   *Example:* `[10:00:06] [WORKFLOW] Waiting for Nmap execution (PID: 1234)...`

### D. Results View (Main Center Area)
*   **Tab 1: Raw Output:** Displays the exact STDOUT from the terminal command.
*   **Tab 2: AI Insight:** Displays the Gemini analysis based on the selected **Analysis Style**.

---

## 5. Functional Logic & Workflow

### Threading Requirement
**Critical:** Network scans take time. The `subprocess.run` command must happen in a **separate thread** so the GUI does not freeze. The "Debug Console" must update dynamically while the scan is running.

### Error Handling
1.  **Syntax Errors:** If Nmap fails (exit code != 0), capture STDERR. Feed this back to the AI with the prompt: *"The command failed with this error. Analyze why and propose a fix."*
2.  **Empty Results:** If Nmap returns nothing, inform the AI to check connectivity.

### The Workflow Loop
1.  **Input:** User enters prompt + Toggles settings.
2.  **Prompt Engineering:** App constructs the System Prompt (see Section 6).
3.  **AI Request:** App sends prompt to Gemini.
4.  **Tool Call:** Gemini returns a **Function Call** (`execute_command`).
5.  **Interception:**
    *   If **Autonomy = OFF**: App displays a Popup/Dialog: *"AI wants to run: [COMMAND]. Approve?"*
    *   If **Autonomy = ON**: Proceed immediately.
6.  **Execution:** App runs command via `subprocess`, captures output.
7.  **Feedback:** App sends output back to Gemini.
8.  **Final Response:** Gemini analyzes output based on **Analysis Style**.

---

## 6. System Prompts (The "Brain")

The application must dynamically inject these instructions based on UI toggles.

### Base System Instruction
> "You are an elite cybersecurity assistant integrated into a Kali Linux environment. You have access to a tool named `execute_nmap`. You cannot run commands directly; you must output a specific Function Call request."

### Mode-Specific Instructions
*   **If Task Mode:**
    > "Your goal is to execute the single requested task efficiently. Run the scan, get the result, explain it, and terminate the session."
*   **If Agent Mode:**
    > "You are an autonomous agent. 1. Analyze the user's broad goal. 2. Break it down into sequential steps. 3. Execute step 1. 4. Wait for results. 5. Based on results, decide the next step. Do not try to do everything in one command."

### Style-Specific Instructions
*   **If Educational:**
    > "When explaining results, be verbose. Break down the syntax of the command used (flags). Explain the vulnerability theory. Treat the user as a student."
*   **If Focus:**
    > "Be extremely concise. Show the open ports/vulns. Suggest the immediate next command. No fluff."

---

## 7. Gemini API Implementation Details
*Use the `google.generativeai` library.*

### Tool Configuration
The AI must be configured with a tool definition for Nmap.

```python
tools = [
    {
        "function_declarations": [
            {
                "name": "execute_nmap",
                "description": "Executes an Nmap command in the terminal and returns the output.",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "command": {
                            "type": "STRING",
                            "description": "The full nmap command string (e.g., 'nmap -sV 192.168.1.1')"
                        }
                    },
                    "required": ["command"]
                }
            }
        ]
    }
]
```

### Code Snippet for Handling the Logic
*The application must handle the "Chat Session" object.*

```python
# Pseudocode for the Event Loop
chat = model.start_chat(history=[])

def on_send_click():
    user_input = input_field.get()
    
    # 1. Update Debug Log
    log(f"[USER] {user_input}")
    log("[AI] Generating response...")

    # 2. Send to Model
    response = chat.send_message(user_input)

    # 3. Check for Function Call
    if response.parts[0].function_call:
        cmd = response.parts[0].function_call.args['command']
        
        # 4. Autonomy Check
        if not autonomy_switch.get():
            user_approval = popup_ask_approval(cmd)
            if not user_approval:
                log("[SYSTEM] User denied command.")
                return

        # 5. Execution (Threaded)
        log(f"[PYTHON] Executing: {cmd}")
        output = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        # 6. Send Result back to AI
        log("[SYSTEM] Execution finished. Sending results to AI...")
        final_response = chat.send_message(
            Part.from_function_response(
                name="execute_nmap",
                response={"content": output.stdout}
            )
        )
        
        # 7. Display Analysis
        display_results(final_response.text)
```

---

## 8. Roadmap for the AI Coder
1.  **Phase 1:** Setup `CustomTkinter` skeleton with all buttons, inputs, and the debug console.
2.  **Phase 2:** Implement SQLite handling for the API key.
3.  **Phase 3:** Create the `ThreadedExecutor` class to handle `subprocess` without freezing the UI.
4.  **Phase 4:** Integrate Gemini API. Implement the logic to switch System Prompts based on UI state.
5.  **Phase 5:** Connect the loop: Prompt -> Tool Call -> Execute -> Result -> Analysis.