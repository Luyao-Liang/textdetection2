'''统计
/root/AGAD/AGAD/data/pheme/all
/root/AGAD/AGAD/data/pheme/non-rumor
/root/AGAD/AGAD/data/pheme/rumor
下各有多少个文件'''

import os

paths = {
    "all": "/root/AGAD/AGAD/data/pheme/all",
    "non-rumor": "/root/AGAD/AGAD/data/pheme/non-rumor",
    "rumor": "/root/AGAD/AGAD/data/pheme/rumor"
}

for name, path in paths.items():
    if not os.path.isdir(path):
        print(f"{name}: 路径不存在 -> {path}")
        continue

    # 统计目录下的子文件夹数量
    count = sum(
        1 for item in os.listdir(path)
        if os.path.isdir(os.path.join(path, item))
    )

    print(f"{name} 目录下 event_id 文件夹数: {count}")