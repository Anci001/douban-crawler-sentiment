import os
import json
import matplotlib.pyplot as plt
from sanic import Sanic
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks

app = Sanic("MovieLab_Integrated")

# ================= 路径配置 =================
BASE_DIR = os.getcwd()
DATA_DIR = os.path.join(BASE_DIR, "output")
STATIC_DIR = os.path.join(BASE_DIR, "static")
FONT_PATH = os.path.join(BASE_DIR, "assets", "SimHei.ttf")
RAW_DATA_PATH = os.path.join(DATA_DIR, "movies_raw.json")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(STATIC_DIR, exist_ok=True)

app.static('/static', STATIC_DIR)

# ================= Matplotlib 中文支持 =================
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# ================= 情感分析模型（延迟加载） =================
sentiment_pipeline = None

def get_pipeline():
    """延迟加载情感分析管道，首次调用时初始化，后续调用复用实例"""
    global sentiment_pipeline
    if sentiment_pipeline is None:
        sentiment_pipeline = pipeline(
            Tasks.sentiment_classification,
            model='damo/nlp_structbert_sentiment-classification_chinese-base'
        )
    return sentiment_pipeline

def load_raw_data():
    """加载原始影评 JSON 数据，返回 (movies, error_msg)
    成功时 error_msg 为 None，失败时 movies 为 None
    """
    if not os.path.exists(RAW_DATA_PATH):
        return None, "请先获取数据"
    with open(RAW_DATA_PATH, 'r', encoding='utf-8') as f:
        return json.load(f), None
