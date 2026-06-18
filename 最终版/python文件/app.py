from flask import Flask, jsonify, request, send_from_directory, Response
from flask_cors import CORS
from flask_caching import Cache
import pandas as pd
import os
import requests
import hashlib

# 导入电影数据
import sys
import os

# 添加 完善 目录到 Python 路径
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '完善'))
from movies_data import movies

app = Flask(__name__)
CORS(app)

# ===== 缓存配置 =====
# 使用 SimpleCache（内存缓存），无需 Redis
# 如需 Redis，将 CACHE_TYPE 改为 'RedisCache' 并配置 REDIS_URL
cache_config = {
    'CACHE_TYPE': 'SimpleCache',
    'CACHE_DEFAULT_TIMEOUT': 300,  # 默认缓存 5 分钟
    'CACHE_THRESHOLD': 1000,       # 最多缓存 1000 条
}
# 如果环境变量设置了 REDIS_URL，则使用 Redis
redis_url = os.environ.get('REDIS_URL')
if redis_url:
    cache_config['CACHE_TYPE'] = 'RedisCache'
    cache_config['CACHE_REDIS_URL'] = redis_url

cache = Cache(config=cache_config)
cache.init_app(app)


def make_cache_key(*args, **kwargs):
    """根据请求参数生成缓存 key"""
    query_string = request.query_string.decode('utf-8')
    return hashlib.md5(query_string.encode()).hexdigest()

# 静态文件目录
STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static')
POSTERS_DIR = os.path.join(STATIC_DIR, 'posters')


def get_local_poster_url(movie_rank):
    """
    检查本地是否存在该电影的海报文件，存在则返回本地URL，否则返回None
    支持 .jpg 和 .webp 格式
    """
    for ext in ['.jpg', '.webp']:
        local_path = os.path.join(POSTERS_DIR, f"{movie_rank}{ext}")
        if os.path.exists(local_path):
            return f"/static/posters/{movie_rank}{ext}"
    return None


def enrich_movie_poster(movie):
    """
    为电影数据添加本地海报URL（如果本地存在）
    返回一个新的字典，不修改原始数据
    """
    movie_copy = dict(movie)
    local_url = get_local_poster_url(movie['rank'])
    if local_url:
        movie_copy['poster_url'] = local_url
    return movie_copy


@app.route('/')
def index():
    """首页路由，返回 index.html"""
    response = send_from_directory(STATIC_DIR, 'index.html')
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response


@app.route('/dashboard')
def dashboard():
    """数据可视化页面"""
    response = send_from_directory(STATIC_DIR, 'dashboard.html')
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response


@app.route('/profile')
def profile():
    """个人中心页面"""
    response = send_from_directory(STATIC_DIR, 'profile.html')
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response


@app.route('/api/movies', methods=['GET'])
@cache.cached(timeout=60, key_prefix='movies', query_string=True)
def get_movies():
    """
    获取电影列表，支持分页、搜索、筛选、排序
    
    查询参数:
    - page: 页码，默认 1
    - per_page: 每页数量，默认 10
    - search: 搜索关键词（搜索标题、导演、演员、类型）
    - genre: 按类型筛选
    - year_min: 最小年份
    - year_max: 最大年份
    - sort: 排序字段（rank, year, rating, sentiment）
    - order: 排序方向（asc, desc）
    """
    # 获取查询参数
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    search = request.args.get('search', '', type=str).strip()
    genre = request.args.get('genre', '', type=str).strip()
    year_min = request.args.get('year_min', type=int)
    year_max = request.args.get('year_max', type=int)
    rating_min = request.args.get('rating_min', type=float)
    region = request.args.get('region', '', type=str).strip()
    sort = request.args.get('sort', 'rank', type=str).strip()
    order = request.args.get('order', 'asc', type=str).strip().lower()

    # 参数校验
    if page < 1:
        page = 1
    if per_page < 1:
        per_page = 10
    if per_page > 100:
        per_page = 100

    # 复制数据，避免修改原始数据
    result = movies.copy()

    # 搜索功能：搜索标题、导演、演员、类型
    if search:
        search_lower = search.lower()
        filtered = []
        for movie in result:
            # 搜索标题
            if search_lower in movie['title'].lower():
                filtered.append(movie)
                continue
            # 搜索导演
            if search_lower in movie['director'].lower():
                filtered.append(movie)
                continue
            # 搜索演员
            if any(search_lower in actor.lower() for actor in movie['cast']):
                filtered.append(movie)
                continue
            # 搜索类型
            if any(search_lower in g.lower() for g in movie['genre']):
                filtered.append(movie)
                continue
        result = filtered

    # 按类型筛选
    if genre:
        genre_lower = genre.lower()
        result = [m for m in result if any(genre_lower in g.lower() for g in m['genre'])]

    # 按年份范围筛选
    if year_min is not None:
        result = [m for m in result if m['year'] >= year_min]
    if year_max is not None:
        result = [m for m in result if m['year'] <= year_max]

    # 按最低评分筛选
    if rating_min is not None:
        result = [m for m in result if m['rating'] >= rating_min]

    # 按地区筛选
    if region:
        result = [m for m in result if region in m['region']]

    # 排序
    valid_sort_fields = {'rank', 'year', 'rating', 'sentiment'}
    if sort not in valid_sort_fields:
        sort = 'rank'

    reverse = (order == 'desc')
    result = sorted(result, key=lambda x: x[sort], reverse=reverse)

    # 分页
    total = len(result)
    start = (page - 1) * per_page
    end = start + per_page
    paginated_data = result[start:end]

    # 为每部电影添加本地海报URL（如果本地存在）
    enriched_data = [enrich_movie_poster(movie) for movie in paginated_data]

    # 返回 JSON 响应
    return jsonify({
        'total': total,
        'page': page,
        'per_page': per_page,
        'data': enriched_data
    })


