# -*- coding: utf-8 -*-
"""
电影数据处理脚本
功能：
1. 读取CSV，处理缺失值
2. 使用SnowNLP计算剧情简介情感得分
3. 使用Jieba+TF-IDF提取关键词
"""

import pandas as pd
import jieba
import jieba.analyse
from snownlp import SnowNLP
import os

# ========== 配置 ==========
INPUT_CSV = r"d:\基础编程期末作业\douban_drama_final.csv"
OUTPUT_CSV = r"d:\基础编程期末作业\douban_drama_processed.csv"


def fill_missing_values(df):
    """
    处理缺失值：
    - 导演(director_cast)和主演(actors)用'未知'填充
    - 评分(rating)用0填充
    """
    # 用'未知'填充导演和主演
    if 'director_cast' in df.columns:
        df['director_cast'] = df['director_cast'].fillna('未知')
    if 'actors' in df.columns:
        df['actors'] = df['actors'].fillna('未知')
    
    # 用0填充评分
    if 'rating' in df.columns:
        df['rating'] = df['rating'].fillna(0)
    
    # 其他文本列也用'未知'填充
    text_cols = ['title', 'region', 'regions', 'genre', 'summary']
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].fillna('未知')
    
    # 数值列用0填充
    num_cols = ['vote_count', 'year']
    for col in num_cols:
        if col in df.columns:
            df[col] = df[col].fillna(0)
    
    return df


def calculate_sentiment(text):
    """
    使用SnowNLP计算情感得分
    - 文本为空返回0
    - 文本少于10字返回0
    - 否则返回SnowNLP情感得分(0-1)
    """
    if not text or pd.isna(text):
        return 0
    
    text = str(text).strip()
    if len(text) < 10:
        return 0
    
    try:
        s = SnowNLP(text)
        return round(s.sentiments, 4)
    except Exception as e:
        print(f"情感分析出错: {e}, 文本: {text[:50]}...")
        return 0


def extract_keywords_tfidf(text, top_k=20):
    """
    使用Jieba+TF-IDF提取关键词
    - 文本为空返回空字符串
    - 返回前top_k个关键词，用逗号分隔
    """
    if not text or pd.isna(text):
        return ""
    
    text = str(text).strip()
    if len(text) < 10:
        return ""
    
    try:
        # 使用jieba的TF-IDF提取关键词
        keywords = jieba.analyse.extract_tags(
            text, 
            topK=top_k, 
            withWeight=False,
            allowPOS=('n', 'nr', 'ns', 'nt', 'nw', 'nz', 'v', 'vd', 'vn', 'a', 'ad', 'an', 'd')
        )
        return ", ".join(keywords)
    except Exception as e:
        print(f"关键词提取出错: {e}, 文本: {text[:50]}...")
        return ""


def process_movie_data():
    """主处理函数"""
    print("=" * 60)
    print("电影数据处理脚本")
    print("=" * 60)
    
    # 1. 读取CSV
    print(f"\n[1/5] 读取CSV文件: {INPUT_CSV}")
    if not os.path.exists(INPUT_CSV):
        print(f"错误: 文件不存在: {INPUT_CSV}")
        return
    
    df = pd.read_csv(INPUT_CSV)
    print(f"  读取成功: {len(df)} 行, {len(df.columns)} 列")
    print(f"  列名: {list(df.columns)}")
    
    # 2. 处理缺失值
    print(f"\n[2/5] 处理缺失值...")
    missing_before = df.isnull().sum().sum()
    df = fill_missing_values(df)
    missing_after = df.isnull().sum().sum()
    print(f"  缺失值: {missing_before} -> {missing_after}")
    
    # 3. 计算情感得分
    print(f"\n[3/5] 计算剧情简介情感得分...")
    if 'summary' in df.columns:
        # 使用apply应用情感分析函数
        df['Sentiment-score'] = df['summary'].apply(calculate_sentiment)
        print(f"  已生成 'Sentiment-score' 列")
        print(f"  情感得分统计:")
        print(f"    均值: {df['Sentiment-score'].mean():.4f}")
        print(f"    最小: {df['Sentiment-score'].min():.4f}")
        print(f"    最大: {df['Sentiment-score'].max():.4f}")
    else:
        print("  警告: 未找到 'summary' 列，跳过情感分析")
    
    # 4. 提取关键词
    print(f"\n[4/5] 提取关键词(TF-IDF)...")
    if 'summary' in df.columns:
        df['Keywords'] = df['summary'].apply(lambda x: extract_keywords_tfidf(x, top_k=20))
        print(f"  已生成 'Keywords' 列")
        # 显示第一个非空的关键词示例
        sample_keywords = df[df['Keywords'] != '']['Keywords'].iloc[0] if len(df[df['Keywords'] != '']) > 0 else "无"
        print(f"  示例关键词: {sample_keywords[:100]}...")
    else:
        print("  警告: 未找到 'summary' 列，跳过关键词提取")
    
    # 5. 保存结果
    print(f"\n[5/5] 保存处理后的数据...")
    df.to_csv(OUTPUT_CSV, index=False, encoding='utf-8-sig')
    print(f"  已保存: {OUTPUT_CSV}")
    print(f"  总行数: {len(df)}")
    print(f"  总列数: {len(df.columns)}")
    print(f"\n新列说明:")
    print(f"  - Sentiment-score: 剧情简介情感得分(0-1，越接近1越正面)")
    print(f"  - Keywords: 剧情简介TF-IDF前20关键词")
    
    return df


def demo_functions():
    """演示各个函数的使用"""
    print("\n" + "=" * 60)
    print("函数演示")
    print("=" * 60)
    
    # 演示情感分析
    test_texts = [
        "",  # 空文本
        "很短",  # 少于10字
        "这是一部非常感人的电影，讲述了一个关于爱与牺牲的动人故事，让观众深受感动。",
        "这部电影太糟糕了，情节混乱，演员表演生硬，完全浪费了我的时间。",
    ]
    
    print("\n[情感分析演示]")
    for text in test_texts:
        score = calculate_sentiment(text)
        print(f"  文本: '{text[:30]}...' -> 得分: {score}")
    
    # 演示关键词提取
    test_summary = "《肖申克的救赎》讲述了银行家安迪被冤枉杀害妻子及其情人，入狱后在肖申克监狱中度过近20年，最终通过智慧和毅力成功越狱的故事。"
    print(f"\n[关键词提取演示]")
    print(f"  原文: {test_summary[:50]}...")
    keywords = extract_keywords_tfidf(test_summary, top_k=10)
    print(f"  关键词: {keywords}")


if __name__ == "__main__":
    # 先演示函数
    demo_functions()
    
    # 然后处理实际数据
    print("\n")
    df_processed = process_movie_data()
    
    print("\n" + "=" * 60)
    print("处理完成！")
    print("=" * 60)
