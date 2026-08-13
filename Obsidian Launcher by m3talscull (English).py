import os
import sys
import subprocess
import minecraft_launcher_lib

try:
    import msvcrt
    def read_key():
        key = msvcrt.getch()
        if key in (b'\x00', b'\xe0'):
            key = msvcrt.getch()
            if key == b'H': return 'UP'
            if key == b'P': return 'DOWN'
        elif key in (b'\r', b'\n'):
            return 'ENTER'
        return None
except ImportError:
    import tty, termios
    def read_key():
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(sys.stdin.fileno())
            ch = sys.stdin.read(1)
            if ch == '\x1b':
                sys.stdin.read(1)
                ch3 = sys.stdin.read(1)
                if ch3 == 'A': return 'UP'
                if ch3 == 'B': return 'DOWN'
            elif ch in ('\r', '\n'):
                return 'ENTER'
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return None

MINECRAFT_DIR = minecraft_launcher_lib.utils.get_minecraft_directory()

def progress_status(text):
    print(f"\r[INFO] {text}", end="")

def progress_bar(value, max_value):
    if max_value > 0:
        percent = int((value / max_value) * 100)
        print(f"\r[DOWNLOADING] %{percent} [{'=' * (percent // 5)}{' ' * (20 - percent // 5)}]", end="")

def select_with_arrow_keys(options, title="Make a Selection"):
    """TUI menu using Arrow Keys and Enter to select"""
    selected_index = 0
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')
        print("=" * 50)
        print(f"   {title}")
        print("=" * 50)
        print(" (Use [↑ / ↓] arrow keys to navigate, press [ENTER] to select)\n")

        for idx, option in enumerate(options):
            if idx == selected_index:
                print(f"  ==>  [ {option} ]") # Selected option
            else:
                print(f"       {option}")

        key = read_key()
        if key == 'UP':
            selected_index = (selected_index - 1) % len(options)
        elif key == 'DOWN':
            selected_index = (selected_index + 1) % len(options)
        elif key == 'ENTER':
            return options[selected_index]

def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("=" * 50)
    print("        Obsidian Minecraft Launcher by m3talscull")
    print("=" * 50)

    username = ""
    while not username:
        username = input("\nEnter your username: ").strip()
        if not username:
            print("[X] Username cannot be empty!")

    installed_versions = minecraft_launcher_lib.utils.get_installed_versions(MINECRAFT_DIR)
    installed_ids = [v["id"] for v in installed_versions]

    options = installed_ids.copy()
    CUSTOM_OPTION = "[+] Download / Type New Version"
    options.append(CUSTOM_OPTION)

    selected_version = select_with_arrow_keys(options, title=f"Player: {username} | Version Selection")

    if selected_version == CUSTOM_OPTION:
        os.system('cls' if os.name == 'nt' else 'clear')
        selected_version = input("Enter the version to download (e.g., 1.20.1): ").strip()
        if not selected_version:
            selected_version = "1.20.1"

    if selected_version not in installed_ids:
        print(f"\n\n[+] Version {selected_version} not found locally, downloading...")
        callback = {
            "setStatus": progress_status,
            "setProgress": progress_bar
        }
        try:
            minecraft_launcher_lib.install.install_minecraft_version(
                versionid=selected_version,
                minecraft_directory=MINECRAFT_DIR,
                callback=callback
            )
            print("\n[✓] Download complete!")
        except Exception as e:
            print(f"\n[X] Download Error: {e}")
            input("\nPress Enter to continue...")
            return

    launch_options = {
        "username": username,
        "uuid": "",
        "token": ""
    }

    print(f"\n\n[>] Launching Minecraft {selected_version}... Have fun, {username}!")

    try:
        minecraft_command = minecraft_launcher_lib.command.get_minecraft_command(
            version=selected_version,
            minecraft_directory=MINECRAFT_DIR,
            options=launch_options
        )
        
        
        subprocess.run(minecraft_command)
    except Exception as e:
        print(f"\n[X] Launch Error: {e}")
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()