@app.route('/api/movies/<int:movie_rank>', methods=['GET'])
@cache.cached(timeout=300, key_prefix=lambda: f'movie_{request.view_args["movie_rank"]}')
def get_movie_by_rank(movie_rank):
    """根据排名获取单部电影详情"""
    for movie in movies:
        if movie['rank'] == movie_rank:
            return jsonify(enrich_movie_poster(movie))
    return jsonify({'error': '电影未找到'}), 404


# ==================== 统计分析接口 ====================

# 预加载 DataFrame，避免每次请求重复创建
_df = pd.DataFrame(movies)


@app.route('/api/stats/genres', methods=['GET'])
@cache.cached(timeout=300, key_prefix='stats_genres')
def stats_genres():
    """各类型电影数量统计"""
    # 将每部电影的类型列表展开，统计各类型出现次数
    genres_series = _df['genre'].explode()
    stats = genres_series.value_counts().reset_index()
    stats.columns = ['genre', 'count']
    return jsonify({'data': stats.to_dict('records')})


@app.route('/api/stats/years', methods=['GET'])
@cache.cached(timeout=300, key_prefix='stats_years')
def stats_years():
    """按十年为区间的电影数量统计"""
    # 将年份向下取整到十年
    decade = (_df['year'] // 10) * 10
    stats = decade.value_counts().sort_index().reset_index()
    stats.columns = ['decade', 'count']
    stats['decade'] = stats['decade'].astype(int)
    return jsonify({'data': stats.to_dict('records')})


@app.route('/api/stats/regions', methods=['GET'])
@cache.cached(timeout=300, key_prefix='stats_regions')
def stats_regions():
    """各地区电影数量统计"""
    # 地区字段可能包含多个地区（空格分隔），展开后统计
    regions_series = _df['region'].str.split().explode()
    stats = regions_series.value_counts().reset_index()
    stats.columns = ['region', 'count']
    return jsonify({'data': stats.to_dict('records')})


@app.route('/api/stats/rating-distribution', methods=['GET'])
@cache.cached(timeout=300, key_prefix='stats_rating')
def stats_rating_distribution():
    """评分分布（按0.5分一档）"""
    # 将评分向下取整到0.5的倍数
    bins = pd.cut(
        _df['rating'],
        bins=[i * 0.5 for i in range(int(_df['rating'].min() * 2), int(_df['rating'].max() * 2) + 2)],
        right=True
    )
    stats = bins.value_counts().sort_index().reset_index()
    stats.columns = ['rating_range', 'count']
    # 将区间转为可读字符串
    stats['rating_range'] = stats['rating_range'].astype(str)
    return jsonify({'data': stats.to_dict('records')})


@app.route('/api/poster')
def proxy_poster():
    """
    代理豆瓣海报图片请求
    解决前端跨域/ORB blocked 问题
    
    查询参数:
    - url: 豆瓣海报图片的完整 URL
    """
    poster_url = request.args.get('url', '')
    if not poster_url:
        return jsonify({'error': '缺少 url 参数'}), 400
    
    try:
        resp = requests.get(poster_url, timeout=10, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Referer': 'https://movie.douban.com/'
        })
        resp.raise_for_status()
        
        return Response(
            resp.content,
            status=resp.status_code,
            content_type=resp.headers.get('Content-Type', 'image/webp')
        )
    except Exception as e:
        return jsonify({'error': f'获取海报失败: {str(e)}'}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
