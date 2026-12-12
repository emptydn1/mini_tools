import keyboard
import threading
import time
import win32gui
import win32con

from mumu_tool.adb_core import check_shells_created, tap_points, input_text, tap, input_text_list
from mumu_tool.window_map import windows
from mumu_tool.tool_game.utils import QuanLyTaiKhoan

merge_devices = {
    "clone-21": 17088,
    "clone-22": 17120,
    "clone-23": 17152,
    "clone-24": 17184,
    "clone-25": 17216,
}


def ngamy_buff():
    check_shells_created()

    running_addTeam = threading.Event()
    addTeam_thread = None
    count = 0

    # Set chứa các port đang bị tạm dừng (bấm 'l' để thêm, 'k' để bỏ ra)
    paused_ports = set()
    paused_lock = threading.Lock()

    def addTeam():
        nonlocal count
        # pointsTeam = [(190, 185), (190, 185), (500, 440), (694, 116), (696, 464), (694, 116), (694, 116), (694, 116), (694, 116), (694, 116), (694, 116)]
        pointsTeam = [(808, 495)]

        with paused_lock:
            current_paused = set(paused_ports)

        # merge_devices dạng {"clone-13": 16832, ...} → key = tên clone, value = port
        if current_paused:
            active_devices = {name: port for name, port in merge_devices.items() if port not in current_paused}
        else:
            active_devices = merge_devices

        if not active_devices:
            return

        # tap_points(pointsTeam, 0.5, active_devices)
        tap_points(pointsTeam, 5, active_devices)

    # ---- Vòng lặp chạy liên tục addTeam ----
    def addTeam_loop():
        print("▶ addTeam bắt đầu chạy...")
        while running_addTeam.is_set():
            try:
                addTeam()
            except Exception as e:
                print(f"⚠ Lỗi trong addTeam: {e}")
            running_addTeam.wait(0.2)
        print("⏹ addTeam đã dừng.")

    def start_addTeam():
        nonlocal addTeam_thread
        if not running_addTeam.is_set():
            running_addTeam.set()
            addTeam_thread = threading.Thread(target=addTeam_loop, daemon=True)
            addTeam_thread.start()

    def stop_addTeam():
        nonlocal addTeam_thread
        if running_addTeam.is_set():
            running_addTeam.clear()
            if addTeam_thread is not None:
                addTeam_thread.join(timeout=1)
                addTeam_thread = None

    hotkeys = {
        "i": start_addTeam,
        "o": stop_addTeam,
    }

    for key, func in hotkeys.items():
        keyboard.add_hotkey(key, func)

    print("\n===== BST =====")
    print("i: bắt đầu loop tổ đội (tất cả các port)")
    print("o: hủy loop tổ đội")
    print("q: Thoát")

    try:
        keyboard.wait("q")
    finally:
        stop_addTeam()
        for key in hotkeys:
            keyboard.remove_hotkey(key)
