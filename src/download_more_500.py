"""Tải bổ sung 500 ảnh thực tế từ kho ảnh mở Unsplash thông qua Lorem Picsum API (https://picsum.photos)
để mở rộng cơ sở dữ liệu từ 200 ảnh lên tròn 700 ảnh thực tế (img_201.jpg -> img_700.jpg)."""

import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import cv2
import numpy as np

IMG_DIR = Path("images")
IMG_DIR.mkdir(parents=True, exist_ok=True)


def download_one(idx: int, target_path: Path) -> bool:
    for attempt in range(4):
        seed = f"dip_btl_700_{idx:04d}_{attempt}"
        url = f"https://picsum.photos/seed/{seed}/400/300"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=12) as resp:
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
    target_total = 700
    needed = target_total - len(existing)
    if needed <= 0:
        print(f"Đã có đủ {len(existing)} ảnh!")
        return

    print(f"Đang tải bổ sung {needed} ảnh từ Unsplash / Lorem Picsum (https://picsum.photos)...")
    tasks = []
    next_num = 201
    while len(tasks) < needed:
        target = IMG_DIR / f"img_{next_num:03d}.jpg"
        if not target.exists():
            tasks.append((next_num, target))
        next_num += 1

    success = 0
    with ThreadPoolExecutor(max_workers=24) as ex:
        futures = {ex.submit(download_one, num, target): (num, target) for num, target in tasks}
        for fut in as_completed(futures):
            if fut.result():
                success += 1
                if success % 100 == 0 or success == needed:
                    print(f"  Đã tải {success}/{needed} ảnh...")

    total_now = len(list(IMG_DIR.glob("*.jpg")))
    print(f"Hoàn tất! Đã tải thành công {success}/{needed} ảnh. Tổng số ảnh trong images/: {total_now} ảnh.")


if __name__ == "__main__":
    main()
