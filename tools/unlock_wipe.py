from machine import Pin, UART
import time

BOOT_SLOTS = (0x000000, 0x020000, 0x040000)
SECTOR_SIZE = 4096
FACTORY_START = 0x78000
KNOWN_SR2_CMP_JEDEC = (b"\xeb\x60\x13", b"\x68\x10\x13", b"\x85\x60\x13", b"\xc8\x60\x13", b"\x5e\x60\x13", b"\x0b\x40\x13")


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


def uart_flush_rx(uart):
    while uart.any():
        uart.read()


def uart_read_exact(uart, n, timeout_ms=40):
    buf = bytearray()
    t0 = time.ticks_ms()
    while len(buf) < n and time.ticks_diff(time.ticks_ms(), t0) < timeout_ms:
        chunk = uart.read(n - len(buf))
        if chunk:
            buf.extend(chunk)
        else:
            time.sleep_us(200)
    return bytes(buf)


def sws_wr(uart, addr, data):
    hdr = bytes([0x5A, (addr >> 16) & 0xFF, (addr >> 8) & 0xFF, addr & 0xFF, 0x00]) + bytes(data)
    pkt = sws_encode(hdr) + sws_encode(b"\xff")
    uart.write(pkt)
    uart.flush() if hasattr(uart, "flush") else time.sleep_us(300)
    uart_flush_rx(uart)


def sws_rd(uart, addr, count):
    uart_flush_rx(uart)
    hdr = sws_encode(bytes([0x5A, (addr >> 16) & 0xFF, (addr >> 8) & 0xFF, addr & 0xFF, 0x80]))
    uart.write(hdr)
    echo = uart_read_exact(uart, len(hdr), 40)
    if len(echo) != len(hdr):
        return None

    out = bytearray()
    probe = b"\xff" * 10
    for _ in range(count):
        uart.write(probe)
        slots = uart_read_exact(uart, 10, 40)
        if len(slots) != 10:
            uart.write(sws_encode(b"\xff"))
            uart_flush_rx(uart)
            return None
        val = 0
        for bit in range(8):
            val = (val << 1) | (1 if slots[1 + bit] < 0xF0 else 0)
        out.append(val)

    end_pkt = sws_encode(b"\xff")
    uart.write(end_pkt)
    uart_read_exact(uart, len(end_pkt), 20)
    return bytes(out)


def sws_fifo_wr(uart, addr, data):
    sws_wr(uart, 0x00B3, b"\x80")
    sws_wr(uart, addr, data)
    sws_wr(uart, 0x00B3, b"\x00")


def spi_wr_cmd(uart, data):
    sws_wr(uart, 0x0D, b"\x00")
    sws_fifo_wr(uart, 0x0C, data)
    sws_wr(uart, 0x0D, b"\x01")


def spi_rd_cmd(uart, cmd_bytes, rx_len):
    sws_wr(uart, 0x0D, b"\x00")
    sws_fifo_wr(uart, 0x0C, cmd_bytes)
    sws_wr(uart, 0x0C, b"\x00")
    sws_wr(uart, 0x0D, b"\x0A")
    sws_wr(uart, 0x00B3, b"\x80")
    res = sws_rd(uart, 0x0C, rx_len)
    sws_wr(uart, 0x00B3, b"\x00")
    sws_wr(uart, 0x0D, b"\x01")
    return res


def wait_wip_clear(uart, timeout_ms=1000):
    t0 = time.ticks_ms()
    while time.ticks_diff(time.ticks_ms(), t0) < timeout_ms:
        sr1 = spi_rd_cmd(uart, b"\x05", 1)
        if sr1 is None:
            return False
        if (sr1[0] & 0x01) == 0:
            return True
        time.sleep_ms(5)
    return False


