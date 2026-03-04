import os
import json
import pickle
from tqdm import tqdm
import torch
from transformers import BertTokenizer, BertModel


# ===========================
# 路径配置（请根据实际路径修改）
# ===========================
DATA_ALL_DIR = "/root/AGAD/AGAD/data/pheme/all"
RAW_DATA_DIR = "/root/AGAD/AGAD/data_raw"
OUT_DIR = "/root/AGAD/AGAD/bert_w2c/PHEME/pheme_mask"

os.makedirs(OUT_DIR, exist_ok=True)

# 本地 BERT 模型路径
BERT_PATH = "/root/AGAD/AGAD/bertmodel"


# ===========================
# 加载本地 BERT 模型
# ===========================
'''print("Loading BERT tokenizer and model from local directory...")
tokenizer = BertTokenizer.from_pretrained(BERT_PATH)
model = BertModel.from_pretrained(BERT_PATH)
model.eval()
model.cuda() if torch.cuda.is_available() else model.cpu()'''

print("Loading official English BERT: bert-base-uncased...")
tokenizer = BertTokenizer.from_pretrained("bert-base-uncased")
model = BertModel.from_pretrained("bert-base-uncased")
model.eval()
model.cuda()  # 如果没有 GPU 则改为 model.cpu()


# ===========================
# 工具函数：加载推文文本
# ===========================
def load_tweet_text(event_root, tweet_id):
    """
    从 source-tweets 或 reactions 目录中找到 tweet_id.json
    返回 'text'
    """
    # event_root 例子：
    # /root/AGAD/AGAD/data_raw/charliehebdo-all-rnr-threads/rumours/552783238415265792/
    source_dir = os.path.join(event_root, "source-tweets")
    react_dir = os.path.join(event_root, "reactions")

    # 文件名固定为 tweet_id.json
    file_name = f"{tweet_id}.json"

    # 先查 source-tweets
    source_path = os.path.join(source_dir, file_name)
    if os.path.exists(source_path):
        with open(source_path, "r", encoding="utf-8") as f:
            return json.load(f).get("text", "")

    # 再查 reactions
    react_path = os.path.join(react_dir, file_name)
    if os.path.exists(react_path):
        with open(react_path, "r", encoding="utf-8") as f:
            return json.load(f).get("text", "")

    # 找不到则返回 None
    return None


# ===========================
# 主函数：对每个 event_id 生成 BERT 向量
# ===========================
def process_event(event_id):
    """
    event_id = "552783238415265792"
    """
    event_dir = os.path.join(DATA_ALL_DIR, event_id)
    tweets_pkl = os.path.join(event_dir, "tweets.pkl")

    if not os.path.exists(tweets_pkl):
        print(f"[WARN] tweets.pkl not found for {event_id}")
        return

    # 加载 tweet_id 顺序
    tweet_ids = pickle.load(open(tweets_pkl, "rb"))

    # 找到对应原始 JSON 文件目录
    # 在 data_raw 中查找 event_id 所属的事件（9个事件之一）
    event_root = None
    for folder in os.listdir(RAW_DATA_DIR):
        rumor_dir = os.path.join(RAW_DATA_DIR, folder, "rumours", event_id)
        non_dir = os.path.join(RAW_DATA_DIR, folder, "non-rumours", event_id)

        if os.path.exists(rumor_dir):
            event_root = rumor_dir
            break
        if os.path.exists(non_dir):
            event_root = non_dir
            break

    if event_root is None:
        print(f"[ERROR] Cannot locate raw JSON folder for {event_id}")
        return

    # 保存结果
    embeddings = []
    missing_ids = []

    print(f"\nProcessing BERT embeddings for {event_id} ...")

    for tid in tqdm(tweet_ids):
        text = load_tweet_text(event_root, tid)

        if text is None:
            missing_ids.append(tid)
            embeddings.append([0.0] * 768)   # 保持维度一致
            continue

        # BERT 向量
        inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=128)
        inputs = {k: v.cuda() if torch.cuda.is_available() else v for k, v in inputs.items()}

        with torch.no_grad():
            outputs = model(**inputs)
            cls_vec = outputs.last_hidden_state[:, 0, :].squeeze().cpu().tolist()
            embeddings.append(cls_vec)

    # 输出 JSON
    out_path = os.path.join(OUT_DIR, f"{event_id}.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({event_id: embeddings}, f)

    print(f"[OK] Saved BERT vectors → {out_path}")

    # 记录缺失 JSON
    if missing_ids:
        miss_file = os.path.join(OUT_DIR, f"{event_id}_missing.txt")
        with open(miss_file, "w") as f:
            for tid in missing_ids:
                f.write(f"{tid}\n")
        print(f"[WARN] Missing {len(missing_ids)} tweets. Logged at {miss_file}")


# ===========================
# 批处理所有 event_id
# ===========================
def main():
    event_ids = sorted(os.listdir(DATA_ALL_DIR))

    print(f"Total events: {len(event_ids)}")

    for eid in event_ids:
        process_event(eid)


if __name__ == "__main__":
    main()