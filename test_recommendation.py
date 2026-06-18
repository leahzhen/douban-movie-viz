"""
测试推荐系统核心功能
"""

import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re


def load_and_preprocess():
    """加载并预处理数据"""
    print("【步骤1】加载数据...")
    df = pd.read_csv('end/douban_top250_with_keywords.csv', encoding='utf-8')
    print(f"成功加载 {len(df)} 部电影\n")
    
    print("【步骤2】预处理数据...")
    df_processed = df.copy()
    
    directors = []
    casts = []
    regions = []
    genres = []
    
    for info in df_processed['director_cast']:
        if pd.isna(info) or info == '未知':
            directors.append('')
            casts.append('')
            regions.append('')
            genres.append('')
            continue
        
        info_str = str(info)
        
        # 提取导演
        if '导演:' in info_str:
            director_part = info_str.split('导演:')[1].split('主演:')[0].strip()
            director_cn = ''.join([c for c in director_part if '\u4e00' <= c <= '\u9fff'])
            directors.append(director_cn if director_cn else '')
        else:
            directors.append('')
        
        # 提取主演
        if '主演:' in info_str:
            cast_part = info_str.split('主演:')[1].split('19')[0].split('20')[0].strip()
            cast_cn = ''.join([c for c in cast_part if '\u4e00' <= c <= '\u9fff' or c == ' '])
            casts.append(cast_cn.strip() if cast_cn.strip() else '')
        else:
            casts.append('')
        
        # 提取地区和类型
        parts = info_str.split('/')
        if len(parts) >= 3:
            region = parts[-2].strip()
            genre = parts[-1].strip()
            region_cn = ''.join([c for c in region if '\u4e00' <= c <= '\u9fff' or c == ' '])
            genre_cn = ''.join([c for c in genre if '\u4e00' <= c <= '\u9fff' or c == ' '])
            regions.append(region_cn.strip())
            genres.append(genre_cn.strip())
        else:
            regions.append('')
            genres.append('')
    
    df_processed['Director'] = directors
    df_processed['Cast'] = casts
    df_processed['Region'] = regions
    df_processed['Genre'] = genres
    
    # 创建特征字符串
    df_processed['Features'] = df_processed.apply(
        lambda row: f"{row['Genre']} {row['Director']} {row['Cast']} {row['Region']}",
        axis=1
    )
    
    print("数据预处理完成\n")
    return df_processed


def build_model(df_processed):
    """构建推荐模型"""
    print("【步骤3】构建TF-IDF模型...")
    
    features = df_processed['Features'].fillna('')
    
    tfidf_vectorizer = TfidfVectorizer(
        stop_words=None,
        max_features=5000,
        ngram_range=(1, 2)
    )
    
    tfidf_matrix = tfidf_vectorizer.fit_transform(features)
    print(f"TF-IDF矩阵形状: {tfidf_matrix.shape}")
    
    print("\n【步骤4】计算余弦相似度...")
    cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)
    print(f"余弦相似度矩阵形状: {cosine_sim.shape}\n")
    
    return cosine_sim


def get_recommendations(title, df_processed, cosine_sim, top_n=5):
    """获取推荐电影"""
    idx = df_processed[df_processed['title'] == title].index
    
    if len(idx) == 0:
        print(f"错误: 找不到电影 '{title}'")
        return None
    
    idx = idx[0]
    sim_scores = list(enumerate(cosine_sim[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    sim_scores = sim_scores[1:top_n+1]
    
    movie_indices = [i[0] for i in sim_scores]
    recommendations = df_processed.iloc[movie_indices][[
        'rank', 'title', 'year', 'region', 'genre', 'rating', 
        'Director', 'Cast'
    ]].copy()
    
    recommendations['similarity_score'] = [i[1] for i in sim_scores]
    
    return recommendations


def main():
    """主函数"""
    print("="*80)
    print("🎬 基于内容的电影推荐系统 - 测试版")
    print("="*80 + "\n")
    
    # 加载和预处理
    df_processed = load_and_preprocess()
    
    # 构建模型
    cosine_sim = build_model(df_processed)
    
    # 测试推荐
    test_movies = ["肖申克的救赎", "霸王别姬", "千与千寻", "泰坦尼克号"]
    
    for test_title in test_movies:
        print("="*80)
        print(f"📽️  测试电影: 《{test_title}》")
        print("="*80)
        
        recommendations = get_recommendations(test_title, df_processed, cosine_sim, top_n=5)
        
        if recommendations is not None:
            for idx, (_, movie) in enumerate(recommendations.iterrows(), 1):
                print(f"\n{idx}. 《{movie['title']}》")
                print(f"   排名: #{int(movie['rank'])} | 年份: {movie['year']} | 地区: {movie['region']}")
                print(f"   类型: {movie['genre']}")
                print(f"   评分: ⭐ {movie['rating']}")
                print(f"   导演: {movie['Director'][:20]}")
                print(f"   主演: {movie['Cast'][:40]}")
                print(f"   相似度: {movie['similarity_score']:.4f}")
        
        print("\n")
    
    print("="*80)
    print("✅ 测试完成！")
    print("="*80)


if __name__ == '__main__':
    main()