def try_unlock_and_wipe(baud):
    rst = Pin(3, Pin.OUT, value=0)
    uart = UART(0, baudrate=baud, tx=Pin(0), rx=Pin(1), timeout=20)
    time.sleep_ms(100)
    rst.init(Pin.IN)

    stop_pkt = sws_encode(b"\x5a\x00\x06\x02\x00\x05") + sws_encode(b"\xff")
    t0 = time.ticks_ms()
    while time.ticks_diff(time.ticks_ms(), t0) < 500:
        uart.write(stop_pkt)
    time.sleep_ms(5)
    uart_flush_rx(uart)

    div = round(24000000 * 2 / baud)
    sws_wr(uart, 0x00B2, bytes([div]))

    halt_st = sws_rd(uart, 0x0602, 1)
    chip_id = sws_rd(uart, 0x007D, 3)
    if halt_st != b"\x05" or chip_id != b"\x02\x62\x55":
        uart.deinit()
        Pin(0, Pin.IN)
        print(f"[{baud}] SWS handshake/readback failed (halt={halt_st}, chip_id={chip_id})")
        return False

    spi_wr_cmd(uart, b"\xab")
    time.sleep_ms(5)
    jedec = spi_rd_cmd(uart, b"\x9f", 3)
    if not jedec or jedec in (b"\x00\x00\x00", b"\xff\xff\xff"):
        uart.deinit()
        Pin(0, Pin.IN)
        raise RuntimeError(f"Invalid JEDEC ID: {jedec}")
    print(f"[{baud}] Chip=026255 JEDEC={jedec.hex()}")

    known_sr2_cmp = jedec in KNOWN_SR2_CMP_JEDEC
    sr1_mask = 0xFC if known_sr2_cmp else 0x1C
    for cmd in (b"\x01\x00\x00", b"\x01\x00", b"\x31\x00"):
        sr1 = spi_rd_cmd(uart, b"\x05", 1)
        sr2 = spi_rd_cmd(uart, b"\x35", 1)
        sr2_supported = known_sr2_cmp or (sr2 is not None and sr2 != b"\xff")
        if sr1 and (sr1[0] & sr1_mask) == 0 and (not sr2_supported or (sr2[0] & 0x40) == 0):
            break
        spi_wr_cmd(uart, b"\x06")
        spi_wr_cmd(uart, cmd)
        if not wait_wip_clear(uart, 200):
            raise RuntimeError("WIP timeout clearing flash protection")

    sr1 = spi_rd_cmd(uart, b"\x05", 1)
    sr2 = spi_rd_cmd(uart, b"\x35", 1)
    sr2_supported = known_sr2_cmp or (sr2 is not None and sr2 != b"\xff")
    if not sr1 or (sr1[0] & sr1_mask) or (sr2_supported and (sr2[0] & 0x40)):
        raise RuntimeError(f"Protection bits still set: SR1={sr1}, SR2={sr2}")

    for addr in BOOT_SLOTS:
        if addr >= FACTORY_START:
            raise RuntimeError(f"Refused erase >= 0x{FACTORY_START:06X}")
        spi_wr_cmd(uart, b"\x06")
        spi_wr_cmd(uart, bytes([0x20, (addr >> 16) & 0xFF, (addr >> 8) & 0xFF, addr & 0xFF]))
        if not wait_wip_clear(uart, 1000):
            raise RuntimeError(f"Erase WIP timeout at 0x{addr:06X}")

        for page in range(0, SECTOR_SIZE, 256):
            p_addr = addr + page
            rd = spi_rd_cmd(uart, bytes([0x03, (p_addr >> 16) & 0xFF, (p_addr >> 8) & 0xFF, p_addr & 0xFF]), 256)
            if rd != b"\xff" * 256:
                raise RuntimeError(f"Erase readback verification failed at 0x{p_addr:06X}")
        print(f"  Erased & verified 0x{addr:06X}..0x{addr + SECTOR_SIZE - 1:06X} == 0xFF")

    uart.deinit()
    Pin(0, Pin.IN)
    return True


def main():
    for baud in (921600, 460800):
        if try_unlock_and_wipe(baud):
            print("Verified unlock & wipe complete!")
            return
    raise RuntimeError("Failed to verify SWS communication (check GP0/GP1/GP3 wiring and remove battery)")


if __name__ == "__main__":
    main()