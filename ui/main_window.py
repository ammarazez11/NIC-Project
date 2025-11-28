import customtkinter as ctk
import datetime
import database
import tkinter as tk
from core.executor import ThreadedExecutor
from core.ai_handler import AIHandler
from tkinter import messagebox

class NICApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Initialize DB
        database.init_db()
        self.settings = database.get_settings()
        
        # Initialize Executor
        self.executor = ThreadedExecutor()
        
        # Initialize AI
        self.ai = AIHandler(self.settings["api_key"])

        self.title("Nmap Intelligence Console (NIC)")
        self.geometry("1200x800")
        
        # Apply saved theme
        ctk.set_appearance_mode(self.settings["theme_mode"])

        # Grid configuration
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._create_top_bar()
        
        # Main Horizontal Paned Window (Sidebar vs Content)
        self.main_paned = tk.PanedWindow(self, orient=tk.HORIZONTAL, bg="#2b2b2b", sashwidth=4, sashrelief="flat")
        self.main_paned.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)
        
        self._create_sidebar()
        
        # Right Vertical Paned Window (Results vs Debug)
        self.right_paned = tk.PanedWindow(self.main_paned, orient=tk.VERTICAL, bg="#2b2b2b", sashwidth=4, sashrelief="flat")
        self.main_paned.add(self.right_paned, minsize=400, stretch="always")
        
        self._create_results_view()
        self._create_debug_console()
        
        # Load API Key into entry
        if self.settings["api_key"]:
            self.api_entry.insert(0, self.settings["api_key"])
            self.status_label.configure(text="Status: Key Loaded (Unverified)", text_color="orange")

    def _create_top_bar(self):
        """Top Bar: API Key, Model, Save, Status"""
        self.top_bar_frame = ctk.CTkFrame(self, height=50, corner_radius=0)
        self.top_bar_frame.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        self.top_bar_frame.grid_columnconfigure(1, weight=1)

        self.api_label = ctk.CTkLabel(self.top_bar_frame, text="Gemini API Key:")
        self.api_label.grid(row=0, column=0, padx=10, pady=10)

        self.api_entry = ctk.CTkEntry(self.top_bar_frame, placeholder_text="Enter API Key", show="*")
        self.api_entry.grid(row=0, column=1, sticky="ew", padx=10, pady=10)

        # Model Selection in Top Bar
        self.model_var = ctk.StringVar(value=self.settings.get("model_name", "gemini-2.5-flash"))
        self.model_option = ctk.CTkOptionMenu(
            self.top_bar_frame, 
            variable=self.model_var,
            values=["gemini-2.0-flash", "gemini-flash-latest", "gemini-2.5-flash-lite", "gemini-2.5-flash"],
            command=self.save_model_selection,
            width=150
        )
        self.model_option.grid(row=0, column=2, padx=5, pady=10)

        self.save_btn = ctk.CTkButton(self.top_bar_frame, text="Save", width=100, command=self.save_api_key)
        self.save_btn.grid(row=0, column=3, padx=10, pady=10)

        self.status_label = ctk.CTkLabel(self.top_bar_frame, text="Status: Disconnected", text_color="red")
        self.status_label.grid(row=0, column=4, padx=10, pady=10)

    def _create_sidebar(self):
        """Control Panel (Left Sidebar)"""
        self.sidebar_frame = ctk.CTkFrame(self.main_paned, width=250, corner_radius=0)
        # self.sidebar_frame.grid(row=1, column=0, rowspan=2, sticky="nsew") # Removed grid
        self.main_paned.add(self.sidebar_frame, minsize=200, stretch="never")
        
        self.sidebar_frame.grid_columnconfigure(0, weight=1)
        self.sidebar_frame.grid_rowconfigure(11, weight=1) # Push everything up

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="NIC Control", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # Prompt Input
        self.prompt_label = ctk.CTkLabel(self.sidebar_frame, text="Instruction / Prompt:")
        self.prompt_label.grid(row=1, column=0, padx=20, pady=(10, 0), sticky="w")
        self.prompt_entry = ctk.CTkTextbox(self.sidebar_frame, height=100)
        self.prompt_entry.grid(row=2, column=0, padx=20, pady=(5, 10), sticky="ew")

        self.run_btn = ctk.CTkButton(self.sidebar_frame, text="EXECUTE", fg_color="red", command=self.execute_prompt)
        self.run_btn.grid(row=3, column=0, padx=20, pady=10)

        self.stop_btn = ctk.CTkButton(self.sidebar_frame, text="STOP", fg_color="darkred", command=self.stop_execution)
        self.stop_btn.grid(row=4, column=0, padx=20, pady=(0, 10))

        self.reset_btn = ctk.CTkButton(self.sidebar_frame, text="RESET", fg_color="gray", command=self.reset_app)
        self.reset_btn.grid(row=5, column=0, padx=20, pady=(0, 10))

        # Mode Switch 1: Operational Mode
        self.mode_label = ctk.CTkLabel(self.sidebar_frame, text="Operational Mode:")
        self.mode_label.grid(row=6, column=0, padx=20, pady=(10, 0), sticky="w")
        self.mode_switch = ctk.CTkSegmentedButton(self.sidebar_frame, values=["Task", "Agent"])
        self.mode_switch.set("Task")
        self.mode_switch.grid(row=7, column=0, padx=20, pady=(5, 10))

        # Mode Switch 2: Analysis Style
        self.style_label = ctk.CTkLabel(self.sidebar_frame, text="Analysis Style:")
        self.style_label.grid(row=8, column=0, padx=20, pady=(10, 0), sticky="w")
        self.style_option = ctk.CTkOptionMenu(self.sidebar_frame, values=["Educational", "Focus"])
        self.style_option.grid(row=9, column=0, padx=20, pady=(5, 10))

        # Mode Switch 3: Autonomy
        self.autonomy_switch = ctk.CTkSwitch(self.sidebar_frame, text="Autonomy (Auto-Pilot)", command=self._update_autonomy_border)
        self.autonomy_switch.grid(row=10, column=0, padx=20, pady=(20, 10))

    def _create_results_view(self):
        """Results View (Main Center Area)"""
        self.results_frame = ctk.CTkFrame(self.right_paned, corner_radius=0, fg_color="transparent")
        self.results_frame.grid_rowconfigure(0, weight=1)
        self.results_frame.grid_columnconfigure(0, weight=1)
        
        self.right_paned.add(self.results_frame, minsize=200, stretch="always")

        self.tab_view = ctk.CTkTabview(self.results_frame)
        self.tab_view.grid(row=0, column=0, sticky="nsew")
        self.tab_view.add("Raw Output")
        self.tab_view.add("AI Insight")

        # Raw Output Tab
        raw_tab = self.tab_view.tab("Raw Output")
        self.raw_output_text = ctk.CTkTextbox(raw_tab, font=("Consolas", 12))
        self.raw_output_text.pack(expand=True, fill="both", padx=5, pady=(5, 30))
        
        # Copy Button for Raw Output (Floating bottom right)
        self.copy_raw_btn = ctk.CTkButton(raw_tab, text="Copy", width=60, height=25, command=lambda: self._copy_to_clipboard(self.raw_output_text))
        self.copy_raw_btn.place(relx=1.0, rely=1.0, anchor="se", x=-10, y=-5)

        # AI Insight Tab
        insight_tab = self.tab_view.tab("AI Insight")
        self.ai_insight_text = ctk.CTkTextbox(insight_tab, wrap="word")
        self.ai_insight_text.pack(expand=True, fill="both", padx=5, pady=(5, 30))

        # Copy Button for AI Insight
        self.copy_ai_btn = ctk.CTkButton(insight_tab, text="Copy", width=60, height=25, command=lambda: self._copy_to_clipboard(self.ai_insight_text))
        self.copy_ai_btn.place(relx=1.0, rely=1.0, anchor="se", x=-10, y=-5)

    def _create_debug_console(self):
        """Debug Console (Bottom)"""
        self.debug_frame = ctk.CTkFrame(self.right_paned, height=150, corner_radius=0, border_width=2, border_color="gray")
        self.debug_frame.grid_columnconfigure(0, weight=1)
        self.debug_frame.grid_rowconfigure(1, weight=1)
        
        self.right_paned.add(self.debug_frame, minsize=100, stretch="always")

        self.debug_label = ctk.CTkLabel(self.debug_frame, text="Debug Console", font=ctk.CTkFont(size=12, weight="bold"))
        self.debug_label.grid(row=0, column=0, sticky="w", padx=5, pady=2)

        self.debug_text = ctk.CTkTextbox(self.debug_frame, height=120, font=("Consolas", 10), state="disabled")
        self.debug_text.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

    def log(self, message, source="SYSTEM"):
        """Logs a message to the debug console."""
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] [{source}] {message}\n"
        
        self.debug_text.configure(state="normal")
        self.debug_text.insert("end", log_entry)
        self.debug_text.see("end")
        self.debug_text.configure(state="disabled")

    def save_api_key(self):
        key = self.api_entry.get()
        database.save_settings(api_key=key)
        self.ai = AIHandler(key) # Re-init AI with new key
        self.log(f"API Key saved to database.", "CONFIG")
        self.status_label.configure(text="Status: Key Saved", text_color="green")

    def save_model_selection(self, choice):
        """Saves the selected model to the database."""
        database.save_settings(model_name=choice)
        self.log(f"Model changed to: {choice}", "CONFIG")

    def _toggle_controls(self, state):
        """Enables or disables control widgets."""
        self.mode_switch.configure(state=state)
        self.style_option.configure(state=state)
        self.autonomy_switch.configure(state=state)
        self.model_option.configure(state=state)
        self.run_btn.configure(state=state)

    def _copy_to_clipboard(self, text_widget):
        """Copies content of a text widget to clipboard."""
        try:
            text = text_widget.get("1.0", "end-1c")
            self.clipboard_clear()
            self.clipboard_append(text)
            self.log("Copied to clipboard.", "SYSTEM")
        except Exception as e:
            self.log(f"Copy failed: {e}", "ERROR")

    def _update_autonomy_border(self):
        """Updates debug console border based on autonomy switch."""
        if self.autonomy_switch.get():
            self.debug_frame.configure(border_color="red")
        else:
            self.debug_frame.configure(border_color="gray")

    def reset_app(self):
        """Resets the application state."""
        # Stop any running command first to prevent late logging
        self.executor.stop_current_command()
        self._toggle_controls("normal")
        
        # Reset AI Session History
        self.ai.reset_session()
        
        # Schedule the actual reset after a short delay to allow 
        # any pending 'stop' callbacks/logs to flush.
        self.after(200, self._perform_reset)

    def _perform_reset(self):
        self.prompt_entry.delete("1.0", "end")
        self.raw_output_text.delete("1.0", "end")
        self.ai_insight_text.delete("1.0", "end")
        
        # Clear Debug Console
        self.debug_text.configure(state="normal")
        self.debug_text.delete("1.0", "end")
        self.debug_text.configure(state="disabled")
        
        self.log("Application reset by user.", "SYSTEM")

    def stop_execution(self):
        """Stops the currently running command."""
        self.log("Stopping execution...", "USER_ACTION")
        self.executor.stop_current_command()
        self._toggle_controls("normal")

    def execute_prompt(self):
        prompt = self.prompt_entry.get("1.0", "end-1c")
        if not prompt.strip():
            messagebox.showwarning("Input Error", "Please enter a prompt.")
            return
        
        self.log(f"Prompt received: {prompt}", "USER")
        self._toggle_controls("disabled")
        
        # Display User Prompt in Chat
        timestamp = datetime.datetime.now().strftime("%H:%M")
        self.ai_insight_text.insert("end", f"\n[{timestamp}] YOU: {prompt}\n{'-'*40}\n")
        self.ai_insight_text.see("end")
        
        mode = self.mode_switch.get()
        style = self.style_option.get()
        model_name = self.model_var.get()
        
        # Start AI Session (or reuse existing)
        self.log(f"AI Session check (Mode: {mode}, Style: {style}, Model: {model_name})", "AI_STATE")
        self.ai.start_new_session(mode, style, model_name)
        
        # Send prompt to AI
        self.log("Sending prompt to AI...", "AI_STATE")
        try:
            response = self.ai.send_message(prompt)
            self._handle_ai_response(response)
        except Exception as e:
            self.log(f"AI Error: {str(e)}", "ERROR")
            messagebox.showerror("AI Error", str(e))
            self._toggle_controls("normal")

    def _handle_ai_response(self, response):
        try:
            # Gemini 2.5 Flash response handling
            # We iterate through parts to find function calls or text
            for part in response.parts:
                if part.function_call:
                    fc = part.function_call
                    cmd = fc.args.get("command")
                    # Convert args to dict for clean logging
                    args_dict = dict(fc.args)
                    self.log(f"AI requested function: {fc.name} with args: {args_dict}", "AI_DECISION")
                    
                    if fc.name == "execute_nmap":
                        self._process_command_request(cmd, fc.name)
                    elif fc.name == "report_analysis":
                        analysis = fc.args.get("analysis")
                        self.log("AI reported analysis.", "AI_OUTPUT")
                        
                        # Append Analysis to Chat
                        timestamp = datetime.datetime.now().strftime("%H:%M")
                        self.ai_insight_text.insert("end", f"\n[{timestamp}] AI: {analysis}\n{'-'*40}\n")
                        self.ai_insight_text.see("end")
                        
                        self._toggle_controls("normal")
                        # We don't necessarily need to send a result back for this, 
                        # but to keep the loop clean if the model expects it, we can.
                        # However, usually this is the end of the turn.
                else:
                    # Text response
                    text = part.text
                    self.log(f"AI provided text response: {text}", "AI_OUTPUT")
                    
                    # Append Text to Chat
                    timestamp = datetime.datetime.now().strftime("%H:%M")
                    self.ai_insight_text.insert("end", f"\n[{timestamp}] AI: {text}\n{'-'*40}\n")
                    self.ai_insight_text.see("end")
                    
                    self._toggle_controls("normal")

        except Exception as e:
            error_msg = str(e)
            if "MALFORMED_FUNCTION_CALL" in error_msg:
                self.log("AI Error: Malformed Function Call. The model failed to generate a valid command.", "ERROR")
                self.log("Tip: Try switching to a more capable model (e.g., gemini-2.5-flash) or simplifying your prompt.", "SYSTEM")
                # Optional: We could try to send a "Please fix your JSON" message back to the AI here.
            else:
                self.log(f"Error parsing response: {error_msg}", "ERROR")
            
            self._toggle_controls("normal")

    def _process_command_request(self, command, function_name):
        # Inject --stats-every if it's an nmap command and not already present
        # This ensures we get progress updates for the ETA feature
        final_command = command
        if command.strip().startswith("nmap") and "--stats-every" not in command:
            final_command = f"{command} --stats-every 5s"

        # Autonomy Check
        if not self.autonomy_switch.get():
            if not messagebox.askyesno("Approve Command", f"AI wants to run:\n\n{final_command}\n\nApprove?"):
                self.log("User denied command execution.", "USER_ACTION")
                self._toggle_controls("normal")
                return

        self.log(f"Executing: {final_command}", "EXECUTOR")
        
        # Pass _on_execution_progress as the progress callback
        self.executor.execute_command(
            final_command, 
            self._on_execution_progress, 
            lambda out, err, code: self._on_execution_complete(out, err, code, function_name, final_command)
        )

    def _on_execution_progress(self, line):
        # Stream all output to the debug console
        # We strip the line to avoid double newlines since log adds one
        content = line.strip()
        if content:
            self.after(0, lambda: self.log(content, "CMD"))

    def _on_execution_complete(self, stdout, stderr, returncode, function_name, executed_command):
        # Schedule UI update on main thread
        self.after(0, lambda: self._handle_execution_result(stdout, stderr, returncode, function_name, executed_command))

    def _handle_execution_result(self, stdout, stderr, returncode, function_name, executed_command):
        output_content = stdout if returncode == 0 else f"STDERR:\n{stderr}\n\nSTDOUT:\n{stdout}"
        
        if returncode == 0:
            self.log("Execution successful.", "EXECUTOR")
        else:
            self.log(f"Execution failed (Code {returncode}).", "EXECUTOR")
            
        # Append to Raw Output instead of overwriting
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        display_text = f"\n{'='*60}\n[{timestamp}] COMMAND: {executed_command}\n{'='*60}\n{output_content}\n"
        
        self.raw_output_text.insert("end", display_text)
        self.raw_output_text.see("end") # Auto-scroll to bottom
        
        # Send result back to AI
        self.log("Sending results back to AI...", "AI_STATE")
        try:
            response = self.ai.send_tool_response(function_name, output_content)
            self._handle_ai_response(response)
        except Exception as e:
            self.log(f"Error sending tool response: {str(e)}", "ERROR")
