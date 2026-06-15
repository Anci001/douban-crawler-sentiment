import os
import json
from sanic.response import html

from config import app, STATIC_DIR, RAW_DATA_PATH
from blueprints.crawler import crawler_bp
from blueprints.analysis import analysis_bp
from blueprints.export import export_bp

app.blueprint(crawler_bp)
app.blueprint(analysis_bp)
app.blueprint(export_bp)

# ================= 主界面 =================
@app.route("/", methods=['GET'])
async def index(request):
    imgs = [f for f in os.listdir(STATIC_DIR) if f.endswith('.png')]

    bar_imgs = [f for f in imgs if 'bar' in f.lower() or 'summary' in f.lower()]
    wc_imgs = [f for f in imgs if 'wc' in f.lower()]
    other_imgs = [f for f in imgs if f not in bar_imgs and f not in wc_imgs]

    def card_html(imgs_list):
        return "".join(f'<div class="chart-item"><img src="/static/{i}"><p>{i}</p></div>' for i in imgs_list)

    if bar_imgs or wc_imgs:
        chart_html = f'<div class="chart-grid"><div class="chart-col">{card_html(bar_imgs)}</div><div class="chart-col">{card_html(wc_imgs)}</div></div>{card_html(other_imgs)}'
    else:
        chart_html = '<p class="empty-hint">暂无分析结果，请先执行第三步。</p>'

    comment_html = ""
    if os.path.exists(RAW_DATA_PATH):
        with open(RAW_DATA_PATH, 'r', encoding='utf-8') as f:
            for movie in json.load(f):
                title = movie.get("movie_title", "未知电影")
                rating = movie.get("movie_rating", "")
                badge = f' <span class="rating-badge">⭐ {rating}</span>' if rating else ""
                items = "".join(
                    f'<li class="comment-item">{c.get("comment_content", "")}</li>'
                    for c in movie.get("comment_list", [])[:5]
                )
                comment_html += f'<div class="movie-block"><h4 class="movie-title">《{title}》{badge}</h4><ul class="comment-list">{items}</ul></div>'

    return html(f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>\U0001f3ac 豆瓣影评数据实验平台</title>
<style>
*,*::before,*::after {{box-sizing:border-box;margin:0;padding:0}}
body {{
  font-family:'Segoe UI',system-ui,-apple-system,sans-serif;
  background:linear-gradient(-45deg,#1e1848,#352078,#10507a,#0e5555);
  background-size:400% 400%;
  animation:gradient 18s ease infinite;
  min-height:100vh;
  color:#e0e0e0;
  line-height:1.6;
  overflow-x:hidden;
  position:relative;
}}
@keyframes gradient {{
  0% {{background-position:0% 50%}}
  50% {{background-position:100% 50%}}
  100% {{background-position:0% 50%}}
}}

/* === 全局动态光斑 === */
.bg-fx {{
  position:fixed;inset:0;z-index:0;pointer-events:none;overflow:hidden;
}}
.bg-fx .orb {{
  position:absolute;border-radius:50%;
  filter:blur(120px);mix-blend-mode:screen;
}}
.bg-fx .orb-1 {{
  width:70vmax;height:70vmax;
  background:radial-gradient(circle,rgba(168,85,247,0.35),transparent 60%);
  top:-20%;left:-15%;
  animation:o1 14s ease-in-out infinite alternate;
}}
.bg-fx .orb-2 {{
  width:60vmax;height:60vmax;
  background:radial-gradient(circle,rgba(236,72,153,0.25),transparent 60%);
  top:25%;right:-20%;
  animation:o2 16s ease-in-out infinite alternate;
}}
.bg-fx .orb-3 {{
  width:65vmax;height:65vmax;
  background:radial-gradient(circle,rgba(6,182,212,0.2),transparent 60%);
  bottom:-15%;left:15%;
  animation:o3 18s ease-in-out infinite alternate;
}}
.bg-fx .orb-4 {{
  width:50vmax;height:50vmax;
  background:radial-gradient(circle,rgba(251,191,36,0.15),transparent 60%);
  top:55%;left:40%;
  animation:o4 20s ease-in-out infinite alternate;
}}
@keyframes o1 {{0%{{transform:translate(0,0) scale(1)}}100%{{transform:translate(8vw,10vh) scale(1.1)}}}}
@keyframes o2 {{0%{{transform:translate(0,0) scale(1)}}100%{{transform:translate(-10vw,-8vh) scale(0.92)}}}}
@keyframes o3 {{0%{{transform:translate(0,0) scale(1)}}100%{{transform:translate(6vw,-10vh) scale(1.08)}}}}
@keyframes o4 {{0%{{transform:translate(0,0) scale(1)}}100%{{transform:translate(-12vw,6vh) scale(1.12)}}}}

.container {{
  max-width:1440px;margin:0 auto;padding:32px 24px;
  position:relative;z-index:1;
}}

.header {{text-align:center;margin-bottom:48px;animation:fadeInDown .8s ease}}
.header h1 {{
  font-size:2.4rem;font-weight:700;color:#fff;
  text-shadow:0 0 60px rgba(168,85,247,0.4);margin-bottom:8px;
}}
.header p {{color:rgba(255,255,255,.45);font-size:.95rem}}
@keyframes fadeInDown {{from{{opacity:0;transform:translateY(-20px)}}to{{opacity:1;transform:translateY(0)}}}}
.card {{
  background:rgba(255,255,255,.04);
  backdrop-filter:blur(24px);-webkit-backdrop-filter:blur(24px);
  border:1px solid rgba(255,255,255,.07);
  border-radius:20px;padding:28px 32px;
  transition:all .35s cubic-bezier(.25,.46,.45,.94);
  position:relative;overflow:hidden;
}}
.card::before {{
  content:'';position:absolute;top:0;left:0;right:0;height:1px;
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.12),transparent);
}}
.card:hover {{
  transform:translateY(-4px);
  border-color:rgba(168,85,247,.25);
  box-shadow:0 20px 60px rgba(0,0,0,.3),0 0 40px rgba(168,85,247,.08);
}}
.card-title {{
  font-size:1.1rem;font-weight:600;color:#c084fc;
  margin-bottom:20px;display:flex;align-items:center;gap:10px;
}}
.card-title .num {{
  display:inline-flex;align-items:center;justify-content:center;
  width:28px;height:28px;
  background:linear-gradient(135deg,#a855f7,#6366f1);
  border-radius:8px;font-size:.8rem;font-weight:700;color:#fff;flex-shrink:0;
}}

.section-label {{
  font-size:.95rem;font-weight:700;
  text-transform:uppercase;letter-spacing:3px;
  color:rgba(192,132,252,.7);margin-bottom:20px;padding-left:4px;
}}

.panel-grid {{display:grid;grid-template-columns:1fr 1fr;gap:24px;margin-bottom:24px}}
.panel-left,.panel-right {{display:flex;flex-direction:column;gap:24px}}

.form-group {{margin-bottom:16px}}
.form-group label {{
  display:block;font-size:.8rem;font-weight:500;
  color:rgba(255,255,255,.45);margin-bottom:6px;
  text-transform:uppercase;letter-spacing:1px;
}}
input[type="text"],input[type="number"],textarea {{
  width:100%;padding:12px 16px;
  background:rgba(255,255,255,.05);
  border:1px solid rgba(255,255,255,.08);
  border-radius:12px;color:#e0e0e0;font-size:.95rem;
  font-family:inherit;transition:all .3s ease;outline:none;
}}
input:focus,textarea:focus {{
  border-color:#a855f7;
  background:rgba(255,255,255,.07);
  box-shadow:0 0 0 3px rgba(168,85,247,.12);
}}
textarea {{resize:vertical}}
input::placeholder,textarea::placeholder {{color:rgba(255,255,255,.2)}}

.btn {{
  display:inline-flex;align-items:center;justify-content:center;gap:8px;
  width:100%;padding:14px 24px;border:none;border-radius:14px;
  font-size:.95rem;font-weight:600;font-family:inherit;
  cursor:pointer;transition:all .3s ease;letter-spacing:.5px;
}}
.btn:hover {{transform:translateY(-2px)}}
.btn:active {{transform:translateY(0)}}
.btn-primary {{
  background:linear-gradient(135deg,#a855f7,#6366f1);
  color:#fff;box-shadow:0 4px 20px rgba(168,85,247,.25);
}}
.btn-primary:hover {{box-shadow:0 8px 30px rgba(168,85,247,.45)}}
.btn-success {{
  background:linear-gradient(135deg,#10b981,#34d399);
  color:#fff;box-shadow:0 4px 20px rgba(16,185,129,.25);
}}
.btn-success:hover {{box-shadow:0 8px 30px rgba(16,185,129,.45)}}
.btn-neutral {{
  background:linear-gradient(135deg,#38bdf8,#60a5fa);
  color:#fff;box-shadow:0 4px 20px rgba(56,189,248,.25);
}}
.btn-neutral:hover {{box-shadow:0 8px 30px rgba(56,189,248,.45)}}
.btn-warm {{
  background:linear-gradient(135deg,#f59e0b,#ef4444);
  color:#fff;box-shadow:0 4px 20px rgba(245,158,11,.25);
}}
.btn-warm:hover {{box-shadow:0 8px 30px rgba(245,158,11,.45)}}

.status {{font-size:.85rem;font-weight:500;margin-top:12px;min-height:20px;color:#fbbf24}}

.dropzone {{
  border:2px dashed rgba(255,255,255,.1);
  border-radius:16px;padding:32px 24px;text-align:center;
  cursor:pointer;transition:all .3s ease;background:rgba(255,255,255,.02);
}}
.dropzone:hover {{border-color:rgba(168,85,247,.35);background:rgba(168,85,247,.04)}}
.dropzone-icon {{font-size:2rem;margin-bottom:8px}}
.dropzone-text {{color:rgba(255,255,255,.35);font-size:.85rem}}
.dropzone input[type="file"] {{display:none}}

.chart-grid {{display:grid;grid-template-columns:1fr 1fr;gap:24px}}
.chart-col {{display:flex;flex-direction:column;gap:24px}}
.chart-item {{
  background:rgba(255,255,255,.025);
  border:1px solid rgba(255,255,255,.05);
  border-radius:16px;padding:16px;text-align:center;
  transition:all .3s ease;flex:1;
}}
.chart-item:hover {{border-color:rgba(168,85,247,.15);box-shadow:0 8px 30px rgba(0,0,0,.2)}}
.chart-item img {{width:100%;max-width:560px;border-radius:12px;transition:transform .4s ease}}
.chart-item img:hover {{transform:scale(1.03)}}
.chart-item p {{margin-top:12px;font-size:.8rem;color:rgba(255,255,255,.3)}}
.empty-hint {{text-align:center;color:rgba(255,255,255,.2);padding:48px 0;font-size:.95rem}}

.movie-block {{padding:24px 0;border-bottom:1px solid rgba(255,255,255,.04)}}
.movie-block:last-child {{border-bottom:none}}
.movie-title {{
  font-size:1.15rem;font-weight:600;color:#c084fc;
  margin-bottom:16px;display:flex;align-items:center;gap:10px;flex-wrap:wrap;
}}
.rating-badge {{
  font-size:.8rem;font-weight:500;
  background:rgba(251,191,36,.12);color:#fbbf24;
  padding:3px 10px;border-radius:20px;
}}
.comment-list {{list-style:none;padding:0;display:flex;flex-direction:column;gap:12px}}
.comment-item {{
  position:relative;padding-left:20px;
  color:rgba(255,255,255,.65);font-size:.92rem;line-height:1.7;max-width:900px;
}}
.comment-item::before {{
  content:'';position:absolute;left:0;top:10px;
  width:8px;height:8px;
  background:linear-gradient(135deg,#a855f7,#6366f1);
  border-radius:2px;transform:rotate(45deg);
}}
.comments-container {{max-height:400px;overflow-y:auto;padding-right:8px}}
.comments-container::-webkit-scrollbar {{width:6px}}
.comments-container::-webkit-scrollbar-track {{background:rgba(255,255,255,.02);border-radius:3px}}
.comments-container::-webkit-scrollbar-thumb {{background:rgba(255,255,255,.06);border-radius:3px}}
.comments-container::-webkit-scrollbar-thumb:hover {{background:rgba(255,255,255,.12)}}

#loader {{
  display:none;position:fixed;inset:0;
  background:rgba(0,0,0,.7);backdrop-filter:blur(8px);
  z-index:9999;flex-direction:column;
  justify-content:center;align-items:center;color:white;
}}
.spinner {{
  width:52px;height:52px;
  border:4px solid rgba(255,255,255,.08);
  border-top:4px solid #a855f7;
  border-radius:50%;animation:spin .8s linear infinite;
}}
.spinner-text {{margin-top:20px;font-size:1.05rem;color:rgba(255,255,255,.65)}}
@keyframes spin {{to{{transform:rotate(360deg)}}}}

@keyframes fadeInUp {{from{{opacity:0;transform:translateY(24px)}}to{{opacity:1;transform:translateY(0)}}}}
.fade-in {{animation:fadeInUp .6s ease forwards}}
.delay-1 {{animation-delay:.1s;opacity:0}}
.delay-2 {{animation-delay:.2s;opacity:0}}
.delay-3 {{animation-delay:.3s;opacity:0}}
.delay-4 {{animation-delay:.4s;opacity:0}}

@media(max-width:900px) {{
  .panel-grid {{grid-template-columns:1fr}}
  .chart-grid {{grid-template-columns:1fr}}
  .header h1 {{font-size:1.8rem}}
  .container {{padding:20px 16px}}
  .bg-fx .orb {{filter:blur(80px)}}
}}
</style>
</head>
<body>
<div class="bg-fx">
  <div class="orb orb-1"></div>
  <div class="orb orb-2"></div>
  <div class="orb orb-3"></div>
  <div class="orb orb-4"></div>
</div>

<div id="loader">
  <div class="spinner"></div>
  <p class="spinner-text">AI 正在脑暴中，请稍候...</p>
</div>

<div class="container">
  <div class="header">
    <h1>\U0001f3ac 豆瓣影评数据实验平台</h1>
    <p>数据爬取 · 情感分析 · 可视化展示</p>
  </div>

  <div class="section-label">数据准备与控制面板</div>
  <div class="panel-grid">
    <div class="panel-left">
      <div class="card fade-in delay-1">
        <div class="card-title"><span class="num">1</span> 在线抓取数据</div>
        <div class="form-group"><label>电影 ID</label><input type="text" id="movieId" placeholder="如: 1292052"></div>
        <div class="form-group"><label>爬取页数</label><input type="number" id="pageCount" placeholder="(1~10)" min="1" max="10"></div>
        <div class="form-group"><label>豆瓣 Cookie（可选）</label><textarea id="cookie" rows="2" placeholder="登录豆瓣后从浏览器开发者工具中复制"></textarea></div>
        <button class="btn btn-primary" onclick="doCrawl()">🔍 开始抓取</button>
        <div id="crawlStatus" class="status"></div>
      </div>
      <div class="card fade-in delay-2">
        <div class="card-title"><span class="num">2</span> 上传本地数据</div>
        <div class="dropzone" onclick="document.getElementById('fileInput').click()">
          <div class="dropzone-icon">📂</div>
          <div class="dropzone-text">点击此处选择 JSON 文件</div>
          <input type="file" id="fileInput">
        </div>
        <div id="fileName" style="text-align:center;margin-top:12px;font-size:.85rem;color:rgba(255,255,255,.35);min-height:20px"></div>
        <button class="btn btn-primary" onclick="doUpload()" style="margin-top:16px">⬆️ 上传 JSON</button>
        <div id="uploadStatus" class="status"></div>
      </div>
    </div>
    <div class="panel-right">
      <div class="card fade-in delay-1">
        <div class="card-title"><span class="num">3</span> 深度学习分析</div>
        <p style="color:rgba(255,255,255,.45);font-size:.9rem;margin-bottom:20px">启动 NLP 情感预测并生成可视化图表</p>
        <button class="btn btn-success" onclick="doAnalyze()">🚀 启动分析</button>
        <div id="analyzeStatus" class="status"></div>
      </div>
      <div class="card fade-in delay-2">
        <div class="card-title"><span class="num">4</span> 下载报告</div>
        <p style="color:rgba(255,255,255,.45);font-size:.9rem;margin-bottom:20px">将所有生成的图表打包为 ZIP 文件</p>
        <button class="btn btn-neutral" onclick="window.location.href='/api/download'">📦 打包下载所有图片 (.zip)</button>
      </div>
      <div class="card fade-in delay-3">
        <div class="card-title"><span class="num">5</span> 导出 CSV 数据</div>
        <p style="color:rgba(255,255,255,.45);font-size:.9rem;margin-bottom:20px">将影评数据转换为 CSV 格式下载</p>
        <button class="btn btn-warm" onclick="window.location.href='/api/export_csv'">📊 下载影评数据 (.csv)</button>
      </div>
    </div>
  </div>

  <div class="section-label">数据可视化工作区</div>
  <div class="card fade-in delay-3" style="margin-bottom:24px">
    <div class="card-title"><span class="num">6</span> 可视化展示</div>
    <div id="gallery">{chart_html}</div>
  </div>

  <div class="section-label">原始数据审计区</div>
  <div class="card fade-in delay-4">
    <div class="card-title"><span class="num">7</span> 原始评论预览</div>
    <div class="comments-container">{comment_html if comment_html else '<p class="empty-hint">暂无数据，请先抓取或上传。</p>'}</div>
  </div>
</div>

<script>
document.getElementById('fileInput').addEventListener('change',function(){{
  var n=this.files[0]?this.files[0].name:'';
  document.getElementById('fileName').textContent=n?'已选择: '+n:'';
}});
async function doCrawl(){{
  document.getElementById('crawlStatus').innerText='\U0001f504 正在请求豆瓣服务器...';
  var r=await(await fetch('/api/crawl',{{
    method:'POST',
    headers:{{'Content-Type':'application/json'}},
    body:JSON.stringify({{
      movie_id:document.getElementById('movieId').value,
      n_pages:document.getElementById('pageCount').value,
      cookie:document.getElementById('cookie').value
    }})
  }})).json();
  document.getElementById('crawlStatus').innerText='✅ '+r.msg;
}}
async function doUpload(){{
  var fi=document.getElementById('fileInput');
  if(!fi.files[0])return alert('请先选择文件');
  var fd=new FormData();fd.append('file',fi.files[0]);
  document.getElementById('uploadStatus').innerText='⬆️ 正在上传...';
  var r=await(await fetch('/api/upload',{{method:'POST',body:fd}})).json();
  document.getElementById('uploadStatus').innerText='✅ '+r.msg;
}}
async function doAnalyze(){{
  document.getElementById('loader').style.display='flex';
  var r=await(await fetch('/api/analyze')).json();
  document.getElementById('loader').style.display='none';
  alert(r.msg);location.reload();
}}
</script>
</body>
</html>""")

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=8000)
