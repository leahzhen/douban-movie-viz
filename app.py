# -*- coding: utf-8 -*-
"""
Flask电影数据可视化应用
功能：
1. 电影列表展示
2. 电影详情页
3. 基于内容的推荐算法
4. 情感分析API
"""

import json
import os
import io
import csv as csv_lib
import pandas as pd
from flask import Flask, render_template, jsonify, request, Response
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import jieba
import jieba.analyse

app = Flask(__name__)

# ========== 工具函数 ==========

def sanitize_filename(name):
    """清理文件名中的非法字符"""
    invalid = '<>:"/\\|?*'
    for c in invalid:
        name = name.replace(c, '_')
    return name.strip()

# ========== 配置 ==========
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, 'douban_drama_processed.csv')
POSTERS_DIR = os.path.join(BASE_DIR, 'posters')

# 全局DataFrame
df = None
cosine_sim = None
indices = None


def load_data():
    """加载CSV数据并预处理"""
    global df, cosine_sim, indices
    
    print("[加载数据] 读取CSV...")
    df = pd.read_csv(CSV_PATH)
    
    # 确保必要列存在
    if 'Sentiment-score' not in df.columns:
        print("[警告] CSV中缺少Sentiment-score列，请运行movie_data_processor.py")
    
    # 构建推荐系统
    print("[推荐系统] 构建TF-IDF模型...")
    build_recommendation_model()
    
    print(f"[完成] 加载了 {len(df)} 部电影")


def build_recommendation_model():
    """
    构建基于内容的推荐模型
    将Genre、Director、Cast拼接成特征字符串，计算余弦相似度
    """
    global cosine_sim, indices
    
    # 创建特征字符串
    def create_features(row):
        genre = str(row.get('genre', '')).replace(',', ' ')
        director = str(row.get('director_cast', '')).replace('导演:', '').replace('主演:', '')
        cast = str(row.get('actors', '')).replace(',', ' ')
        # 合并特征
        features = f"{genre} {director} {cast}"
        # 使用jieba分词
        words = jieba.cut(features)
        return ' '.join(words)
    
    df['features'] = df.apply(create_features, axis=1)
    
    # TF-IDF向量化
    tfidf = TfidfVectorizer(stop_words='english', max_features=5000)
    tfidf_matrix = tfidf.fit_transform(df['features'])
    
    # 计算余弦相似度
    cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)
    
    # 创建标题到索引的映射
    indices = pd.Series(df.index, index=df['title']).drop_duplicates()
    
    print(f"[推荐系统] TF-IDF矩阵形状: {tfidf_matrix.shape}")


def get_recommendations(title, top_n=5):
    """
    根据电影名获取推荐
    返回相似度最高的前N部电影（排除自身）
    """
    if title not in indices:
        return []
    
    idx = indices[title]
    
    # 获取该电影与其他所有电影的相似度
    sim_scores = list(enumerate(cosine_sim[idx]))
    
    # 按相似度排序（排除自身）
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    sim_scores = sim_scores[1:top_n+1]  # 排除自身，取前N
    
    # 获取电影索引
    movie_indices = [i[0] for i in sim_scores]
    
    # 返回推荐结果
    recommendations = []
    for i, movie_idx in enumerate(movie_indices):
        movie = df.iloc[movie_idx]
        recommendations.append({
            'rank': int(movie['rank']),
            'title': str(movie['title']),
            'rating': float(movie['rating']) if pd.notna(movie['rating']) else 0,
            'genre': str(movie.get('genre', '未知')),
            'similarity': round(float(sim_scores[i][1]), 4),
        })
    
    return recommendations


# ========== 路由 ==========

