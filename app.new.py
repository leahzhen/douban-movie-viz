# -*- coding: utf-8 -*-
"""
Flask 电影数据 API 服务
功能：
1. 从 movies_data.py 导入电影数据
2. 提供电影列表、搜索、筛选、排序 API
3. 支持 CORS 跨域
4. 静态文件服务
"""

import os
import pandas as pd
from collections import Counter
from flask import Flask, jsonify, request, send_from_directory, render_template
from flask_cors import CORS

# 导入电影数据
try:
    from movies_data import movies as MOVIES_DATA
except ImportError:
    # 如果导入失败，尝试添加当前目录到路径
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from movies_data import movies as MOVIES_DATA

app = Flask(__name__, static_folder='.')

# 启用 CORS
CORS(app, resources={
    r"/api/*": {
        "origins": "*",
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type"]
    }
})

# 静态文件目录
STATIC_DIR = os.path.dirname(os.path.abspath(__file__))


# ========== 工具函数 ==========

def filter_movies(movies, search=None, genre=None, year_min=None, year_max=None):
    """
    筛选电影列表
    """
    result = movies.copy()

    # 关键词搜索（标题、导演、演员、类型）
    if search:
        search_lower = search.lower()
        filtered = []
        for m in result:
            # 搜索标题
            if search_lower in m['title'].lower():
                filtered.append(m)
                continue
            # 搜索导演
            if search_lower in m.get('director', '').lower():
                filtered.append(m)
                continue
            # 搜索演员
            cast = m.get('cast', [])
            if any(search_lower in actor.lower() for actor in cast):
                filtered.append(m)
                continue
            # 搜索类型
            genres = m.get('genre', [])
            if any(search_lower in g.lower() for g in genres):
                filtered.append(m)
                continue
        result = filtered

    # 按类型筛选
    if genre:
        genre_lower = genre.lower()
        result = [m for m in result if any(genre_lower in g.lower() for g in m.get('genre', []))]

    # 按年份范围筛选
    if year_min is not None:
        result = [m for m in result if m.get('year', 0) >= year_min]
    if year_max is not None:
        result = [m for m in result if m.get('year', 0) <= year_max]

    return result


def sort_movies(movies, sort_by='rank', order='asc'):
    """
    排序电影列表
    """
    reverse = (order.lower() == 'desc')

    # 支持的排序字段
    valid_fields = ['rank', 'title', 'year', 'rating', 'sentiment']
    if sort_by not in valid_fields:
        sort_by = 'rank'

    # 对于字符串字段，不区分大小写排序
    if sort_by == 'title':
        return sorted(movies, key=lambda x: x.get(sort_by, '').lower(), reverse=reverse)

    return sorted(movies, key=lambda x: x.get(sort_by, 0), reverse=reverse)


def paginate(data, page, per_page):
    """
    分页处理
    """
    total = len(data)
    start = (page - 1) * per_page
    end = start + per_page

    # 处理越界
    if start >= total:
        return [], total

    return data[start:end], total


# ========== API 路由 ==========

@app.route('/api/movies', methods=['GET'])
def api_movies():
    """
    获取电影列表 API
    支持参数：
    - page: 页码（默认1）
    - per_page: 每页数量（默认20，最大100）
    - search: 搜索关键词（标题、导演、演员、类型）
    - genre: 按类型筛选
    - year_min: 最小年份
    - year_max: 最大年份
    - sort: 排序字段（rank/title/year/rating/sentiment，默认rank）
    - order: 排序方向（asc/desc，默认asc）
    """
    # 分页参数
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
    except ValueError:
        return jsonify({
            'success': False,
            'error': '分页参数必须是整数'
        }), 400

    # 限制每页数量
    per_page = min(max(per_page, 1), 100)
    page = max(page, 1)

    # 筛选参数
    search = request.args.get('search', '').strip() or None
    genre = request.args.get('genre', '').strip() or None

    # 年份参数
    year_min = request.args.get('year_min')
    year_max = request.args.get('year_max')
    try:
        year_min = int(year_min) if year_min else None
        year_max = int(year_max) if year_max else None
    except ValueError:
        return jsonify({
            'success': False,
            'error': '年份参数必须是整数'
        }), 400

    # 排序参数
    sort_by = request.args.get('sort', 'rank').strip()
    order = request.args.get('order', 'asc').strip()

    # 1. 筛选
    filtered = filter_movies(
        MOVIES_DATA,
        search=search,
        genre=genre,
        year_min=year_min,
        year_max=year_max
    )

    # 2. 排序
    sorted_movies = sort_movies(filtered, sort_by=sort_by, order=order)

    # 3. 分页
    data, total = paginate(sorted_movies, page, per_page)

    return jsonify({
        'success': True,
        'total': total,
        'page': page,
        'per_page': per_page,
        'total_pages': (total + per_page - 1) // per_page,
        'data': data
    })


