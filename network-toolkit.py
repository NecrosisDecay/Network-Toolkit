
import tkinter as tk
from tkinter import ttk, messagebox
import socket
import subprocess
import platform
import threading


class NetworkToolkit:

    def __init__(self, root):
        self.root = root
        self.root.title("Network Diagnostic Toolkit")
        self.root.geometry("750x550")
        self.root.minsize(600, 450)

        self.create_interface()

    def create_interface(self):

        # Main title
        title = ttk.Label(
            self.root,
            text="NETWORK DIAGNOSTIC TOOLKIT",
            font=("Arial", 18, "bold")
        )
        title.pack(pady=15)

        # System information
        system_frame = ttk.LabelFrame(
            self.root,
            text="System Information",
            padding=10
        )
        system_frame.pack(fill="x", padx=15, pady=5)

        self.hostname_label = ttk.Label(
            system_frame,
            text=f"Hostname: {socket.gethostname()}"
        )
        self.hostname_label.pack(anchor="w")

        self.os_label = ttk.Label(
            system_frame,
            text=f"Operating System: {platform.system()}"
        )
        self.os_label.pack(anchor="w")

        # Network tools
        tools_frame = ttk.LabelFrame(
            self.root,
            text="Network Diagnostics",
            padding=10
        )
        tools_frame.pack(fill="x", padx=15, pady=10)

        ttk.Label(
            tools_frame,
            text="Enter IP address or hostname:"
        ).pack(anchor="w")

        self.target_entry = ttk.Entry(tools_frame)
        self.target_entry.pack(fill="x", pady=5)

        button_frame = ttk.Frame(tools_frame)
        button_frame.pack(fill="x", pady=5)

        ttk.Button(
            button_frame,
            text="Get Local IP",
            command=self.get_local_ip
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="DNS Lookup",
            command=self.dns_lookup
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="Ping Test",
            command=self.ping_test
        ).pack(side="left", padx=5)

        # Results window
        results_frame = ttk.LabelFrame(
            self.root,
            text="Diagnostic Results",
            padding=10
        )
        results_frame.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=10
        )

        self.results = tk.Text(
            results_frame,
            wrap="word",
            font=("Consolas", 10),
            state="disabled"
        )
        self.results.pack(fill="both", expand=True)

        ttk.Button(
            self.root,
            text="Clear Results",
            command=self.clear_results
        ).pack(pady=5)

        self.write_result(
            "Network Toolkit initialized.\n"
            "Select a diagnostic tool to begin.\n"
        )

    # Write output to results window
    def write_result(self, text):

        self.results.config(state="normal")
        self.results.insert("end", text + "\n")
        self.results.see("end")
        self.results.config(state="disabled")

    # Clear output
    def clear_results(self):

        self.results.config(state="normal")
        self.results.delete("1.0", "end")
        self.results.config(state="disabled")

    # Get local IP address
    def get_local_ip(self):

        try:
            hostname = socket.gethostname()

            connection = socket.socket(
                socket.AF_INET,
                socket.SOCK_DGRAM
            )

            try:
                # Select the outgoing network interface.
                # This does not send actual data.
                connection.connect(("1.1.1.1", 80))
                local_ip = connection.getsockname()[0]

            finally:
                connection.close()

            self.write_result(
                f"Hostname: {hostname}\n"
                f"Local IP Address: {local_ip}\n"
                "----------------------------"
            )

        except OSError as error:

            self.write_result(
                f"Could not determine local IP: {error}"
            )

    # DNS lookup
    def dns_lookup(self):

        hostname = self.target_entry.get().strip()

        if not hostname:
            messagebox.showwarning(
                "Missing Input",
                "Enter a hostname first."
            )
            return

        def lookup():

            try:
                addresses = socket.getaddrinfo(
                    hostname,
                    None
                )

                unique_addresses = sorted({
                    address[4][0]
                    for address in addresses
                })

                result = (
                    f"DNS Lookup: {hostname}\n"
                    + "\n".join(unique_addresses)
                    + "\n----------------------------"
                )

            except socket.gaierror as error:

                result = f"DNS Lookup Failed: {error}"

            self.root.after(
                0,
                self.write_result,
                result
            )

        threading.Thread(
            target=lookup,
            daemon=True
        ).start()

    # Ping test
    def ping_test(self):

        hostname = self.target_entry.get().strip()

        if not hostname:
            messagebox.showwarning(
                "Missing Input",
                "Enter an IP address or hostname."
            )
            return

        def ping():

            if platform.system().lower() == "windows":

                command = [
                    "ping",
                    "-n",
                    "4",
                    hostname
                ]

            else:

                command = [
                    "ping",
                    "-c",
                    "4",
                    hostname
                ]

            try:

                result = subprocess.run(
                    command,
                    capture_output=True,
                    text=True,
                    errors="replace",
                    timeout=15
                )

                output = (
                    f"PING TEST: {hostname}\n\n"
                    f"{result.stdout}\n"
                    f"{result.stderr}\n"
                    f"Exit Code: {result.returncode}\n"
                    "----------------------------"
                )

            except subprocess.TimeoutExpired:

                output = "Ping timed out."

            except OSError as error:

                output = f"Ping error: {error}"

            self.root.after(
                0,
                self.write_result,
                output
            )

        threading.Thread(
            target=ping,
            daemon=True
        ).start()


# Start application
if __name__ == "__main__":

    root = tk.Tk()

    app = NetworkToolkit(root)

    root.mainloop()

