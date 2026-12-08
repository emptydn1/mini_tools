import subprocess
import time
import threading
import keyboard
import os

devices1 = {
    # "clone-1": 16448,
    # "clone-2": 16480,
    # "clone-3": 16512,
    # "clone-4": 16544,
    # "clone-5": 16576,
    # "clone-6": 16608,
    # "clone-7": 16640,
    # "clone-8": 16672,
    # "clone-9": 16704,
    # "clone-10": 16736,
    # "clone-11": 16768,
    # "clone-12": 16800,
    # "clone-13": 16832,
    # "clone-14": 16864,
    # "clone-15": 16896,
    # "clone-16": 16928,
    # "clone-17": 16960,
    # "clone-18": 16992,
    # "clone-19": 17024,
    # "clone-20": 17056,
    "clone-21": 17088,
    "clone-22": 17120,
    "clone-23": 17152,
    "clone-24": 17184,
    "clone-25": 17216,
}

devices2 = {
    # "clone-21": 16928,
    # "clone-22": 17120,
    # "clone-23": 17152,
    # "clone-24": 17184,
}

# mặc định dùng group 1
devices = devices1
merge_devices = {**devices1, **devices2}


shells = {}


def input_text(port, text):
    send_shell_command(port, f'input text "{text}"', "TEXT ERROR")


def check_shells_created():
    if shells:
        print(f"✅ shells đã có {len(shells)} kết nối, bỏ qua bước connect.")
        return

    print("⚠️ shells đang rỗng, tiến hành connect adb + mở shell...")

    for port in list(devices1.values()) + list(devices2.values()):
        subprocess.run(["adb", "connect", f"127.0.0.1:{port}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    for name, port in merge_devices.items():
        shells[port] = subprocess.Popen(["adb", "-s", f"127.0.0.1:{port}", "shell"], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True, bufsize=1)
    print(f"✅ Đã mở {len(shells)} shell.")


def reconnect_device(port):
    try:
        if port in shells:
            try:
                shells[port].stdin.close()
                shells[port].terminate()
            except Exception:
                pass

        subprocess.run(["adb", "disconnect", f"127.0.0.1:{port}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(0.5)
        subprocess.run(["adb", "connect", f"127.0.0.1:{port}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(0.5)

        shells[port] = subprocess.Popen(["adb", "-s", f"127.0.0.1:{port}", "shell"], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True, bufsize=1)
        print(f"[RECONNECTED] {port}")
    except Exception as e:
        print(f"[RECONNECT ERROR] {port}: {e}")


def send_shell_command(port, command, error_type="ERROR"):
    try:
        shells[port].stdin.write(command + "\n")
        shells[port].stdin.flush()
        return True
    except Exception as e:
        pass


# tất cả giả lập đều nhập text song song
def input_text_list(pos):
    threads = []

    for port, text in zip(merge_devices.values(), pos):
        t = threading.Thread(target=input_text, args=(port, text))
        t.start()
        threads.append(t)

    for t in threads:
        t.join()


def chon_tu_danh_sach():
    username = os.environ.get("USERNAME") or os.environ.get("USER")
    file_path = rf"C:\Users\{username}\Desktop\tai_khoan.txt"

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            danh_sach = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print("❌ Không tìm thấy file tai_khoan.txt")
        return False

    if not danh_sach:
        print("❌ File tai_khoan.txt không có dữ liệu.")
        return False

    # Hiển thị danh sách
    print("\n========== CHỌN TÀI KHOẢN ==========")

    for i, item in enumerate(danh_sach, 1):
        print(f"{i}. {item}")

    print("Q. Thoát")
    print("=====================================")

    choice = input("Chọn: ").strip().lower()

    if choice == "q":
        return False

    if not choice.isdigit():
        print("❌ Lựa chọn không hợp lệ.")
        return False

    index = int(choice) - 1

    if index < 0 or index >= len(danh_sach):
        print("❌ Lựa chọn không hợp lệ.")
        return False

    # Lấy dữ liệu được chọn
    value = danh_sach[index]

    print(f"▶ Đã chọn: {value}")

    arr = value.split("-")
    return arr


def menu_nhap_theo_danh_sach():
    check_shells_created()

    arr = chon_tu_danh_sach()

    if len(arr) != 3 or not arr[0].isdigit() or not arr[1]:
        print("❌ Sai định dạng! Phải có dạng: 1-huy-1+16")
        input("\nNhấn Enter để tiếp tục...")
        return
    range_part = arr[2].split("+")

    if len(range_part) != 2 or not range_part[0].isdigit() or not range_part[1].isdigit():
        print("❌ Sai định dạng! Phải có dạng: 1-huy-1+16")
        input("\nNhấn Enter để tiếp tục...")
        return

    i_val = int(arr[0])
    name = arr[1]
    start_number = int(range_part[0])
    end_number = int(range_part[1])

    if start_number > end_number:
        print("❌ Số bắt đầu phải nhỏ hơn hoặc bằng số kết thúc!")
        input("\nNhấn Enter để tiếp tục...")
        return

    accounts = [f"{i_val}{name}{j}" for j in range(start_number, end_number + 1)]

    input_text_list(accounts)


menu_nhap_theo_danh_sach()