@app.route('/api/movies/<int:movie_rank>', methods=['GET'])
def api_movie_detail(movie_rank):
    """
    获取单部电影详情
    """
    for movie in MOVIES_DATA:
        if movie['rank'] == movie_rank:
            return jsonify({
                'success': True,
                'data': movie
            })

    return jsonify({
        'success': False,
        'error': '电影未找到'
    }), 404


@app.route('/api/genres', methods=['GET'])
def api_genres():
    """
    获取所有电影类型列表
    """
    genres = set()
    for movie in MOVIES_DATA:
        for g in movie.get('genre', []):
            genres.add(g.strip())

    return jsonify({
        'success': True,
        'data': sorted(list(genres))
    })


@app.route('/api/stats', methods=['GET'])
def api_stats():
    """
    获取数据统计信息
    """
    total = len(MOVIES_DATA)
    ratings = [m['rating'] for m in MOVIES_DATA if m.get('rating')]
    years = [m['year'] for m in MOVIES_DATA if m.get('year')]
    sentiments = [m['sentiment'] for m in MOVIES_DATA if m.get('sentiment')]

    return jsonify({
        'success': True,
        'data': {
            'total_movies': total,
            'avg_rating': round(sum(ratings) / len(ratings), 2) if ratings else 0,
            'max_rating': max(ratings) if ratings else 0,
            'min_rating': min(ratings) if ratings else 0,
            'year_range': {
                'min': min(years) if years else 0,
                'max': max(years) if years else 0
            },
            'avg_sentiment': round(sum(sentiments) / len(sentiments), 4) if sentiments else 0
        }
    })


# ========== Pandas 统计分析接口 ==========

# 预先将电影数据转换为 DataFrame，供统计接口使用
def get_movies_df():
    """将电影列表转换为 Pandas DataFrame"""
    records = []
    for m in MOVIES_DATA:
        records.append({
            'rank': m.get('rank'),
            'title': m.get('title'),
            'year': m.get('year', 0),
            'region': m.get('region', '未知'),
            'genre': m.get('genre', []),
            'rating': m.get('rating', 0),
            'sentiment': m.get('sentiment', 0),
            'director': m.get('director', '未知'),
        })
    return pd.DataFrame(records)


@app.route('/api/stats/genres', methods=['GET'])
def api_stats_genres():
    """
    各类型电影数量统计
    使用 Pandas explode 展开 genre 数组后聚合
    """
    df = get_movies_df()

    # 展开 genre 数组（每部电影可能有多个类型）
    df_exploded = df.explode('genre')
    df_exploded = df_exploded[df_exploded['genre'].notna() & (df_exploded['genre'] != '')]

    # 按类型统计数量
    genre_counts = df_exploded.groupby('genre').size().reset_index(name='count')
    genre_counts = genre_counts.sort_values('count', ascending=False)

    result = []
    for _, row in genre_counts.iterrows():
        result.append({
            'genre': row['genre'],
            'count': int(row['count'])
        })

    return jsonify({
        'success': True,
        'total': len(result),
        'data': result
    })


