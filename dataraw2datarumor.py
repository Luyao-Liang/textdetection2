
'''import os
from tqdm import tqdm

RAW_DIR = "./data_raw"            # 原始 PHEME 数据目录
OUT_DIR = "./data/pheme"          # 输出目录

OUT_RUMOR = os.path.join(OUT_DIR, "rumor")
OUT_NONRUMOR = os.path.join(OUT_DIR, "non-rumor")

os.makedirs(OUT_RUMOR, exist_ok=True)
os.makedirs(OUT_NONRUMOR, exist_ok=True)


def collect_event_ids():
    """收集所有 event_id（不区分事件）"""
    rumor_ids = []
    non_rumor_ids = []

    for event_folder in os.listdir(RAW_DIR):
        event_path = os.path.join(RAW_DIR, event_folder)
        if not os.path.isdir(event_path):
            continue

        rumor_dir = os.path.join(event_path, "rumours")
        non_rumor_dir = os.path.join(event_path, "non-rumours")

        # rumours
        if os.path.isdir(rumor_dir):
            for eid in os.listdir(rumor_dir):
                if os.path.isdir(os.path.join(rumor_dir, eid)):
                    rumor_ids.append(eid)

        # non-rumours
        if os.path.isdir(non_rumor_dir):
            for eid in os.listdir(non_rumor_dir):
                if os.path.isdir(os.path.join(non_rumor_dir, eid)):
                    non_rumor_ids.append(eid)

    return rumor_ids, non_rumor_ids


def make_empty_dirs(rumor_ids, non_rumor_ids):
    """只创建 rumor/ 和 non-rumor/ 下的空文件夹"""
    print("\nCreating rumor/ folders...")
    for eid in tqdm(rumor_ids):
        os.makedirs(os.path.join(OUT_RUMOR, eid), exist_ok=True)

    print("\nCreating non-rumor/ folders...")
    for eid in tqdm(non_rumor_ids):
        os.makedirs(os.path.join(OUT_NONRUMOR, eid), exist_ok=True)


def main():
    rumor_ids, non_rumor_ids = collect_event_ids()

    print(f"Collected rumor event_ids: {len(rumor_ids)}")
    print(f"Collected non-rumor event_ids: {len(non_rumor_ids)}")

    make_empty_dirs(rumor_ids, non_rumor_ids)

    print("\nDone. data/pheme/all 未被修改。")


if __name__ == "__main__":
    main()

'''


import os
import ast
from tqdm import tqdm

RAW_DIR = "./data_raw"            # 原始 PHEME 数据目录
OUT_DIR = "./data/pheme"          # 输出目录

OUT_RUMOR = os.path.join(OUT_DIR, "rumor")
OUT_NONRUMOR = os.path.join(OUT_DIR, "non-rumor")

os.makedirs(OUT_RUMOR, exist_ok=True)
os.makedirs(OUT_NONRUMOR, exist_ok=True)


def load_lost_event_ids(filepath="losteventid.txt"):
    """从文件读取需要过滤的 event_id 列表"""
    print(f"Looking for file: {os.path.abspath(filepath)}")
    
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return set()
    
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read().strip()
        print(f"File content preview: {content[:100]}...")
        
        try:
            lost_list = ast.literal_eval(content)
            print(f"Parsed {len(lost_list)} ids: {lost_list[:5]}...")  # 显示前5个
            return set(lost_list)
        except Exception as e:
            print(f"Parse error: {e}")
            # 如果格式不对，按行读取
            lines = [line.strip() for line in content.splitlines() if line.strip()]
            print(f"Fallback: read {len(lines)} lines")
            return set(lines)


def collect_event_ids(lost_ids):
    """收集所有 event_id（不区分事件），过滤掉 lost_ids 中的"""
    print(f"\nFiltering with {len(lost_ids)} lost ids")
    print(f"Sample lost ids: {list(lost_ids)[:5] if lost_ids else 'None'}")
    
    rumor_ids = []
    non_rumor_ids = []
    skipped_rumor = 0      # 统计跳过的
    skipped_non_rumor = 0  # 统计跳过的

    for event_folder in os.listdir(RAW_DIR):
        event_path = os.path.join(RAW_DIR, event_folder)
        if not os.path.isdir(event_path):
            continue

        rumor_dir = os.path.join(event_path, "rumours")
        non_rumor_dir = os.path.join(event_path, "non-rumours")

        # rumours
        if os.path.isdir(rumor_dir):
            for eid in os.listdir(rumor_dir):
                if os.path.isdir(os.path.join(rumor_dir, eid)):
                    if eid in lost_ids:
                        skipped_rumor += 1
                        print(f"  Skip rumor: {eid}")  # 显示跳过的
                    else:
                        rumor_ids.append(eid)

        # non-rumours
        if os.path.isdir(non_rumor_dir):
            for eid in os.listdir(non_rumor_dir):
                if os.path.isdir(os.path.join(non_rumor_dir, eid)):
                    if eid in lost_ids:
                        skipped_non_rumor += 1
                        print(f"  Skip non-rumor: {eid}")  # 显示跳过的
                    else:
                        non_rumor_ids.append(eid)

    print(f"\nSkipped: {skipped_rumor} rumor, {skipped_non_rumor} non-rumor")
    return rumor_ids, non_rumor_ids


def make_empty_dirs(rumor_ids, non_rumor_ids):
    """只创建 rumor/ 和 non-rumor/ 下的空文件夹"""
    print("\nCreating rumor/ folders...")
    for eid in tqdm(rumor_ids):
        os.makedirs(os.path.join(OUT_RUMOR, eid), exist_ok=True)

    print("\nCreating non-rumor/ folders...")
    for eid in tqdm(non_rumor_ids):
        os.makedirs(os.path.join(OUT_NONRUMOR, eid), exist_ok=True)


def main():
    lost_ids = load_lost_event_ids("losteventid.txt")
    
    rumor_ids, non_rumor_ids = collect_event_ids(lost_ids)

    print(f"\nFinal collected rumor event_ids: {len(rumor_ids)}")
    print(f"Final collected non-rumor event_ids: {len(non_rumor_ids)}")

    make_empty_dirs(rumor_ids, non_rumor_ids)

    print("\nDone.")


if __name__ == "__main__":
    main()