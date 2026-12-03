#!/usr/bin/env python3
"""Консоль UART для регистратора. Читает порт и отправляет нажатые клавиши.

screen в терминале Cursor падает с "could not find a PTY",
а cat порт только читает и не может послать звёздочку в загрузчик.
"""

import os
import select
import sys
import termios
import tty

PORT = sys.argv[1] if len(sys.argv) > 1 else "/dev/cu.usbserial-0001"
BAUD = termios.B115200


def main() -> None:
    fd = os.open(PORT, os.O_RDWR | os.O_NOCTTY)
    attrs = termios.tcgetattr(fd)
    attrs[0] = 0
    attrs[1] = 0
    attrs[2] = termios.CS8 | termios.CREAD | termios.CLOCAL
    attrs[3] = 0
    attrs[4] = BAUD
    attrs[5] = BAUD
    termios.tcsetattr(fd, termios.TCSANOW, attrs)
    tty.setcbreak(sys.stdin.fileno())
    print(f"ready {PORT} 115200. Hold * then power on. Ctrl-C exits.", flush=True)
    try:
        while True:
            ready, _, _ = select.select([fd, sys.stdin], [], [])
            if fd in ready:
                chunk = os.read(fd, 4096)
                if chunk:
                    sys.stdout.buffer.write(chunk)
                    sys.stdout.flush()
            if sys.stdin in ready:
                keys = os.read(sys.stdin.fileno(), 32)
                if keys:
                    os.write(fd, keys)
    except KeyboardInterrupt:
        print("\nbye", flush=True)


if __name__ == "__main__":
    main()
