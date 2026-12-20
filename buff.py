"""
Script kết nối tới nhiều instance MuMu Player qua ADB và loop click vào tọa độ x, y.
Điều khiển bằng phím: i = bắt đầu click, o = dừng click, q = thoát chương trình.

Yêu cầu:
- Đã cài ADB (Android Debug Bridge), có trong PATH.
  Nếu dùng ADB đi kèm MuMu, có thể sửa biến ADB_PATH bên dưới trỏ tới file adb.exe,
  ví dụ: C:/Program Files/Netease/MuMuPlayer-12.0/shell/adb.exe
- Mỗi instance MuMu Player đều bật "ADB debugging" / chạy ở chế độ cho phép kết nối qua port.
- Cài thư viện bắt phím toàn cục: pip install keyboard
  (Trên Windows, phím "i/o/q" được bắt toàn cục nên có thể cần chạy terminal
  bằng quyền Administrator thì "keyboard" mới hoạt động.)
"""

import subprocess
import threading
import time

import keyboard

# ====== CẤU HÌNH ======

ADB_PATH = "adb"  # đổi thành đường dẫn đầy đủ tới adb.exe nếu "adb" không nằm trong PATH

devices = {
    "clone-21": 17088,
    "clone-22": 17120,
    "clone-23": 17152,
    "clone-24": 17184,
    "clone-25": 17216,
}

# Tọa độ cần click (có thể sửa thành danh sách nhiều điểm nếu muốn click nhiều chỗ)
CLICK_X = 808
CLICK_Y = 495

# Số lần click mỗi vòng lặp cho mỗi device, và khoảng nghỉ giữa các lần click (giây)
LOOP_COUNT = None  # đặt None để chạy vô hạn (Ctrl+C để dừng)
DELAY_BETWEEN_CLICKS = 4.0

# ====== HÀM TIỆN ÍCH ======


def run_adb(args, timeout=10):
    """Chạy một lệnh adb, trả về (success, output)."""
    try:
        result = subprocess.run(
            [ADB_PATH] + args,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return result.returncode == 0, (result.stdout + result.stderr).strip()
    except Exception as e:
        return False, str(e)


def connect_device(name, port):
    serial = f"127.0.0.1:{port}"
    ok, out = run_adb(["connect", serial])
    print(f"[{name}] connect {serial} -> {out}")
    return serial if ok else None


def tap(serial, x, y):
    ok, out = run_adb(["-s", serial, "shell", "input", "tap", str(x), str(y)])
    if not ok:
        print(f"[{serial}] tap lỗi: {out}")
    return ok


# ====== ĐIỀU KHIỂN BẰNG PHÍM ======

running = threading.Event()  # bật/tắt bởi phím i / o
stop_all = threading.Event()  # bật bởi phím q để thoát hẳn chương trình


def start_clicking():
    if not running.is_set():
        running.set()
        print(">> Đã BẮT ĐẦU click (nhấn 'o' để dừng, 'q' để thoát)")


def stop_clicking():
    if running.is_set():
        running.clear()
        print(">> Đã DỪNG click (nhấn 'i' để chạy lại, 'q' để thoát)")


def quit_program():
    running.clear()
    stop_all.set()
    print(">> Đang thoát chương trình...")


def click_loop(connected):
    """Chạy trong thread nền: khi running được bật thì liên tục click."""
    count = 0
    while not stop_all.is_set():
        if not running.is_set():
            time.sleep(0.1)
            continue
        for name, serial in connected.items():
            if not running.is_set() or stop_all.is_set():
                break
            tap(serial, CLICK_X, CLICK_Y)
            print(f"[{name}] clicked ({CLICK_X}, {CLICK_Y}) - lần {count + 1}")
        count += 1
        time.sleep(DELAY_BETWEEN_CLICKS)


# ====== MAIN ======


def main():
    # 1. Kết nối tất cả device trước
    connected = {}
    for name, port in devices.items():
        serial = connect_device(name, port)
        if serial:
            connected[name] = serial

    if not connected:
        print("Không kết nối được device nào, kiểm tra lại MuMu / port / adb.")
        return

    # 2. Đăng ký phím tắt
    keyboard.add_hotkey("i", start_clicking)
    keyboard.add_hotkey("o", stop_clicking)
    keyboard.add_hotkey("q", quit_program)

    # 3. Chạy vòng click ở thread nền, thread chính chờ lệnh thoát
    worker = threading.Thread(target=click_loop, args=(connected,), daemon=True)
    worker.start()

    print("Sẵn sàng. Nhấn 'i' để bắt đầu click, 'o' để dừng, 'q' để thoát.")
    try:
        while not stop_all.is_set():
            time.sleep(0.2)
    except KeyboardInterrupt:
        quit_program()

    worker.join(timeout=1)
    print("Đã thoát.")


if __name__ == "__main__":
    main()
