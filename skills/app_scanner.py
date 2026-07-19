import subprocess
import json
import platform
import os
import re

def _get_windows_installed_apps():
    """
    Scans for installed applications on Windows by querying the Uninstall registry keys.
    It extracts the DisplayName and attempts to determine a launch command.
    """
    apps = {}
    # Registry paths where installed application information is typically stored
    uninstall_paths = [
        r"HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall",
        r"HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall", # For 32-bit apps on 64-bit systems
        r"HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall" # Per-user installations
    ]

    for path in uninstall_paths:
        try:
            # PowerShell command to retrieve DisplayName and InstallLocation
            # ConvertTo-Json is used to easily parse the output in Python
            command = f"Get-ItemProperty {path}\* | Select-Object DisplayName, InstallLocation | ConvertTo-Json"
            
            process = subprocess.run(
                ["powershell", "-Command", command],
                capture_output=True,
                text=True,
                check=True, # Raise an exception for non-zero exit codes
                creationflags=subprocess.CREATE_NO_WINDOW # Prevents a PowerShell window from flashing
            )
            
            output = process.stdout.strip()
            if not output:
                continue

            # Attempt to parse the JSON output. It might be a single object or an array.
            try:
                items = json.loads(output)
                if not isinstance(items, list):
                    items = [items]
            except json.JSONDecodeError:
                # If parsing fails, it means no valid JSON was returned (e.g., no apps found)
                continue

            for item in items:
                display_name = item.get("DisplayName")
                install_location = item.get("InstallLocation")
                
                if display_name:
                    display_name = display_name.strip()
                    # Clean up common suffixes for better matching and launching
                    display_name_cleaned = re.sub(r'\s*\(64-bit\)\s*|\s*\(32-bit\)\s*', '', display_name, flags=re.IGNORECASE)
                    
                    launch_command = display_name_cleaned # Default fallback: try launching by display name
                    
                    if install_location and os.path.isdir(install_location):
                        # Heuristic: Look for an executable within the install location
                        # that contains the cleaned display name. This is a best-effort approach.
                        for root, _, files in os.walk(install_location):
                            for file in files:
                                if file.lower().endswith(".exe") and display_name_cleaned.lower().replace(" ", "") in file.lower().replace(" ", ""):
                                    launch_command = os.path.join(root, file)
                                    break # Found a potential executable, stop searching this app's directory
                            if launch_command != display_name_cleaned: # If an exe was found
                                break
                    
                    apps[display_name] = launch_command
        except subprocess.CalledProcessError as e:
            print(f"PowerShell error during app scan: {e.stderr}")
        except Exception as e:
            print(f"Error scanning registry path {path}: {e}")
    return apps

def _get_linux_installed_apps():
    """Placeholder for Linux application scanning."""
    print("Linux app scanning not yet implemented.")
    return {}

def scan_and_store_apps(output_file_path=os.path.join(os.path.dirname(__file__), '..', 'data', 'installed_apps.json')):
    """
    Scans for installed applications based on the operating system and stores
    the results in a JSON file.
    """
    installed_apps = {}
    if platform.system() == "Windows":
        installed_apps = _get_windows_installed_apps()
    elif platform.system() == "Linux":
        installed_apps = _get_linux_installed_apps()
    # Add other OS scanning logic here as needed

    # Ensure the data directory exists
    os.makedirs(os.path.dirname(output_file_path), exist_ok=True)
    with open(output_file_path, 'w', encoding='utf-8') as f:
        json.dump(installed_apps, f, indent=4)
    print(f"Scanned {len(installed_apps)} applications and stored them in {output_file_path}")
    return installed_apps

if __name__ == "__main__":
    # When run directly, this script will scan and store apps
    scan_and_store_apps()