@app.route('/')
def index():
    """首页 - 展示电影列表"""
    # 读取电影数据（取前50部展示）
    movies = []
    for _, row in df.head(50).iterrows():
        movies.append({
            'rank': int(row['rank']),
            'title': str(row['title']),
            'rating': float(row['rating']) if pd.notna(row['rating']) else 0,
            'year': int(row['year']) if pd.notna(row['year']) else 0,
            'genre': str(row.get('genre', '未知')),
            'poster': f"/static/posters/{int(row['rank']):04d}_{sanitize_filename(str(row['title']))}.jpg",
        })
    
    return render_template('index.html', movies=movies, total=len(df))


@app.route('/movie/<int:movie_id>')
def movie_detail(movie_id):
    """电影详情页"""
    # 根据rank查找电影
    movie_data = df[df['rank'] == movie_id]
    
    if movie_data.empty:
        return "电影未找到", 404
    
    row = movie_data.iloc[0]
    
    # 解析reviews（JSON字符串）
    reviews = []
    try:
        reviews_str = str(row.get('reviews', '[]'))
        if reviews_str and reviews_str != 'nan':
            reviews = json.loads(reviews_str)
    except Exception:
        reviews = []
    
    # 获取推荐
    title = str(row['title'])
    recommendations = get_recommendations(title, top_n=5)
    
    movie = {
        'rank': int(row['rank']),
        'title': title,
        'rating': float(row['rating']) if pd.notna(row['rating']) else 0,
        'vote_count': int(row['vote_count']) if pd.notna(row['vote_count']) else 0,
        'year': int(row['year']) if pd.notna(row['year']) else 0,
        'release_date': str(row.get('release_date', '未知')),
        'region': str(row.get('region', '未知')),
        'genre': str(row.get('genre', '未知')),
        'actors': str(row.get('actors', '未知')),
        'director_cast': str(row.get('director_cast', '未知')),
        'summary': str(row.get('summary', '暂无简介')),
        'sentiment_score': float(row.get('Sentiment-score', 0)),
        'keywords': str(row.get('Keywords', '')),
        'reviews': reviews[:5],  # 只展示前5条评论
        'recommendations': recommendations,
        'poster': f"/static/posters/{int(row['rank']):04d}_{sanitize_filename(title)}.jpg",
    }
    
    return render_template('movie_detail.html', movie=movie)


@app.route('/api/sentiment')
def api_sentiment():
    """
    情感分析API
    返回积极、中性、消极分类统计
    """
    if 'Sentiment-score' not in df.columns:
        return jsonify({
            'error': 'Sentiment-score列不存在，请先运行数据处理脚本'
        }), 500
    
    scores = df['Sentiment-score']
    
    # 分类：>0.6积极, 0.4-0.6中性, <0.4消极
    positive = int((scores > 0.6).sum())
    neutral = int(((scores >= 0.4) & (scores <= 0.6)).sum())
    negative = int((scores < 0.4).sum())
    
    # 按评分区间统计
    bins = [0, 0.2, 0.4, 0.6, 0.8, 1.0]
    labels = ['0-0.2', '0.2-0.4', '0.4-0.6', '0.6-0.8', '0.8-1.0']
    hist, _ = pd.cut(scores, bins=bins, labels=labels, include_lowest=True), None
    distribution = pd.Series(hist).value_counts().sort_index().to_dict()
    
    result = {
        'categories': ['积极', '中性', '消极'],
        'counts': [positive, neutral, negative],
        'distribution': {
            'ranges': labels,
            'counts': [int(distribution.get(label, 0)) for label in labels]
        },
        'total': len(df),
        'mean_score': round(float(scores.mean()), 4)
    }
    
    return jsonify(result)


@app.route('/api/recommendations/<title>')
def api_recommendations(title):
    """推荐API"""
    recommendations = get_recommendations(title, top_n=5)
    return jsonify({
        'title': title,
        'recommendations': recommendations
    })


@app.route('/api/movies')
def api_movies():
    """获取电影列表API（支持分页和筛选）"""
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 20))

    start = (page - 1) * per_page
    end = start + per_page

    movies = []
    for _, row in df.iloc[start:end].iterrows():
        movies.append({
            'rank': int(row['rank']),
            'title': str(row['title']),
            'rating': float(row['rating']) if pd.notna(row['rating']) else 0,
            'year': int(row['year']) if pd.notna(row['year']) else 0,
            'genre': str(row.get('genre', '未知')),
        })

    return jsonify({
        'movies': movies,
        'total': len(df),
        'page': page,
        'per_page': per_page
    })


