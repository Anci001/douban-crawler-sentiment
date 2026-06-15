import os
import csv
import time
import zipfile
from sanic import Blueprint
from sanic.response import json as sanic_json, file as sanic_file

from config import DATA_DIR, STATIC_DIR, load_raw_data

export_bp = Blueprint("export", url_prefix="/api")

# ================= 路由 =================
@export_bp.route("/download", methods=['GET'])
async def api_download(request):
    """将所有生成的图表打包为 ZIP 文件下载"""
    zip_filename = "analysis_report.zip"
    zip_full_path = os.path.join(DATA_DIR, zip_filename)
    with zipfile.ZipFile(zip_full_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        for fname in os.listdir(STATIC_DIR):
            if fname.endswith('.png'):
                zf.write(os.path.join(STATIC_DIR, fname), fname)
    return await sanic_file(zip_full_path, filename=zip_filename)

@export_bp.route("/export_csv", methods=['GET'])
async def api_export_csv(request):
    """将 JSON 影评数据转换为 CSV 格式并提供下载"""
    movies, err = load_raw_data()
    if err:
        return sanic_json({"code": 0, "msg": err})

    csv_path = os.path.join(DATA_DIR, "movies_comments.csv")
    with open(csv_path, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            "电影ID", "电影标题", "豆瓣评分",
            "评论ID", "评论内容", "星级评分", "评论时间"
        ])
        for movie in movies:
            movie_id = movie.get("movie_id", "")
            movie_title = movie.get("movie_title", "")
            movie_rating = movie.get("movie_rating", 0)
            for comment in movie.get("comment_list", []):
                # 将时间戳转为可读日期格式
                ts = comment.get("comment_timestamp", 0)
                if ts:
                    time_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ts))
                else:
                    time_str = ""
                writer.writerow([
                    movie_id,
                    movie_title,
                    movie_rating,
                    comment.get("comment_cid", ""),
                    comment.get("comment_content", ""),
                    comment.get("comment_rating", ""),
                    time_str
                ])

    return await sanic_file(csv_path, filename="movies_comments.csv")