@app.route('/api/stats/scatter', methods=['GET'])
def api_stats_scatter():
    """情感得分 vs 评分散点图数据"""
    df = get_movies_df()
    df = df[df['rating'] > 0]
    result = []
    for _, row in df.iterrows():
        result.append({
            'title': row['title'],
            'rating': float(row['rating']),
            'sentiment': float(row['sentiment']) if pd.notna(row['sentiment']) else 0,
            'genre': row['genre'] if isinstance(row['genre'], list) else []
        })
    return jsonify({'success': True, 'data': result})


@app.route('/api/stats/decade-quality', methods=['GET'])
def api_stats_decade_quality():
    """产量与口碑双轴图：每个十年的电影数量和平均评分"""
    df = get_movies_df()
    df = df[df['year'] > 0]
    min_year = (df['year'].min() // 10) * 10
    max_year = ((df['year'].max() // 10) + 1) * 10
    bins = list(range(min_year, max_year + 1, 10))
    labels = [f'{b}s' for b in bins[:-1]]
    df['decade'] = pd.cut(df['year'], bins=bins, labels=labels, right=False)
    decade_stats = df.groupby('decade', observed=False).agg(
        count=('rating', 'size'),
        avg_rating=('rating', 'mean')
    ).reset_index()
    result = []
    for _, row in decade_stats.iterrows():
        item = {'decade': str(row['decade']), 'count': int(row['count'])}
        if pd.notna(row['avg_rating']):
            item['avg_rating'] = round(float(row['avg_rating']), 2)
        result.append(item)
    return jsonify({'success': True, 'data': result})


@app.route('/api/stats/top-directors', methods=['GET'])
def api_stats_top_directors():
    """导演产量TOP10（用于条形图）"""
    df = get_movies_df()
    directors = df[df['director'] != '未知']['director'].value_counts().head(10)
    result = [{'name': name, 'count': int(count)} for name, count in directors.items()]
    return jsonify({'success': True, 'data': result})


@app.route('/api/stats/genre-director-sankey', methods=['GET'])
def api_stats_sankey():
    """桑基图数据：地区 -> 类型 -> 导演（各取TOP）"""
    df = get_movies_df()
    # 地区TOP5
    all_regions = []
    for r in df['region']:
        if pd.notna(r) and r != '未知':
            all_regions.extend([x.strip() for x in str(r).split(',') if x.strip()])
    top_regions = pd.Series(all_regions).value_counts().head(5).index.tolist()
    # 类型TOP5
    df_exploded = df.explode('genre')
    top_genres = df_exploded['genre'].value_counts().head(5).index.tolist()
    # 导演TOP5
    top_directors = df[df['director'] != '未知']['director'].value_counts().head(5).index.tolist()

    nodes = []
    node_set = set()
    links = []
    link_counts = {}

    def add_node(name):
        if name not in node_set:
            node_set.add(name)
            nodes.append({'name': name})

    for region in top_regions:
        add_node(region)
    for genre in top_genres:
        add_node(genre)
    for director in top_directors:
        add_node(director)

    for _, row in df.iterrows():
        regions = [x.strip() for x in str(row['region']).split(',') if x.strip()] if pd.notna(row['region']) else []
        genres = row['genre'] if isinstance(row['genre'], list) else []
        director = row['director'] if pd.notna(row['director']) and row['director'] != '未知' else None

        for r in regions:
            if r in top_regions:
                for g in genres:
                    if g in top_genres:
                        key = (r, g)
                        link_counts[key] = link_counts.get(key, 0) + 1
                    if director and director in top_directors:
                        key2 = (g, director)
                        link_counts[key2] = link_counts.get(key2, 0) + 1

    for (s, t), v in link_counts.items():
        links.append({'source': s, 'target': t, 'value': v})

    return jsonify({'success': True, 'nodes': nodes, 'links': links})


@app.route('/api/stats/radar-sample', methods=['GET'])
def api_stats_radar():
    """雷达图数据：随机取5部电影的多维对比"""
    df = get_movies_df()
    sample = df.sample(min(5, len(df))) if len(df) >= 5 else df
    result = []
    for _, row in sample.iterrows():
        result.append({
            'title': row['title'],
            'rating': float(row['rating']) if pd.notna(row['rating']) else 0,
            'sentiment': float(row['sentiment']) * 10 if pd.notna(row['sentiment']) else 0,
            'genre_count': len(row['genre']) if isinstance(row['genre'], list) else 1,
            'year_score': min(float(row['year'] - 1920) / 100, 10) if pd.notna(row['year']) else 0
        })
    return jsonify({'success': True, 'data': result})


@app.route('/api/stats/funnel', methods=['GET'])
def api_stats_funnel():
    """漏斗图数据：浏览 -> 搜索 -> 详情 -> 高评分"""
    total = len(MOVIES_DATA)
    high_rating = len([m for m in MOVIES_DATA if m.get('rating', 0) >= 9.0])
    has_summary = len([m for m in MOVIES_DATA if m.get('summary', '').strip() and m['summary'].strip() != '暂无简介'])
    positive = len([m for m in MOVIES_DATA if m.get('sentiment', 0) >= 0.8])
    return jsonify({
        'success': True,
        'data': [
            {'name': '全部电影', 'value': total},
            {'name': '有简介', 'value': has_summary},
            {'name': '情感积极(>=0.8)', 'value': positive},
            {'name': '高评分(>=9.0)', 'value': high_rating}
        ]
    })


@app.route('/api/stats/ripple-scatter', methods=['GET'])
def api_stats_ripple():
    """涟漪散点图：情感-评分-评价人数"""
    df = get_movies_df()
    df = df[df['rating'] > 0]
    result = []
    for _, row in df.iterrows():
        result.append([
            float(row['sentiment']) if pd.notna(row['sentiment']) else 0,
            float(row['rating']),
            int(row['rank']),
            row['title']
        ])
    return jsonify({'success': True, 'data': result})


@app.route('/api/keywords', methods=['GET'])
def api_keywords():
    """关键词词频API（供词云使用），从CSV读取"""
    from collections import Counter
    keyword_counter = Counter()
    try:
        csv_df = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'douban_drama_processed.csv'))
        for _, row in csv_df.iterrows():
            kw_str = str(row.get('Keywords', ''))
            if kw_str and kw_str != 'nan' and kw_str.strip():
                keywords = [k.strip() for k in kw_str.split(',') if k.strip()]
                keyword_counter.update(keywords)
    except Exception as e:
        print(f'[关键词API错误] {e}')
    top = keyword_counter.most_common(200)
    return jsonify([{'name': w, 'value': c} for w, c in top])


@app.route('/dashboard')
def dashboard():
    """数据仪表盘页面"""
    return render_template('dashboard.html')


@app.route('/api/stats/years', methods=['GET'])
def api_stats_years():
    """
    按十年为区间的电影数量统计
    使用 Pandas cut 进行分箱聚合
    """
    df = get_movies_df()
    df = df[df['year'] > 0]

    # 计算年份范围，向下取整到最近的十年
    min_year = (df['year'].min() // 10) * 10
    max_year = ((df['year'].max() // 10) + 1) * 10

    # 创建十年区间
    bins = list(range(min_year, max_year + 1, 10))
    labels = [f'{b}s' for b in bins[:-1]]

    df['decade'] = pd.cut(df['year'], bins=bins, labels=labels, right=False)

    # 统计每个十年的电影数量
    decade_counts = df.groupby('decade', observed=False).size().reset_index(name='count')
    decade_counts = decade_counts.sort_values('decade')

    result = []
    for _, row in decade_counts.iterrows():
        result.append({
            'decade': str(row['decade']),
            'count': int(row['count'])
        })

    return jsonify({
        'success': True,
        'total': len(result),
        'data': result
    })


@app.route('/api/stats/regions', methods=['GET'])
def api_stats_regions():
    """
    各地区电影数量统计
    使用 Pandas value_counts 聚合
    支持逗号分隔的多地区处理
    """
    df = get_movies_df()

    # 处理多地区（如 "中国大陆, 中国香港"）
    all_regions = []
    for region_str in df['region']:
        if pd.notna(region_str) and region_str != '未知':
            # 按逗号分割并清理
            regions = [r.strip() for r in str(region_str).split(',') if r.strip()]
            all_regions.extend(regions)

    # 使用 Pandas Series 统计
    region_series = pd.Series(all_regions)
    region_counts = region_series.value_counts().reset_index()
    region_counts.columns = ['region', 'count']

    result = []
    for _, row in region_counts.iterrows():
        result.append({
            'region': row['region'],
            'count': int(row['count'])
        })

    return jsonify({
        'success': True,
        'total': len(result),
        'data': result
    })


@app.route('/api/stats/rating-distribution', methods=['GET'])
def api_stats_rating_distribution():
    """
    评分分布统计（按0.5分一档）
    使用 Pandas cut 进行分箱聚合
    """
    df = get_movies_df()
    df = df[df['rating'] > 0]

    # 创建0.5分一档的区间
    # 评分范围通常是 7.0 - 9.7
    bins = [7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0]
    labels = ['7.0-7.5', '7.5-8.0', '8.0-8.5', '8.5-9.0', '9.0-9.5', '9.5-10.0']

    df['rating_range'] = pd.cut(df['rating'], bins=bins, labels=labels, right=False, include_lowest=True)

    # 统计每个区间的电影数量
    rating_counts = df.groupby('rating_range', observed=False).size().reset_index(name='count')

    result = []
    for _, row in rating_counts.iterrows():
        item = {
            'range': str(row['rating_range']),
            'count': int(row['count'])
        }
        result.append(item)

    # 同时计算每个区间的平均评分
    rating_avg = df.groupby('rating_range', observed=False)['rating'].mean().reset_index(name='avg_rating')
    for i, (_, row) in enumerate(rating_avg.iterrows()):
        if i < len(result):
            avg_val = row['avg_rating']
            # 处理 NaN 值
            if pd.notna(avg_val):
                result[i]['avg_rating'] = round(float(avg_val), 2)

    return jsonify({
        'success': True,
        'total': len(result),
        'data': result
    })


# ========== 静态文件服务 ==========

@app.route('/')
def index():
    """首页 - 返回 index.html"""
    index_path = os.path.join(STATIC_DIR, 'index.html')
    if os.path.exists(index_path):
        return send_from_directory(STATIC_DIR, 'index.html')
    return jsonify({
        'message': '豆瓣电影 API 服务',
        'endpoints': {
            'movies': '/api/movies',
            'movie_detail': '/api/movies/<rank>',
            'genres': '/api/genres',
            'stats': '/api/stats'
        }
    })


@app.route('/<path:filename>')
def serve_static(filename):
    """提供静态文件"""
    file_path = os.path.join(STATIC_DIR, filename)
    if os.path.exists(file_path) and os.path.isfile(file_path):
        return send_from_directory(STATIC_DIR, filename)
    return jsonify({'success': False, 'error': '文件未找到'}), 404


# ========== 错误处理 ==========

@app.errorhandler(404)
def not_found(error):
    return jsonify({'success': False, 'error': '接口未找到'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'success': False, 'error': '服务器内部错误'}), 500


# ========== 主程序 ==========

if __name__ == '__main__':
    print("=" * 50)
    print("Flask 电影 API 服务")
    print("=" * 50)
    print(f"电影数据: {len(MOVIES_DATA)} 部")
    print(f"API 文档:")
    print(f"  GET /api/movies          - 电影列表（支持分页/搜索/筛选/排序）")
    print(f"  GET /api/movies/<rank>   - 电影详情")
    print(f"  GET /api/genres          - 类型列表")
    print(f"  GET /api/stats           - 数据统计")
    print(f"  GET /                    - 首页")
    print("=" * 50)
    print("\n服务运行在 http://127.0.0.1:5001")
    print("\n示例请求:")
    print("  http://127.0.0.1:5001/api/movies")
    print("  http://127.0.0.1:5001/api/movies?search=肖申克")
    print("  http://127.0.0.1:5001/api/movies?genre=剧情&sort=rating&order=desc")
    print("  http://127.0.0.1:5001/api/movies?year_min=1990&year_max=2000")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5001)