@app.route('/api/filter_meta')
def api_filter_meta():
    """
    筛选元数据API
    返回所有可选的类型列表和年份列表，供前端筛选栏使用
    """
    # 固定的24种分类列表
    FIXED_GENRES = [
        '剧情', '喜剧', '动作', '爱情', '科幻', '动画', '悬疑', '惊悚', '恐怖', '犯罪',
        '冒险', '奇幻', '战争', '传记', '历史', '古装', '家庭', '同性', '音乐', '歌舞',
        '纪录片', '西部', '运动', '黑色电影'
    ]

    # 提取所有年份
    all_years = sorted(df['year'].dropna().unique().tolist())

    return jsonify({
        'genres': FIXED_GENRES,
        'years': all_years,
        'min_rating': 0,
        'max_rating': 10,
    })


@app.route('/api/search')
def api_search():
    """
    搜索/筛选API
    支持参数：genre, year, min_rating, max_rating, keyword, page, per_page
    """
    keyword = request.args.get('keyword', '').strip()
    genre = request.args.get('genre', '').strip()
    year = request.args.get('year', '').strip()
    min_rating = float(request.args.get('min_rating', 0))
    max_rating = float(request.args.get('max_rating', 10))
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 50))

    filtered = df.copy()

    # 关键词搜索（标题模糊匹配）
    if keyword:
        filtered = filtered[filtered['title'].str.contains(keyword, case=False, na=False)]

    # 类型筛选
    if genre:
        filtered = filtered[filtered['genre'].str.contains(genre, case=False, na=False)]

    # 年份筛选（支持单年份或范围）
    year_min = request.args.get('year_min', '').strip()
    year_max = request.args.get('year_max', '').strip()
    if year_min:
        filtered = filtered[filtered['year'] >= int(year_min)]
    if year_max:
        filtered = filtered[filtered['year'] <= int(year_max)]
    if year and not year_min and not year_max:
        filtered = filtered[filtered['year'] == int(year)]

    # 评分范围筛选
    filtered = filtered[
        (filtered['rating'] >= min_rating) &
        (filtered['rating'] <= max_rating)
    ]

    total = len(filtered)
    start = (page - 1) * per_page
    end = start + per_page
    page_data = filtered.iloc[start:end]

    movies = []
    for _, row in page_data.iterrows():
        movies.append({
            'rank': int(row['rank']),
            'title': str(row['title']),
            'rating': float(row['rating']) if pd.notna(row['rating']) else 0,
            'year': int(row['year']) if pd.notna(row['year']) else 0,
            'genre': str(row.get('genre', '未知')),
            'poster': f"/static/posters/{int(row['rank']):04d}_{sanitize_filename(str(row['title']))}.jpg",
        })

    return jsonify({
        'movies': movies,
        'total': total,
        'page': page,
        'per_page': per_page,
        'total_pages': max(1, (total + per_page - 1) // per_page)
    })


@app.route('/api/export_csv')
def api_export_csv():
    """
    导出筛选结果为CSV
    支持与 /api/search 相同的筛选参数
    """
    keyword = request.args.get('keyword', '').strip()
    genre = request.args.get('genre', '').strip()
    year = request.args.get('year', '').strip()
    min_rating = float(request.args.get('min_rating', 0))
    max_rating = float(request.args.get('max_rating', 10))

    filtered = df.copy()

    if keyword:
        filtered = filtered[filtered['title'].str.contains(keyword, case=False, na=False)]
    if genre:
        filtered = filtered[filtered['genre'].str.contains(genre, case=False, na=False)]
    # 年份筛选（支持单年份或范围）
    year_min = request.args.get('year_min', '').strip()
    year_max = request.args.get('year_max', '').strip()
    if year_min:
        filtered = filtered[filtered['year'] >= int(year_min)]
    if year_max:
        filtered = filtered[filtered['year'] <= int(year_max)]
    if year and not year_min and not year_max:
        filtered = filtered[filtered['year'] == int(year)]
    filtered = filtered[
        (filtered['rating'] >= min_rating) &
        (filtered['rating'] <= max_rating)
    ]

    # 生成CSV
    output = io.StringIO()
    writer = csv_lib.writer(output)
    # BOM for Excel compatibility
    writer.writerow(['\ufeff排名', '标题', '评分', '年份', '类型', '地区', '导演/主演', '情感得分'])

    for _, row in filtered.iterrows():
        writer.writerow([
            int(row['rank']),
            str(row['title']),
            float(row['rating']) if pd.notna(row['rating']) else 0,
            int(row['year']) if pd.notna(row['year']) else 0,
            str(row.get('genre', '未知')),
            str(row.get('region', '未知')),
            str(row.get('director_cast', '未知')),
            round(float(row.get('Sentiment-score', 0)), 4) if pd.notna(row.get('Sentiment-score')) else 0,
        ])

    csv_data = output.getvalue()
    # 构建文件名
    filename_parts = []
    if genre: filename_parts.append(genre)
    if year: filename_parts.append(year)
    filename = '_'.join(filename_parts) if filename_parts else 'all'
    filename = f"movies_{filename}.csv"

    return Response(
        csv_data.encode('utf-8-sig'),
        mimetype='text/csv',
        headers={'Content-Disposition': f'attachment; filename={filename}'}
    )


@app.route('/api/movies_sentiment')
def api_movies_sentiment():
    """
    获取电影评分与情感得分数据（供水平柱状图使用）
    返回所有电影的 title, rating, sentiment_score
    """
    movies = []
    for _, row in df.iterrows():
        movies.append({
            'title': str(row['title']),
            'rating': float(row['rating']) if pd.notna(row['rating']) else 0,
            'sentiment_score': float(row['Sentiment-score']) if pd.notna(row.get('Sentiment-score')) else 0,
        })
    return jsonify({'movies': movies})


@app.route('/api/stats')
def api_stats():
    """
    数据统计API
    返回KPI指标和各维度分布数据，供数据分析页面使用
    """
    import numpy as np
    from collections import Counter
    
    # KPI
    total = len(df)
    avg_rating = round(float(df['rating'].mean()), 2) if pd.notna(df['rating'].mean()) else 0
    median_rating = round(float(df['rating'].median()), 2) if pd.notna(df['rating'].median()) else 0
    
    # 最高评分电影
    max_idx = df['rating'].idxmax() if df['rating'].notna().any() else None
    max_movie = {}
    if max_idx is not None:
        max_movie = {
            'title': str(df.loc[max_idx, 'title']),
            'rating': float(df.loc[max_idx, 'rating'])
        }
    
    # 类型分布（从genre列提取，匹配24种标准分类）
    FIXED_GENRES = [
        '剧情', '喜剧', '动作', '爱情', '科幻', '动画', '悬疑', '惊悚', '恐怖', '犯罪',
        '冒险', '奇幻', '战争', '传记', '历史', '古装', '家庭', '同性', '音乐', '歌舞',
        '纪录片', '西部', '运动', '黑色电影'
    ]
    genre_counter = Counter()
    for g in df['genre'].dropna():
        for genre in str(g).split(','):
            genre = genre.strip()
            if genre in FIXED_GENRES:
                genre_counter[genre] += 1
    genre_distribution = [{'name': g, 'value': genre_counter.get(g, 0)} for g in FIXED_GENRES]
    genre_distribution = [g for g in genre_distribution if g['value'] > 0]
    
    # 评分分布
    rating_bins = [(7, 7.5), (7.5, 8), (8, 8.5), (8.5, 9), (9, 9.5), (9.5, 10)]
    rating_distribution = []
    for low, high in rating_bins:
        count = int(((df['rating'] >= low) & (df['rating'] < high)).sum())
        if low == 9.5:
            count = int(((df['rating'] >= low) & (df['rating'] <= high)).sum())
        rating_distribution.append({'range': f'{low}-{high}', 'count': count})
    
    # 年代分布
    df_copy = df.copy()
    df_copy['decade'] = (df_copy['year'] // 10 * 10).astype(int)
    decade_counts = df_copy['decade'].value_counts().sort_index()
    decade_distribution = []
    for decade, count in decade_counts.items():
        if pd.notna(decade):
            decade_distribution.append({
                'decade': f'{int(decade)}s',
                'count': int(count)
            })
    
    # 情感分布
    scores = df['Sentiment-score']
    positive = int((scores > 0.6).sum())
    neutral = int(((scores >= 0.4) & (scores <= 0.6)).sum())
    negative = int((scores < 0.4).sum())
    
    return jsonify({
        'total': total,
        'avg_rating': avg_rating,
        'max_rating_movie': max_movie,
        'median_rating': median_rating,
        'genre_distribution': genre_distribution,
        'rating_distribution': rating_distribution,
        'decade_distribution': decade_distribution,
        'sentiment': {
            'positive': positive,
            'neutral': neutral,
            'negative': negative
        }
    })


# ========== 仪表盘图表API ==========

@app.route('/api/stats/genres')
def api_stats_genres():
    """类型分布统计"""
    from collections import Counter
    FIXED_GENRES = ['剧情','喜剧','动作','爱情','科幻','动画','悬疑','惊悚','恐怖','犯罪','冒险','奇幻','战争','传记','历史','古装','家庭','同性','音乐','歌舞','纪录片','西部','运动','黑色电影']
    counter = Counter()
    for g in df['genre'].dropna():
        for genre in str(g).split(','):
            genre = genre.strip()
            if genre in FIXED_GENRES:
                counter[genre] += 1
    data = [{'genre': g, 'count': counter.get(g, 0)} for g in FIXED_GENRES if counter.get(g, 0) > 0]
    data.sort(key=lambda x: x['count'], reverse=True)
    return jsonify({'data': data})

@app.route('/api/stats/years')
def api_stats_years():
    """年代分布统计"""
    df_copy = df.copy()
    df_copy['decade'] = (df_copy['year'] // 10 * 10).astype(int)
    decade_counts = df_copy['decade'].value_counts().sort_index()
    data = [{'decade': f'{int(d)}s', 'count': int(c)} for d, c in decade_counts.items() if pd.notna(d)]
    return jsonify({'data': data})

@app.route('/api/stats/rating-distribution')
def api_stats_rating_distribution():
    """评分分布统计"""
    bins = [(7,7.5),(7.5,8),(8,8.5),(8.5,9),(9,9.5),(9.5,10)]
    data = []
    for low, high in bins:
        mask = (df['rating'] >= low) & (df['rating'] < high)
        if low == 9.5:
            mask = (df['rating'] >= low) & (df['rating'] <= high)
        subset = df[mask]
        data.append({
            'range': f'{low}-{high}',
            'count': int(mask.sum()),
            'avg_rating': round(float(subset['rating'].mean()), 2) if len(subset) > 0 else None
        })
    return jsonify({'data': data})

@app.route('/api/stats/regions')
def api_stats_regions():
    """地区分布统计 TOP10"""
    from collections import Counter
    counter = Counter()
    for r in df['region'].dropna():
        for region in str(r).split(','):
            region = region.strip()
            if region:
                counter[region] += 1
    top = counter.most_common(10)
    data = [{'region': r, 'count': c} for r, c in top]
    return jsonify({'data': data})

@app.route('/api/stats/scatter')
def api_stats_scatter():
    """情感vs评分散点图数据"""
    data = []
    for _, row in df.iterrows():
        genres = [g.strip() for g in str(row.get('genre', '')).split(',') if g.strip()]
        data.append({
            'title': str(row['title']),
            'rating': float(row['rating']) if pd.notna(row['rating']) else 0,
            'sentiment': float(row.get('Sentiment-score', 0)) if pd.notna(row.get('Sentiment-score')) else 0,
            'genre': genres
        })
    return jsonify({'data': data})

@app.route('/api/stats/decade-quality')
def api_stats_decade_quality():
    """产量与口碑双轴图数据"""
    df_copy = df.copy()
    df_copy['decade'] = (df_copy['year'] // 10 * 10).astype(int)
    grouped = df_copy.groupby('decade').agg({'rating': 'mean', 'title': 'count'}).reset_index()
    grouped.columns = ['decade', 'avg_rating', 'count']
    data = []
    for _, row in grouped.iterrows():
        if pd.notna(row['decade']):
            data.append({
                'decade': f'{int(row["decade"])}s',
                'count': int(row['count']),
                'avg_rating': round(float(row['avg_rating']), 2)
            })
    data.sort(key=lambda x: x['decade'])
    return jsonify({'data': data})

@app.route('/api/stats/top-directors')
def api_stats_top_directors():
    """导演产量TOP10"""
    from collections import Counter
    counter = Counter()
    for dc in df['director_cast'].dropna():
        text = str(dc)
        if '导演:' in text:
            director_part = text.split('主演:')[0] if '主演:' in text else text
            director_part = director_part.replace('导演:', '').strip()
            for d in director_part.split(','):
                d = d.strip()
                if d and len(d) > 1:
                    counter[d] += 1
    top = counter.most_common(10)
    data = [{'name': n, 'count': c} for n, c in top]
    return jsonify({'data': data})

@app.route('/api/stats/radar-sample')
def api_stats_radar_sample():
    """雷达图样本数据（评分最高的5部电影）"""
    top5 = df.nlargest(5, 'rating')
    data = []
    for _, row in top5.iterrows():
        genres = [g.strip() for g in str(row.get('genre', '')).split(',') if g.strip()]
        year = int(row['year']) if pd.notna(row['year']) else 2000
        year_score = min(10, max(0, (year - 1920) / 10))
        data.append({
            'title': str(row['title']),
            'rating': float(row['rating']) if pd.notna(row['rating']) else 0,
            'sentiment': float(row.get('Sentiment-score', 0)) * 10 if pd.notna(row.get('Sentiment-score')) else 5,
            'genre_count': min(6, len(genres)),
            'year_score': round(year_score, 2)
        })
    return jsonify({'data': data})

@app.route('/api/stats/genre-director-sankey')
def api_stats_genre_director_sankey():
    """地区-类型-导演桑基图数据（限制节点数量确保可读性）"""
    from collections import Counter
    nodes = []
    links = []
    node_set = set()
    
    FIXED_GENRES = ['剧情','喜剧','动作','爱情','科幻','动画','悬疑','惊悚','恐怖','犯罪','冒险','奇幻','战争','传记','历史','古装','家庭','同性','音乐','歌舞','纪录片','西部','运动','黑色电影']
    
    # 统计地区和导演出现频次，只取高频的
    region_counter = Counter()
    director_counter = Counter()
    for _, row in df.iterrows():
        region = str(row.get('region', '未知')).split(',')[0].strip()
        if region:
            region_counter[region] += 1
        director_text = str(row.get('director_cast', ''))
        if '导演:' in director_text:
            director = director_text.replace('导演:', '').split('主演:')[0].split(',')[0].strip()
            if director and len(director) > 1:
                director_counter[director] += 1
    
    # 取TOP15地区和TOP15导演
    top_regions = set([r for r, c in region_counter.most_common(15)])
    top_directors = set([d for d, c in director_counter.most_common(15)])
    
    for _, row in df.iterrows():
        region = str(row.get('region', '未知')).split(',')[0].strip()
        genres = [g.strip() for g in str(row.get('genre', '')).split(',') if g.strip() in FIXED_GENRES]
        director_text = str(row.get('director_cast', ''))
        director = director_text.replace('导演:', '').split('主演:')[0].split(',')[0].strip() if '导演:' in director_text else ''
        
        # 只保留高频地区和导演
        if region not in top_regions:
            continue
        if director and director not in top_directors:
            director = ''
        
        if region and region not in node_set:
            node_set.add(region)
            nodes.append({'name': region})
        if genres and genres[0] not in node_set:
            node_set.add(genres[0])
            nodes.append({'name': genres[0]})
        if director and director not in node_set:
            node_set.add(director)
            nodes.append({'name': director})
        
        if region and genres:
            links.append({'source': region, 'target': genres[0], 'value': 1})
        if genres and director:
            links.append({'source': genres[0], 'target': director, 'value': 1})
    
    # 合并相同链接
    link_counter = Counter()
    for link in links:
        link_counter[(link['source'], link['target'])] += link['value']
    links = [{'source': s, 'target': t, 'value': v} for (s, t), v in link_counter.items()]
    
    return jsonify({'nodes': nodes, 'links': links})

@app.route('/api/stats/funnel')
def api_stats_funnel():
    """用户行为转化漏斗数据"""
    total = len(df)
    high_rating = int((df['rating'] >= 8.5).sum())
    very_high = int((df['rating'] >= 9.0).sum())
    classic = int((df['rating'] >= 9.5).sum())
    data = [
        {'name': '全部电影', 'value': total},
        {'name': '高分电影(≥8.5)', 'value': high_rating},
        {'name': '极高评分(≥9.0)', 'value': very_high},
        {'name': '经典之作(≥9.5)', 'value': classic}
    ]
    return jsonify({'data': data})

@app.route('/api/stats/ripple-scatter')
def api_stats_ripple_scatter():
    """情感-评分涟漪散点图数据"""
    data = []
    for _, row in df.iterrows():
        sentiment = float(row.get('Sentiment-score', 0)) if pd.notna(row.get('Sentiment-score')) else 0
        rating = float(row['rating']) if pd.notna(row['rating']) else 0
        year = int(row['year']) if pd.notna(row['year']) else 2000
        data.append([sentiment, rating, year, str(row['title'])])
    return jsonify({'data': data})


@app.route('/api/keywords')
def api_keywords():
    """
    关键词词频API
    聚合所有电影的Keywords列，统计词频，供词云使用
    """
    from collections import Counter

    keyword_counter = Counter()

    for _, row in df.iterrows():
        kw_str = str(row.get('Keywords', ''))
        if kw_str and kw_str != 'nan' and kw_str.strip():
            # Keywords列是以逗号分隔的关键词
            keywords = [k.strip() for k in kw_str.split(',') if k.strip()]
            keyword_counter.update(keywords)

    # 转换为 [{name, value}, ...] 格式，取前200个高频词
    top_keywords = keyword_counter.most_common(200)
    result = [{'name': word, 'value': count} for word, count in top_keywords]

    return jsonify(result)


@app.route('/dashboard')
def dashboard():
    """数据仪表盘页面（12图表）"""
    return render_template('dashboard.html')


@app.route('/analytics')
def analytics():
    """数据分析页面"""
    return render_template('analytics.html')


@app.route('/wordcloud')
def wordcloud():
    """词云页面"""
    return render_template('wordcloud.html')


@app.route('/profile')
def profile():
    """个人中心页面"""
    return render_template('profile.html')


# 添加静态文件路由（海报）
from flask import send_from_directory

@app.route('/static/posters/<path:filename>')
def serve_poster(filename):
    """提供海报图片"""
    return send_from_directory(POSTERS_DIR, filename)


# ========== 应用初始化 ==========
# 在应用启动时加载数据（适用于 gunicorn 和本地开发）
load_data()

# ========== 主程序 ==========
if __name__ == '__main__':
    # 运行Flask应用
    print("\n[启动] Flask应用运行在 http://127.0.0.1:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
