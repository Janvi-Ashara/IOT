from micropython import const
import framebuf

NOOP        = const(0x00)
DIGIT0      = const(0x01)
DECODE_MODE = const(0x09)
INTENSITY   = const(0x0A)
SCAN_LIMIT  = const(0x0B)
SHUTDOWN    = const(0x0C)
DISPLAYTEST = const(0x0F)

class Matrix8x8:
    def __init__(self, spi, cs, num):
        self.spi = spi
        self.cs = cs
        self.cs.init(cs.OUT, True)
        self.num = num
        self.buffer = bytearray(8 * num)

        self.framebuf = framebuf.FrameBuffer(
            self.buffer,
            8 * num,
            8,
            framebuf.MONO_HMSB
        )

        self._init_display()

    def _write(self, command, data):
        self.cs(0)
        for _ in range(self.num):
            self.spi.write(bytearray([command, data]))
        self.cs(1)

    def _init_display(self):
        for cmd, data in (
            (SCAN_LIMIT, 7),
            (DECODE_MODE, 0),
            (DISPLAYTEST, 0),
            (INTENSITY, 8),
            (SHUTDOWN, 1),
        ):
            self._write(cmd, data)

    def brightness(self, value):
        if 0 < value < 16:
            self._write(INTENSITY, value)

    def fill(self, value):
        self.framebuf.fill(value)

    def text(self, text, x, y, color=1):
        self.framebuf.text(text, x, y, color)

    def show(self):
        for row in range(8):
            self.cs(0)
            for m in range(self.num):
                self.spi.write(
                    bytearray([DIGIT0 + row, self.buffer[m * 8 + row]])
                )
            self.cs(1)