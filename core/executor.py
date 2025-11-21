import subprocess
import threading
import os
import signal

class ThreadedExecutor:
    def __init__(self):
        self.current_process = None
        self.lock = threading.Lock()

    def execute_command(self, command, on_progress, on_complete):
        """
        Executes a command in a separate thread.
        
        Args:
            command (str): The command to execute.
            on_progress (func): Callback for realtime output lines.
            on_complete (func): Callback when finished with (stdout, stderr, returncode).
        """
        def _run():
            try:
                # Use Popen to stream output
                # preexec_fn=os.setsid creates a new process group, allowing us to kill the shell and its children
                with self.lock:
                    self.current_process = subprocess.Popen(
                        command, 
                        shell=True, 
                        stdout=subprocess.PIPE, 
                        stderr=subprocess.STDOUT, # Merge stderr into stdout for simplicity in stream
                        text=True, 
                        bufsize=1, # Line buffered
                        preexec_fn=os.setsid
                    )
                
                full_output = []
                
                # Read output line by line
                # If process is killed, this loop terminates
                if self.current_process and self.current_process.stdout:
                    for line in self.current_process.stdout:
                        full_output.append(line)
                        if on_progress:
                            on_progress(line)
                
                if self.current_process:
                    self.current_process.wait()
                    return_code = self.current_process.returncode
                else:
                    return_code = -1 # Manually stopped or failed start
                
                with self.lock:
                    self.current_process = None
                
                # Since we merged stderr, second arg is empty string or None
                on_complete("".join(full_output), "", return_code)
                
            except Exception as e:
                with self.lock:
                    self.current_process = None
                on_complete("", str(e), -1)

        thread = threading.Thread(target=_run, daemon=True)
        thread.start()

    def stop_current_command(self):
        """Stops the currently running command."""
        with self.lock:
            if self.current_process:
                try:
                    # Kill the entire process group
                    os.killpg(os.getpgid(self.current_process.pid), signal.SIGTERM)
                except Exception:
                    pass
