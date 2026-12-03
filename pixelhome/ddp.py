"""Stream frames to a DDP receiver (WLED, FPP) live from this machine, at the frames' own rate.

DDP (Distributed Display Protocol, http://www.3waylabs.com/ddp/) over UDP port 4048: a 10-byte header, then up to
1440 bytes of RGB data from a byte offset; the last packet of a frame sets PUSH so the receiver shows it. WLED shows
DDP while it arrives and goes back to its own effects a few seconds after it stops (its realtime timeout).
"""
import socket, struct, time
import numpy as np
from .fx import DT

PORT = 4048
CHUNK = 1440                  # bytes of data per packet (480 RGB pixels), the size the spec suggests
VER1, PUSH = 0x40, 0x01
RGB8 = 0x0B                   # data type: RGB, 8 bits a channel
DEFAULT_ID = 0x01             # destination: the receiver's default output


class DDP:
    def __init__(self, host, port=PORT):
        self.addr = (host, port)
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.seq = 0

    def send(self, data):
        """One frame of bytes (channel order) -> packets, the last one pushed."""
        data = bytes(data)
        self.seq = self.seq % 15 + 1
        for off in range(0, len(data), CHUNK):
            chunk = data[off:off + CHUNK]
            flags = VER1 | (PUSH if off + CHUNK >= len(data) else 0)
            self.sock.sendto(struct.pack('>BBBBIH', flags, self.seq, RGB8, DEFAULT_ID, off, len(chunk)) + chunk,
                             self.addr)


def to_bytes(frames, level):
    """(F, N, 3) PWM 0..1 -> (F, N*3) uint8, scaled by level (a PWM multiplier)."""
    return np.round(np.clip(frames * level, 0, 1) * 255).astype(np.uint8).reshape(len(frames), -1)


def play(frames, host, level, port=PORT, loop=False):
    """Send frames (F, N, 3) at 40 fps in real time; Ctrl-C stops. Returns frames sent."""
    out = DDP(host, port)
    data = to_bytes(frames, level)
    sent, t0 = 0, time.monotonic()
    try:
        while True:
            for row in data:
                out.send(row)
                sent += 1
                wait = t0 + sent * DT - time.monotonic()
                if wait > 0:
                    time.sleep(wait)
            if not loop:
                break
    except KeyboardInterrupt:
        pass
    return sent
