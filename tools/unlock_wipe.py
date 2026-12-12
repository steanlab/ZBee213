from machine import Pin, UART
import time


def sws_encode(blk):
    out = bytearray()
    first = True
    for b in blk:
        out.append(0x80 if first else 0xFE)
        first = False
        for bit in range(7, -1, -1):
            out.append(0x80 if (b >> bit) & 1 else 0xFE)
        out.append(0xFE)
    return out


def sws_wr(uart, addr, data):
    hdr = bytes([0x5A, (addr >> 16) & 0xFF, (addr >> 8) & 0xFF, addr & 0xFF, 0x00]) + bytes(data)
    uart.write(sws_encode(hdr))
    uart.write(sws_encode(b"\xff"))


def sws_fifo_wr(uart, addr, data):
    sws_wr(uart, 0x00B3, b"\x80")
    sws_wr(uart, addr, data)
    sws_wr(uart, 0x00B3, b"\x00")


def spi_cmd(uart, data):
    sws_wr(uart, 0x0D, b"\x00")
    sws_fifo_wr(uart, 0x0C, data)
    sws_wr(uart, 0x0D, b"\x01")


def unlock_and_wipe(baud):
    rst = Pin(3, Pin.OUT, value=0)
    uart = UART(0, baudrate=baud, tx=Pin(0), rx=Pin(1))
    time.sleep_ms(100)
    rst.init(Pin.IN)

    stop_pkt = sws_encode(b"\x5a\x00\x06\x02\x00\x05") + sws_encode(b"\xff")
    t0 = time.ticks_ms()
    while time.ticks_diff(time.ticks_ms(), t0) < 500:
        uart.write(stop_pkt)
    time.sleep_ms(5)

    div = round(24000000 * 2 / baud)
    sws_wr(uart, 0x00B2, bytes([div]))
    spi_cmd(uart, b"\xab")
    time.sleep_ms(5)

    for cmd in (b"\x01\x00", b"\x31\x00", b"\x01\x00\x00"):
        spi_cmd(uart, b"\x06")
        spi_cmd(uart, cmd)
        time.sleep_ms(30)

    # Erase only boot slots (0x000000, 0x020000, 0x040000), never touching >= 0x78000
    for addr in (0x000000, 0x020000, 0x040000):
        spi_cmd(uart, b"\x06")
        spi_cmd(uart, bytes([0x20, (addr >> 16) & 0xFF, (addr >> 8) & 0xFF, addr & 0xFF]))
        time.sleep_ms(450)

    uart.deinit()
    Pin(0, Pin.IN)


unlock_and_wipe(921600)
unlock_and_wipe(460800)
print("Unlock & wipe done!")
