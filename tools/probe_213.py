#!/usr/bin/env python3
"""Read-only SWire runtime probe for ZBee213 (chip ID, PC, SRAM, GPIO, clock)."""
import argparse
import sys
import time
from pathlib import Path
import serial

sys.path.insert(0, str(Path(__file__).resolve().parent))
import flash_zbee213 as fz


def exit_pio_mode(usb_dev, port):
    usb_dev.ctrl_transfer(0x40, 0x12, 0, 0, b"", timeout=2000)
    time.sleep(0.06)
    port.reset_input_buffer()


def decode_gpio(gpio):
    if len(gpio) < 32:
        return ""
    lines = []
    for idx, name in enumerate(("PA", "PB", "PC", "PD")):
        off = idx * 8
        p_in, p_ie, p_oen, p_out, _pol, _ds, p_gpio, _irq = gpio[off : off + 8]
        lines.append(
            f"{name}(IN={p_in:02x} IE={p_ie:02x} OEN={p_oen:02x} OUT={p_out:02x} FN={p_gpio:02x})"
        )
    pa_in, pb_in, _pc_in, pd_in = gpio[0], gpio[8], gpio[16], gpio[24]
    pb_out, pd_out = gpio[11], gpio[27]
    lines.append(
        f"pins: PA1(BUSY)={(pa_in >> 1) & 1} PA7(SWS/B)={(pa_in >> 7) & 1} "
        f"PB5(OUT)={(pb_out >> 5) & 1} PB4(R_OUT)={(pb_out >> 4) & 1} "
        f"PD3(G_OUT)={(pd_out >> 3) & 1} PD5(BTN_IN)={(pd_in >> 5) & 1} PB0_IN={pb_in & 1}"
    )
    return " | ".join(lines)


def dump_state(reader, port, usb_dev, label):
    st = bench_mod.block_read(reader, port, usb_dev, 0x602, 1)
    pc_raw = bench_mod.block_read(reader, port, usb_dev, 0x6BC, 4)
    pc = int.from_bytes(pc_raw, "little") if len(pc_raw) == 4 else 0
    sram0 = bench_mod.block_read(reader, port, usb_dev, 0x840000, 32)
    gpio = bench_mod.block_read(reader, port, usb_dev, 0x580, 32)
    clk = bench_mod.block_read(reader, port, usb_dev, 0x60, 32)
    print(f"{label}: 0x602={st.hex()} PC=0x{pc:08x} sram0={sram0.hex()}")
    print(f"       {decode_gpio(gpio)}")
    print(f"       clk={clk.hex()}")


def main():
    global bench_mod
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("-p", "--port", help="RP2040-Zero SWS serial port (if00)")
    ap.add_argument("--bridge-serial", help="Specific bridge serial")
    ap.add_argument("-b", "--baud", type=int, default=921600, choices=(460800, 921600, 1500000, 2000000))
    ap.add_argument("-t", "--tact", type=int, default=350, help="SWire activation window in ms")
    ap.add_argument("--no-reset", action="store_true", help="Attach to already-running tag without pulsing RST")
    ap.add_argument("--programmer-dir", type=Path, help="Local hanshow-rp2040-programmer directory")
    ap.add_argument("--cache", type=Path, default=Path("zbee213-cache"))
    args = ap.parse_args()

    bench_mod, ConservativeFlash, reader = fz.resolve_tools(args.cache, args.programmer_dir)
    port_dev, _, usb_dev = fz.find_sws_port_and_device(args.port, args.bridge_serial)
    bench_mod.select_825x_width(usb_dev)

    conn = serial.Serial(port=None, baudrate=args.baud, timeout=0.1, write_timeout=3)
    conn.dtr, conn.rts = False, False
    conn.port = port_dev

    with conn as port:
        flash = ConservativeFlash(reader, port, usb_dev, allow_writes=False)
        ok = False
        if args.no_reset:
            exit_pio_mode(usb_dev, port)
            ok = bool(reader.set_sws_auto_speed(port))
        else:
            for tact in (args.tact, 1500, 5000):
                exit_pio_mode(usb_dev, port)
                port.dtr = True
                reader.activate(port, tact)
                port.dtr = False
                if reader.set_sws_auto_speed(port):
                    ok = True
                    break
        if not ok:
            raise RuntimeError(
                "set_sws_auto_speed failed (reconnect 3V3 to clear stuck 0x00b2, "
                "check GP0/GP1/GP2->RST wiring or tap RST to GND manually during Activate, "
                "remove battery, or try -b 460800)"
            )

        fz.sws_write_reg(reader, port, 0x0602, [0x05])
        halt_uart = bytes(reader.sws_read_data(port, 0x0602, 1) or ())
        if halt_uart != b"\x05":
            raise RuntimeError(f"CPU halt failed over UART-SWS: 0x0602={halt_uart.hex() or 'empty'}")

        print("chip_id:", bytes(reader.sws_read_data(port, 0x7D, 3)).hex())
        fz.raw_mspi_cmd(reader, port, (0xAB,))
        time.sleep(0.005)
        print("flash_status:", hex(flash.status()))
        dump_state(reader, port, usb_dev, "halted")
        if args.no_reset:
            return

        exit_pio_mode(usb_dev, port)
        if not reader.rd_wr_usbcom_blk(port, reader.sws_code_end()):
            raise RuntimeError("Failed to end SWS code block before soft-reset")
        fz.sws_write_reg(reader, port, 0x000D, [0x01])
        fz.sws_write_reg(reader, port, 0x00B3, [0x00])
        fz.sws_write_reg(reader, port, 0x006F, [0x20])
        port.flush()
        print("Reset sent (0x6f=0x20). Polling without NRST...")

        for dt in (0.05, 0.1, 0.2, 0.5, 1.5):
            time.sleep(dt)
            try:
                exit_pio_mode(usb_dev, port)
                if not reader.set_sws_auto_speed(port):
                    print(f"t+{dt}s: NO SWIRE (deep sleep or PA7 in GPIO mode)")
                    continue
                fz.sws_write_reg(reader, port, 0x0602, [0x05])
                dump_state(reader, port, usb_dev, f"t+{dt}s")
            except Exception as e:
                print(f"t+{dt}s: NO SWIRE ({type(e).__name__}: {e})")


if __name__ == "__main__":
    main()