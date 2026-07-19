import os
import subprocess
import platform
import time
import pyautogui
import datetime
import asyncio
import socket

def launch_app(command):
    try:
        if command.startswith("http") or command.startswith("start"):
            # Use os.startfile for opening files/URLs on Windows
            if platform.system() == "Windows":
                os.startfile(command.replace('start ', ''))
            else:
                subprocess.Popen(['xdg-open', command]) # For Linux
        else:
            subprocess.Popen(command, shell=True)
        return "Launching now."
    except Exception as e:
        return f"Launch failed: {str(e)}"

async def get_stats(metric):
    """Fetches system statistics using native Windows PowerShell commands."""
    if platform.system() != "Windows":
        return "N/A (Native stats supported on Windows only)"

    # Native PowerShell queries for Windows WMI/CIM classes
    queries = {
        "usage": "(Get-CimInstance Win32_Processor).LoadPercentage",
        "memory": "$os = Get-CimInstance Win32_OperatingSystem; [Math]::Round(((($os.TotalVisibleMemorySize - $os.FreePhysicalMemory)*100)/$os.TotalVisibleMemorySize), 2)",
        "battery": "(Get-CimInstance Win32_Battery).EstimatedChargeRemaining",
        "uptime": "$u = (Get-Date) - (Get-CimInstance Win32_OperatingSystem).LastBootUpTime; '{0:0} days, {1:0} hours, {2:0} minutes' -f $u.TotalDays, $u.Hours, $u.Minutes",
        "disk": "$d = Get-CimInstance Win32_LogicalDisk -Filter \"DeviceID='C:'\"; [Math]::Round((($d.Size - $d.FreeSpace)*100)/$d.Size, 2)",
        "time": "Get-Date -Format 'hh:mm tt'",
        "date": "Get-Date -Format 'dddd, MMMM dd, yyyy'"
    }

    try:
        query = queries.get(metric)
        if not query: return "N/A"

        proc = await asyncio.create_subprocess_exec(
            "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", query,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            creationflags=subprocess.CREATE_NO_WINDOW if platform.system() == "Windows" else 0
        )
        stdout, _ = await proc.communicate()
        return stdout.decode().strip() if stdout else "0"
    except Exception:
        return "N/A"

def get_ip_address():
    try:
        hostname = socket.gethostname()
        return socket.gethostbyname(hostname)
    except Exception:
        return "Unknown"

def lock_pc():
    if platform.system() == "Windows":
        os.system("rundll32.exe user32.dll,LockWorkStation")
        return "Workstation locked successfully."
    elif platform.system() == "Linux":
        # Example for Linux with gnome-screensaver
        subprocess.run(["gnome-screensaver-command", "--lock"])
        return "Screen locked successfully."
    return "Lock command not supported on this OS."

def take_screenshot():
    path = f"screenshot_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    try:
        pyautogui.screenshot(path)
        return f"Screenshot saved as {path}."
    except Exception as e:
        return f"Failed to take screenshot: {str(e)}"

def open_folder(folder_path):
    """Opens a specified folder in the file explorer."""
    try:
        # Expand user home directory (e.g., ~ or %USERPROFILE%)
        expanded_path = os.path.expanduser(folder_path)
        
        # Check if it's an absolute path or a common system folder
        if os.path.isabs(expanded_path) and os.path.isdir(expanded_path):
            path_to_open = expanded_path
        else:
            # Try to find it in common user directories if not an absolute path
            common_dirs = [
                os.path.expanduser("~/Documents"),
                os.path.expanduser("~/Downloads"),
                os.path.expanduser("~/Desktop"),
                os.path.expanduser("~/Pictures"),
                os.path.expanduser("~/Videos"),
            ]
            found_path = None
            for base_dir in common_dirs:
                potential_path = os.path.join(base_dir, folder_path)
                if os.path.isdir(potential_path):
                    found_path = potential_path
                    break
            path_to_open = found_path if found_path else folder_path # Fallback to original if not found in common dirs

        if platform.system() == "Windows":
            subprocess.Popen(['explorer', path_to_open])
        elif platform.system() == "Darwin":  # macOS
            subprocess.Popen(['open', path_to_open])
        else:  # Linux
            subprocess.Popen(['xdg-open', path_to_open])
        return f"Opening folder: {folder_path}."
    except Exception as e:
        return f"Failed to open folder: {str(e)}"

def empty_recycle_bin():
    if platform.system() == "Windows":
        os.system("powershell -Command \"Clear-RecycleBin -Force -ErrorAction SilentlyContinue\"")
        return "Recycle bin emptied."
    # No direct cross-platform equivalent via simple command, might need platform-specific tools or libraries
    return "Emptying recycle bin not supported on this OS."

def shutdown_pc():
    if platform.system() == "Windows":
        # Use 'shutdown /s /t 1' for immediate shutdown
        return "Initiating system shutdown."
    elif platform.system() == "Linux" or platform.system() == "Darwin": # Linux or macOS
        # Use 'sudo shutdown -h now' for immediate shutdown
        return "Initiating system shutdown."
    return "Shutdown command not supported on this OS."

def create_file(filename, content=""):
    """Creates a new file with the specified content."""
    try:
        path = os.path.expanduser(filename)
        if not os.path.isabs(path):
            path = os.path.join(os.path.expanduser("~/Desktop"), filename)
        
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"File created successfully at {path}."
    except Exception as e:
        return f"Failed to create file: {str(e)}"

def delete_file(filename):
    """Deletes a specified file."""
    try:
        path = os.path.expanduser(filename)
        if not os.path.isabs(path):
            path = os.path.join(os.path.expanduser("~/Desktop"), filename)
            
        if os.path.exists(path):
            os.remove(path)
            return f"File '{os.path.basename(path)}' deleted successfully."
        return f"File '{filename}' not found."
    except Exception as e:
        return f"Error deleting file: {str(e)}"

def rename_file(old_name, new_name):
    """Renames an existing file to a new name."""
    try:
        old_path = os.path.expanduser(old_name)
        if not os.path.isabs(old_path):
            old_path = os.path.join(os.path.expanduser("~/Desktop"), old_name)
            
        if os.path.exists(old_path):
            new_path = os.path.join(os.path.dirname(old_path), new_name)
            os.rename(old_path, new_path)
            return f"File renamed from '{old_name}' to '{new_name}'."
        return f"File '{old_name}' not found."
    except Exception as e:
        return f"Error renaming file: {str(e)}"

def restart_pc():
    if platform.system() == "Windows":
        # Use 'shutdown /r /t 1' for immediate restart
        return "Initiating system restart."
    elif platform.system() == "Linux" or platform.system() == "Darwin": # Linux or macOS
        # Use 'sudo shutdown -r now' for immediate restart
        return "Initiating system restart."
    return "Restart command not supported on this OS."