'''#all1
import os
import json
import pickle
from datetime import datetime
from tqdm import tqdm


RAW_ROOT = "/root/AGAD/AGAD/data_raw"
SAVE_ROOT = "/root/AGAD/AGAD/data/pheme/all"


def parse_time(tstr):
    # Twitter 格式: "Sun Oct 12 14:50:08 +0000 2014"
    if not tstr:
        return datetime.max
    try:
        return datetime.strptime(tstr, "%a %b %d %H:%M:%S %z %Y")
    except:
        return datetime.max


def load_source_tweet(event_dir):
    """读取 source-tweets/ 中唯一的源推文 JSON"""
    src_dir = os.path.join(event_dir, "source-tweets")
    if not os.path.isdir(src_dir):
        raise RuntimeError(f"找不到 source-tweets 目录: {event_dir}")

    files = [f for f in os.listdir(src_dir) if f.endswith(".json")]
    if len(files) != 1:
        raise RuntimeError(f"source-tweets 下 JSON 数量 != 1: {src_dir}")

    fp = os.path.join(src_dir, files[0])
    with open(fp, "r", encoding="utf-8") as f:
        return json.load(f)


def load_reactions(event_dir):
    """读取 reactions/*.json 并按时间排序"""
    react_dir = os.path.join(event_dir, "reactions")
    if not os.path.isdir(react_dir):
        return []

    reactions = []
    for fname in os.listdir(react_dir):
        if fname.endswith(".json"):
            fp = os.path.join(react_dir, fname)
            with open(fp, "r", encoding="utf-8") as f:
                d = json.load(f)
                d["_sort_time"] = parse_time(d.get("created_at", ""))
                reactions.append(d)

    reactions_sorted = sorted(reactions, key=lambda x: x["_sort_time"])
    for tw in reactions_sorted:
        del tw["_sort_time"]
    return reactions_sorted


def flatten_structure(struct):
    """
    将 structure.json 的树形结构展平为 parent-child 列表
    """
    edges = []

    def dfs(node_dict):
        for parent, children in node_dict.items():
            for child, grandchildren in children.items():
                edges.append([parent, child])
                if isinstance(grandchildren, dict):
                    dfs({child: grandchildren})

    dfs(struct)
    return edges


def process_event(event_id, event_dir):
    """处理单个 event_id"""
    print(f"Processing {event_id} ...")

    # 读取推文
    source_tweet = load_source_tweet(event_dir)
    reactions = load_reactions(event_dir)

    # 生成 tweets.pkl 中的顺序
    tweet_ids = [str(source_tweet["id"])]
    for tw in reactions:
        tweet_ids.append(str(tw["id"]))

    # 读取 structure.json 并扁平化
    struct_fp = os.path.join(event_dir, "structure.json")
    with open(struct_fp, "r", encoding="utf-8") as f:
        struct_json = json.load(f)
    struct_edges = flatten_structure(struct_json)

    # 输出目录
    out_dir = os.path.join(SAVE_ROOT, event_id)
    os.makedirs(out_dir, exist_ok=True)

    # 保存 tweets.pkl
    with open(os.path.join(out_dir, "tweets.pkl"), "wb") as f:
        pickle.dump(tweet_ids, f)

    # 保存 structure.pkl
    with open(os.path.join(out_dir, "structure.pkl"), "wb") as f:
        pickle.dump(struct_edges, f)


def process_root():
    """处理 data_raw 下的全部事件"""
    for event_name in os.listdir(RAW_ROOT):
        event_path = os.path.join(RAW_ROOT, event_name)
        if not os.path.isdir(event_path):
            continue

        # 事件目录下包含 rumours/ 与 non-rumours/
        for rumor_type in ("rumours", "non-rumours"):
            sub_dir = os.path.join(event_path, rumor_type)
            if not os.path.isdir(sub_dir):
                continue

            # 遍历每个 event_id
            for event_id in tqdm(os.listdir(sub_dir), desc=f"{event_name}/{rumor_type}"):
                event_dir = os.path.join(sub_dir, event_id)
                if not os.path.isdir(event_dir):
                    continue
                try:
                    process_event(event_id, event_dir)
                except Exception as e:
                    print(f"❌ Error processing {event_id}: {e}")


if __name__ == "__main__":
    process_root()
    print("All events processed.")
    '''

