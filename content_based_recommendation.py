"""
基于内容的电影推荐系统
使用Scikit-learn的TF-IDF和余弦相似度算法
"""

import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import os


def load_movie_data(csv_file='end/douban_top250_with_keywords.csv'):
    """
    加载电影数据
    
    参数:
        csv_file: CSV文件路径
    
    返回:
        DataFrame
    """
    if not os.path.exists(csv_file):
        print(f"错误: 找不到文件 {csv_file}")
        return None
    
    try:
        df = pd.read_csv(csv_file, encoding='utf-8')
        print(f"成功加载 {len(df)} 部电影数据")
        return df
    except Exception as e:
        print(f"加载数据失败: {e}")
        return None


def preprocess_data(df):
    """
    预处理数据，提取导演、主演、类型等信息
    
    参数:
        df: 原始DataFrame
    
    返回:
        处理后的DataFrame
    """
    # 创建副本，避免修改原数据
    df_processed = df.copy()
    
    # 从director_cast字段中提取导演、主演、年份、地区、类型
    # 格式示例: "导演: 弗兰克·德拉邦特 Frank Darabont 主演: 蒂姆·罗宾斯 Tim Robbins /... 1994 / 美国 / 犯罪 剧情"
    
    directors = []
    casts = []
    years = []
    regions = []
    genres = []
    
    for info in df_processed['director_cast']:
        if pd.isna(info) or info == '未知':
            directors.append('')
            casts.append('')
            years.append('')
            regions.append('')
            genres.append('')
            continue
        
        info_str = str(info)
        
        # 提取导演
        if '导演:' in info_str:
            director_part = info_str.split('导演:')[1].split('主演:')[0].strip()
            # 只保留中文名字
            director_cn = ''.join([c for c in director_part if '\u4e00' <= c <= '\u9fff'])
            directors.append(director_cn if director_cn else '')
        else:
            directors.append('')
        
        # 提取主演
        if '主演:' in info_str:
            cast_part = info_str.split('主演:')[1].split('19')[0].split('20')[0].strip()
            # 只保留中文名字
            cast_cn = ''.join([c for c in cast_part if '\u4e00' <= c <= '\u9fff' or c == ' '])
            casts.append(cast_cn.strip() if cast_cn.strip() else '')
        else:
            casts.append('')
        
        # 提取年份（查找4位数字）
        import re
        year_match = re.search(r'(\d{4})', info_str)
        years.append(year_match.group(1) if year_match else '')
        
        # 提取地区和类型（最后两部分）
        parts = info_str.split('/')
        if len(parts) >= 3:
            region = parts[-2].strip()
            genre = parts[-1].strip()
            # 只保留中文
            region_cn = ''.join([c for c in region if '\u4e00' <= c <= '\u9fff' or c == ' '])
            genre_cn = ''.join([c for c in genre if '\u4e00' <= c <= '\u9fff' or c == ' '])
            regions.append(region_cn.strip())
            genres.append(genre_cn.strip())
        else:
            regions.append('')
            genres.append('')
    
    df_processed['Director'] = directors
    df_processed['Cast'] = casts
    df_processed['Year'] = years
    df_processed['Region'] = regions
    df_processed['Genre'] = genres
    
    # 创建特征字符串：将类型、导演、主演拼接
    df_processed['Features'] = df_processed.apply(
        lambda row: f"{row['Genre']} {row['Director']} {row['Cast']} {row['Region']}",
        axis=1
    )
    
    print("数据预处理完成")
    print(f"示例特征字符串: {df_processed['Features'].iloc[0][:100]}...")
    
    return df_processed


def build_recommendation_model(df_processed):
    """
    构建推荐模型
    
    参数:
        df_processed: 处理后的DataFrame
    
    返回:
        tfidf_matrix: TF-IDF矩阵
        cosine_sim: 余弦相似度矩阵
        tfidf_vectorizer: TF-IDF向量化器
    """
    # 获取特征列
    features = df_processed['Features'].fillna('')
    
    # 使用TF-IDF向量化
    tfidf_vectorizer = TfidfVectorizer(
        stop_words=None,  # 不使用停用词过滤，保留所有词汇
        max_features=5000,  # 最大特征数
        ngram_range=(1, 2)  # 使用unigram和bigram
    )
    
    tfidf_matrix = tfidf_vectorizer.fit_transform(features)
    
    print(f"TF-IDF矩阵形状: {tfidf_matrix.shape}")
    print(f"特征词汇数量: {len(tfidf_vectorizer.get_feature_names_out())}")
    
    # 计算余弦相似度
    cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)
    
    print(f"余弦相似度矩阵形状: {cosine_sim.shape}")
    
    return tfidf_matrix, cosine_sim, tfidf_vectorizer


def get_recommendations(title, df_processed, cosine_sim, top_n=5):
    """
    根据电影标题获取推荐电影
    
    参数:
        title: 电影标题
        df_processed: 处理后的DataFrame
        cosine_sim: 余弦相似度矩阵
        top_n: 返回的推荐数量，默认5
    
    返回:
        推荐电影的DataFrame
    """
    # 查找电影索引
    idx = df_processed[df_processed['title'] == title].index
    
    if len(idx) == 0:
        print(f"错误: 找不到电影 '{title}'")
        return None
    
    idx = idx[0]
    
    # 获取该电影与其他所有电影的相似度
    sim_scores = list(enumerate(cosine_sim[idx]))
    
    # 按相似度降序排序
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    
    # 获取前top_n+1个（排除自身）
    sim_scores = sim_scores[1:top_n+1]
    
    # 获取电影索引
    movie_indices = [i[0] for i in sim_scores]
    
    # 返回推荐电影
    recommendations = df_processed.iloc[movie_indices][[
        'rank', 'title', 'year', 'region', 'genre', 'rating', 
        'Director', 'Cast', 'plot_summary'
    ]].copy()
    
    # 添加相似度分数
    recommendations['similarity_score'] = [i[1] for i in sim_scores]
    
    return recommendations


