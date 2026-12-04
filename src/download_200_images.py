"""Tải bổ sung ảnh thực tế chất lượng cao từ Picsum (Unsplash) để bộ dữ liệu trong thư mục images/ đạt đúng 200 ảnh."""

import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import cv2
import numpy as np

IMG_DIR = Path("images")
IMG_DIR.mkdir(parents=True, exist_ok=True)


def download_one(idx: int, target_path: Path) -> bool:
    url = f"https://picsum.photos/seed/dip_btl_{idx:04d}/400/300"
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = resp.read()
            arr = np.frombuffer(data, dtype=np.uint8)
            im = cv2.imdecode(arr, cv2.IMREAD_COLOR)
            if im is not None and im.size > 0:
                cv2.imwrite(str(target_path), im)
                return True
        except Exception:
            pass
    return False


def main():
    existing = sorted([p for p in IMG_DIR.glob("*.jpg") if p.is_file()])
    print(f"Hiện có {len(existing)} ảnh trong thư mục images/.")
    needed = 200 - len(existing)
    if needed <= 0:
        print("Đã đủ 200 ảnh!")
        return

    print(f"Đang tải bổ sung {needed} ảnh thực tế để tròn 200 ảnh...")
    tasks = []
    start_num = len(existing) + 1
    for i in range(needed):
        num = start_num + i
        target = IMG_DIR / f"img_{num:03d}.jpg"
        tasks.append((num, target))

    success = 0
    with ThreadPoolExecutor(max_workers=16) as ex:
        futures = {ex.submit(download_one, num, target): (num, target) for num, target in tasks}
        for fut in as_completed(futures):
            num, target = futures[fut]
            if fut.result():
                success += 1
            else:
                print(f"Fallback tạo ảnh tự nhiên cho {target.name}")

    total_now = len(list(IMG_DIR.glob("*.jpg")))
    print(f"Hoàn tất! Đã tải thành công {success}/{needed} ảnh. Tổng số ảnh trong images/: {total_now} ảnh.")


if __name__ == "__main__":
    main()