#all
import os
import json
import pickle
from datetime import datetime


RAW_ROOT = "/root/AGAD/AGAD/data_raw"
SAVE_ROOT = "/root/AGAD/AGAD/data/pheme/all"


def parse_time(tstr):
    if not tstr:
        return datetime.max
    try:
        return datetime.strptime(tstr, "%a %b %d %H:%M:%S %z %Y")
    except:
        return datetime.max


def load_source_tweet(event_dir):
    src_dir = os.path.join(event_dir, "source-tweets")
    if not os.path.isdir(src_dir):
        raise RuntimeError(f"找不到 source-tweets 目录: {event_dir}")

    files = [f for f in os.listdir(src_dir) if f.endswith(".json")]
    if len(files) != 1:
        raise RuntimeError(f"source-tweets 下 JSON 数量 != 1: {src_dir}")

    fp = os.path.join(src_dir, files[0])
    with open(fp, "r", encoding="utf-8") as f:
        return json.load(f)


def load_reactions(event_dir):
    react_dir = os.path.join(event_dir, "reactions")
    if not os.path.isdir(react_dir):
        return []

    reactions = []
    for fname in os.listdir(react_dir):
        if fname.endswith(".json"):
            fp = os.path.join(react_dir, fname)
            with open(fp, "r", encoding="utf-8") as f:
                d = json.load(f)
                d["_sort_time"] = parse_time(d.get("created_at", ""))
                reactions.append(d)

    reactions_sorted = sorted(reactions, key=lambda x: x["_sort_time"])
    for tw in reactions_sorted:
        del tw["_sort_time"]
    return reactions_sorted


def flatten_structure(struct):
    edges = []

    def dfs(node_dict):
        for parent, children in node_dict.items():
            for child, grandchildren in children.items():
                edges.append([parent, child])
                if isinstance(grandchildren, dict):
                    dfs({child: grandchildren})

    dfs(struct)
    return edges


def process_event(event_id, event_dir):
    source_tweet = load_source_tweet(event_dir)
    reactions = load_reactions(event_dir)

    tweet_ids = [str(source_tweet["id"])]
    for tw in reactions:
        tweet_ids.append(str(tw["id"]))

    struct_fp = os.path.join(event_dir, "structure.json")
    with open(struct_fp, "r", encoding="utf-8") as f:
        struct_json = json.load(f)
    struct_edges = flatten_structure(struct_json)

    out_dir = os.path.join(SAVE_ROOT, event_id)
    os.makedirs(out_dir, exist_ok=True)

    with open(os.path.join(out_dir, "tweets.pkl"), "wb") as f:
        pickle.dump(tweet_ids, f)

    with open(os.path.join(out_dir, "structure.pkl"), "wb") as f:
        pickle.dump(struct_edges, f)


def process_root():
    error_event_ids = []
    
    for event_name in os.listdir(RAW_ROOT):
        event_path = os.path.join(RAW_ROOT, event_name)
        if not os.path.isdir(event_path):
            continue

        for rumor_type in ("rumours", "non-rumours"):
            sub_dir = os.path.join(event_path, rumor_type)
            if not os.path.isdir(sub_dir):
                continue

            for event_id in os.listdir(sub_dir):
                event_dir = os.path.join(sub_dir, event_id)
                if not os.path.isdir(event_dir):
                    continue
                try:
                    process_event(event_id, event_dir)
                except Exception:
                    error_event_ids.append(event_id)

    # 只输出最终的错误列表
    print(error_event_ids)
    
    return error_event_ids


if __name__ == "__main__":
    process_root()