def display_recommendations(title, recommendations):
    """
    显示推荐结果
    
    参数:
        title: 原始电影标题
        recommendations: 推荐电影DataFrame
    """
    if recommendations is None or len(recommendations) == 0:
        print("没有推荐结果")
        return
    
    print("\n" + "="*80)
    print(f"🎬 基于 '{title}' 的推荐电影")
    print("="*80)
    
    for idx, (_, movie) in enumerate(recommendations.iterrows(), 1):
        print(f"\n{idx}. 《{movie['title']}》")
        print(f"   排名: #{int(movie['rank'])} | 年份: {movie['year']} | 地区: {movie['region']}")
        print(f"   类型: {movie['genre']}")
        print(f"   评分: ⭐ {movie['rating']}")
        print(f"   导演: {movie['Director'][:30] if len(movie['Director']) > 30 else movie['Director']}")
        print(f"   主演: {movie['Cast'][:50] if len(movie['Cast']) > 50 else movie['Cast']}")
        print(f"   相似度: {movie['similarity_score']:.4f}")
        if pd.notna(movie['plot_summary']) and movie['plot_summary'] != '未知':
            summary = movie['plot_summary'][:60]
            print(f"   简介: {summary}...")


def recommend_by_index(movie_rank, df_processed, cosine_sim, top_n=5):
    """
    根据电影排名获取推荐
    
    参数:
        movie_rank: 电影排名（1-250）
        df_processed: 处理后的DataFrame
        cosine_sim: 余弦相似度矩阵
        top_n: 返回的推荐数量
    
    返回:
        推荐电影的DataFrame
    """
    # 查找电影
    movie_data = df_processed[df_processed['rank'] == movie_rank]
    
    if len(movie_data) == 0:
        print(f"错误: 找不到排名为 {movie_rank} 的电影")
        return None
    
    title = movie_data.iloc[0]['title']
    return get_recommendations(title, df_processed, cosine_sim, top_n)


def main():
    """主函数"""
    print("="*80)
    print("🎬 基于内容的电影推荐系统")
    print("="*80)
    
    # 1. 加载数据
    print("\n【步骤1】加载电影数据...")
    df = load_movie_data()
    if df is None:
        return
    
    # 2. 预处理数据
    print("\n【步骤2】预处理数据...")
    df_processed = preprocess_data(df)
    
    # 3. 构建推荐模型
    print("\n【步骤3】构建推荐模型...")
    tfidf_matrix, cosine_sim, tfidf_vectorizer = build_recommendation_model(df_processed)
    
    # 4. 测试推荐功能
    print("\n【步骤4】测试推荐功能...")
    
    # 测试用例1: 肖申克的救赎
    print("\n" + "-"*80)
    test_title = "肖申克的救赎"
    print(f"测试电影: {test_title}")
    recommendations = get_recommendations(test_title, df_processed, cosine_sim, top_n=5)
    display_recommendations(test_title, recommendations)
    
    # 测试用例2: 霸王别姬
    print("\n" + "-"*80)
    test_title = "霸王别姬"
    print(f"测试电影: {test_title}")
    recommendations = get_recommendations(test_title, df_processed, cosine_sim, top_n=5)
    display_recommendations(test_title, recommendations)
    
    # 测试用例3: 千与千寻
    print("\n" + "-"*80)
    test_title = "千与千寻"
    print(f"测试电影: {test_title}")
    recommendations = get_recommendations(test_title, df_processed, cosine_sim, top_n=5)
    display_recommendations(test_title, recommendations)
    
    # 5. 交互式推荐
    print("\n" + "="*80)
    print("💡 提示: 输入电影名称获取推荐，输入 'quit' 退出")
    print("="*80)
    
    while True:
        user_input = input("\n请输入电影名称: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("感谢使用！再见！")
            break
        
        if not user_input:
            continue
        
        # 尝试匹配电影
        matched_movies = df_processed[df_processed['title'].str.contains(user_input, na=False)]
        
        if len(matched_movies) == 0:
            print(f"❌ 未找到包含 '{user_input}' 的电影")
            # 提供相似建议
            suggestions = df_processed['title'][df_processed['title'].str.contains(
                user_input[0] if user_input else '', na=False
            )].head(5)
            if len(suggestions) > 0:
                print("您可能想找:")
                for _, title in suggestions.items():
                    print(f"  - {title}")
            continue
        
        if len(matched_movies) == 1:
            title = matched_movies.iloc[0]['title']
            recommendations = get_recommendations(title, df_processed, cosine_sim, top_n=5)
            display_recommendations(title, recommendations)
        else:
            print(f"找到 {len(matched_movies)} 部相关电影，请选择:")
            for idx, (_, movie) in enumerate(matched_movies.head(10).iterrows(), 1):
                print(f"  {idx}. {movie['title']} (排名#{int(movie['rank'])})")
            
            choice = input("请输入序号（直接回车选择第一个）: ").strip()
            if choice.isdigit() and 1 <= int(choice) <= len(matched_movies):
                title = matched_movies.iloc[int(choice)-1]['title']
            else:
                title = matched_movies.iloc[0]['title']
            
            recommendations = get_recommendations(title, df_processed, cosine_sim, top_n=5)
            display_recommendations(title, recommendations)


if __name__ == '__main__':
    main()
