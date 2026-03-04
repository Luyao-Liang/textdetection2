import os
import json
import pickle
from tqdm import tqdm

RAW_ROOT = "./data_raw"        # 包含9个事件的大目录
OUT_ROOT = "./data/pheme"      # 输出目录

os.makedirs(os.path.join(OUT_ROOT, "all"), exist_ok=True)


# ============================================================
# 解析 structure.json（你的实际格式：dict 的 key 是 tweet_id）
# ============================================================
def traverse_structure_json(data, parent=None, edges=None, nodes=None):
    """
    data: dict or list
    parent: parent tweet id
    edges: parent → child
    nodes: tweet ids
    """

    if isinstance(data, dict):
        for node_id, children in data.items():
            nodes.add(node_id)

            if parent is not None:
                edges.append([parent, node_id])

            traverse_structure_json(children, parent=node_id, edges=edges, nodes=nodes)

    elif isinstance(data, list):
        return


# ============================================================
# 处理单个 event_id（例如 552784600502915072）
# ============================================================
def process_event_id(event_id_path, label_dict, label_type):
    """
    event_id_path: /data_raw/事件名/rumours/<event_id>
    label_dict: event_id → rumor / non-rumor
    label_type: "rumour" 或 "non-rumours"
    """
    event_id = os.path.basename(event_id_path)

    print(f"Processing event_id = {event_id}")

    structure_file = os.path.join(event_id_path, "structure.json")
    if not os.path.exists(structure_file):
        print(f"  [Warning] structure.json missing")
        return

    # event_id 标签写入 label 字典
    label_dict[event_id] = "rumor" if label_type == "rumours" else "non-rumor"

    edges = []
    nodes = set([event_id])  # 根节点必须加入

    # 解析传播树
    with open(structure_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    traverse_structure_json(data, None, edges, nodes)

    # 输出目录
    out_dir = os.path.join(OUT_ROOT, "all", event_id)
    os.makedirs(out_dir, exist_ok=True)

    # 保存 tweets.pkl
    with open(os.path.join(out_dir, "tweets.pkl"), "wb") as f:
        pickle.dump(list(nodes), f)

    # 保存 structure.pkl
    with open(os.path.join(out_dir, "structure.pkl"), "wb") as f:
        pickle.dump(edges, f)

    print(f"  Saved {len(nodes)} tweets, {len(edges)} edges.")


# ============================================================
# 主流程：遍历9个事件 + 遍历 event_id
# ============================================================
if __name__ == "__main__":
    label_dict = {}

    event_folders = os.listdir(RAW_ROOT)

    for event_folder in event_folders:
        event_path = os.path.join(RAW_ROOT, event_folder)

        if not os.path.isdir(event_path):
            continue

        print(f"\n===== Event folder: {event_folder} =====")

        # rumours/
        rumor_dir = os.path.join(event_path, "rumours")
        if os.path.isdir(rumor_dir):
            for event_id in tqdm(os.listdir(rumor_dir), desc=f"{event_folder}/rumours"):
                event_id_path = os.path.join(rumor_dir, event_id)
                if os.path.isdir(event_id_path):
                    process_event_id(event_id_path, label_dict, "rumours")

        # non-rumours/
        non_rumor_dir = os.path.join(event_path, "non-rumours")
        if os.path.isdir(non_rumor_dir):
            for event_id in tqdm(os.listdir(non_rumor_dir), desc=f"{event_folder}/non-rumours"):
                event_id_path = os.path.join(non_rumor_dir, event_id)
                if os.path.isdir(event_id_path):
                    process_event_id(event_id_path, label_dict, "non-rumours")

    # 保存 event_id → rumor / non-rumor
    with open(os.path.join(OUT_ROOT, "pheme_label.json"), "w", encoding="utf-8") as f:
        json.dump(label_dict, f, indent=4)

    print("\nAll event_ids processed successfully.")
    print("pheme_label.json saved.")