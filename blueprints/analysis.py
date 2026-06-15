import os
import jieba
from sanic import Blueprint
from sanic.response import json as sanic_json
import matplotlib.pyplot as plt
from wordcloud import WordCloud

from config import BASE_DIR, STATIC_DIR, FONT_PATH, get_pipeline, load_raw_data

analysis_bp = Blueprint("analysis", url_prefix="/api")

# ================= 绘图辅助函数 =================
def draw_group_bar_chart(titles, totals, positives, negatives):
    """绘制分组柱状图：评论总数 / 正向 / 负向"""
    x = range(len(titles))
    width = 0.2

    plt.figure(figsize=(12, 7))
    plt.bar([i - width for i in x], totals, width=width, label='评论个数', color='#1f77b4')
    plt.bar(x, positives, width=width, label='正向评论', color='#ff7f0e')
    plt.bar([i + width for i in x], negatives, width=width, label='负向评论', color='#2ca02c')

    plt.title("书籍/电影评论详情", fontsize=14)
    plt.ylabel("个数")
    plt.xticks(x, titles)
    plt.legend()

    save_path = os.path.join(STATIC_DIR, "summary_bar_chart.png")
    plt.savefig(save_path)
    plt.close()

# ================= 路由 =================
@analysis_bp.route("/analyze", methods=['GET'])
async def api_analyze(request):
    movies, err = load_raw_data()
    if err:
        return sanic_json({"code": 0, "msg": err})

    # 加载停用词表
    stop_words_path = os.path.join(BASE_DIR, "assets", "stopwords.txt")
    stopwords = set()
    if os.path.exists(stop_words_path):
        with open(stop_words_path, 'r', encoding='utf-8') as f:
            stopwords = {line.strip() for line in f
                         if len(line.strip()) > 0 and "[source" not in line}

    pipe = get_pipeline()

    # 清空旧图表（仅删除 .png，不影响其他静态资源）
    for fname in os.listdir(STATIC_DIR):
        if fname.endswith('.png'):
            os.remove(os.path.join(STATIC_DIR, fname))

    titles = []
    pos_counts = []
    neg_counts = []
    total_counts = []

    for movie in movies:
        title = movie.get("movie_title", "Unknown")
        comments = [c.get('comment_content', '') for c in movie.get("comment_list", [])]
        if not comments:
            continue

        # 情感分析与计数（全量分析）
        pos, neg = 0, 0
        for text in comments:
            res = pipe(input=text)
            top_index = res['scores'].index(max(res['scores']))
            top_label = res['labels'][top_index]
            if top_label in ['正面', '正向', 'positive']:
                pos += 1
            else:
                neg += 1

        titles.append(title)
        pos_counts.append(pos)
        neg_counts.append(neg)
        total_counts.append(pos + neg)

        # 为每部电影单独生成词云
        all_text = "".join(comments)
        raw_words = jieba.lcut(all_text)
        clean_words = [w for w in raw_words if w not in stopwords and len(w) > 1]
        if clean_words:
            wc = WordCloud(
                font_path=FONT_PATH,
                width=600,
                height=400,
                background_color='white',
                stopwords=stopwords
            ).generate(" ".join(clean_words))
            wc.to_file(os.path.join(STATIC_DIR, f"{title}_wc.png"))

    # 循环结束后统一绘制分组柱状图
    if titles:
        draw_group_bar_chart(titles, total_counts, pos_counts, neg_counts)

    return sanic_json({"code": 1, "msg": "分析完成，可视化图表已更新！"})
