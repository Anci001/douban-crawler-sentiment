import os
import json
import time
import requests
from bs4 import BeautifulSoup
from sanic import Blueprint
from sanic.response import json as sanic_json

from config import RAW_DATA_PATH

crawler_bp = Blueprint("crawler", url_prefix="/api")

# ================= 爬虫核心逻辑 =================
async def run_crawler(movie_id, n_pages, cookie):
    """爬取豆瓣影评数据，包含完整的评分、星级、时间戳等字段"""
    comments_list = []
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                       "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": f"https://movie.douban.com/subject/{movie_id}/",
        "cookie": cookie.strip()
    }

    # --- 请求电影主页，获取电影标题和豆瓣评分 ---
    movie_title = f"Movie_{movie_id}"
    movie_rating = 0.0
    try:
        movie_url = f"https://movie.douban.com/subject/{movie_id}/"
        resp_main = requests.get(movie_url, headers=headers)
        if resp_main.status_code == 200:
            soup_main = BeautifulSoup(resp_main.content, "html.parser")
            title_tag = soup_main.find('span', property='v:itemreviewed')
            if title_tag:
                movie_title = title_tag.text.strip()
            rating_tag = soup_main.find('strong', class_='ll rating_num')
            if rating_tag and rating_tag.text.strip():
                movie_rating = float(rating_tag.text.strip())
    except Exception:
        pass  # 主页请求失败不影响评论爬取

    # --- 逐页爬取评论 ---
    for page in range(int(n_pages)):
        start = page * 20
        url = (f"https://movie.douban.com/subject/{movie_id}/comments"
               f"?start={start}&limit=20&status=P&sort=time")
        resp = requests.get(url, headers=headers)
        if resp.status_code != 200:
            break

        soup = BeautifulSoup(resp.content, "html.parser")
        items = soup.find_all('div', class_='comment-item')
        for item in items:
            # 评论ID：div.comment-item 的 id 格式为 "comment-1234567890"
            comment_cid = item.get('id', '').replace('comment-', '')

            # 评论内容
            short_tag = item.find('span', class_='short')
            content = short_tag.text.strip() if short_tag else ""

            # 星级评分：<span class="allstar40 rating">，40 → 4星
            comment_rating = 0
            rating_span = item.find('span', class_=lambda c: c and 'allstar' in c)
            if rating_span:
                for cls in rating_span.get('class', []):
                    if cls.startswith('allstar') and cls[7:].isdigit():
                        comment_rating = int(cls[7:]) // 10
                        break

            # 评论时间：提取日期字符串后转为时间戳
            comment_timestamp = 0
            time_span = item.find('span', class_='comment-time')
            if time_span:
                time_str = time_span.text.strip()
                try:
                    comment_timestamp = int(
                        time.mktime(time.strptime(time_str, "%Y-%m-%d %H:%M:%S"))
                    )
                except (ValueError, OverflowError):
                    comment_timestamp = 0

            if content:
                comments_list.append({
                    "comment_cid": comment_cid,
                    "comment_content": content,
                    "comment_rating": comment_rating,
                    "comment_timestamp": comment_timestamp
                })

        time.sleep(1)  # 请求间隔，避免触发反爬

    result_data = [{
        "movie_id": movie_id,
        "movie_title": movie_title,
        "movie_rating": movie_rating,
        "comment_list": comments_list
    }]
    with open(RAW_DATA_PATH, 'w', encoding='utf-8') as f:
        json.dump(result_data, f, ensure_ascii=False, indent=4)
    return RAW_DATA_PATH

# ================= 路由 =================
@crawler_bp.route("/crawl", methods=['POST'])
async def api_crawl(request):
    movie_id = request.json.get("movie_id")
    n_pages = request.json.get("n_pages", 1)
    cookie = request.json.get("cookie", "")

    if not movie_id:
        return sanic_json({"code": 0, "msg": "请输入电影ID"})
    output_path = await run_crawler(movie_id, n_pages, cookie)

    # 校验实际爬取结果
    with open(output_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    comment_count = sum(len(m.get("comment_list", [])) for m in data)
    if comment_count == 0:
        return sanic_json({"code": 0, "msg": "爬取完成但未获取到评论，请检查电影ID或Cookie"})
    return sanic_json({"code": 1, "msg": f"爬取成功，共获取 {comment_count} 条评论！"})

@crawler_bp.route("/upload", methods=['POST'])
async def api_upload(request):
    file = request.files.get("file")
    if not file:
        return sanic_json({"code": 0, "msg": "未选择文件"})
    # 校验上传文件是否为合法 JSON
    try:
        json.loads(file.body.decode('utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return sanic_json({"code": 0, "msg": "文件格式错误，请上传有效的 JSON 文件"})
    with open(RAW_DATA_PATH, "wb") as f:
        f.write(file.body)
    return sanic_json({"code": 1, "msg": "文件上传成功！"})
