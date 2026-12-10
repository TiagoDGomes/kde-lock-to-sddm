
#!/usr/bin/env python3

import os
import re
import subprocess
import sys
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s: %(message)s",
    stream=sys.stdout
)

SCREEN_SERVICE = "org.freedesktop.ScreenSaver"
SCREEN_PATH = "/ScreenSaver"
SCREEN_INTERFACE = "org.freedesktop.ScreenSaver"

DISPLAY_SERVICE = "org.freedesktop.DisplayManager"
DISPLAY_INTERFACE = "org.freedesktop.DisplayManager.Seat"


def get_environment_variable(name):
    value = os.environ.get(name)

    if value:
        return value

    try:
        result = subprocess.run(
            ["systemctl", "--user", "show-environment"],
            capture_output=True,
            text=True,
            check=True
        )

        for line in result.stdout.splitlines():
            if line.startswith(name + "="):
                return line.split("=", 1)[1]

    except subprocess.SubprocessError:
        pass

    return None


def get_seat_path():
    seat = get_environment_variable("XDG_SEAT_PATH")

    if not seat:
        raise RuntimeError(
            "XDG_SEAT_PATH not found in environment."
        )

    if not seat.startswith("/"):
        raise RuntimeError("Invalid path seat.")

    return seat


def is_screen_locked():
    try:
        result = subprocess.run(
            [
                "busctl", "--user", "call",
                SCREEN_SERVICE,
                SCREEN_PATH,
                SCREEN_INTERFACE,
                "GetActive"
            ],
            capture_output=True,
            text=True,
            timeout=5
        )

        return result.returncode == 0 and " true" in result.stdout

    except subprocess.SubprocessError:
        return False


def switch_to_greeter(seat_path):

    try:
        subprocess.run(
            [
                "busctl", "--system", "call",
                DISPLAY_SERVICE,
                seat_path,
                DISPLAY_INTERFACE,
                "SwitchToGreeter"
            ],
            check=True,
            timeout=10
        )

    except subprocess.SubprocessError as error:
        logging.error("Falha ao chamar SDDM: %s", error)


def main():
    seat_path = get_seat_path()

    logging.info("Start monitor.")
    logging.info("Seat: %s", seat_path)

    # Verifica se o serviço já iniciou com a tela bloqueada.
    if is_screen_locked():
        switch_to_greeter(seat_path)

    monitor = subprocess.Popen(
        [
            "dbus-monitor",
            "--session",
            "type='signal',"
            "interface='org.freedesktop.ScreenSaver',"
            "member='ActiveChanged',"
            "path='/ScreenSaver'"
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        bufsize=1
    )

    try:
        for line in monitor.stdout:
            match = re.search(r"boolean (true|false)", line)

            if not match:
                continue

            locked = match.group(1) == "true"

            logging.info(
                "KScreenLocker state: %s",
                "locked" if locked else "unlocked"
            )

            if locked:
                switch_to_greeter(seat_path)

    except KeyboardInterrupt:
        logging.info("Stop monitor.")

    finally:
        monitor.terminate()
        monitor.wait()


if __name__ == "__main__":
    main()
