"""
电影剧情简介关键词提取脚本
功能：使用Jieba进行中文分词，使用TF-IDF算法提取关键词
"""

import pandas as pd
import jieba
import jieba.analyse
import os


# 设置jieba日志级别为ERROR，减少输出
jieba.setLogLevel(jieba.logging.ERROR)


def extract_keywords(text, topK=20):
    """
    对文本进行分词并使用TF-IDF算法提取关键词
    
    参数:
        text: 电影剧情简介字符串
        topK: 提取的关键词数量，默认20个
    
    返回:
        关键词列表，用逗号分隔的字符串
        - 如果文本为空或None，返回空字符串
        - 如果文本过短，返回空字符串
    """
    # 检查文本是否为空或None
    if not text or pd.isna(text):
        return ''
    
    # 转换为字符串并去除首尾空格
    text = str(text).strip()
    
    # 检查文本长度（中文字符）
    if len(text) < 10:
        return ''
    
    try:
        # 使用jieba的TF-IDF算法提取关键词
        # jieba.analyse.extract_tags 默认使用TF-IDF算法
        keywords = jieba.analyse.extract_tags(
            text, 
            topK=topK,           # 提取前20个关键词
            withWeight=False,    # 不返回权重值
            allowPOS=('n', 'nr', 'ns', 'nt', 'v', 'a')  # 只保留名词、人名、地名、机构名、动词、形容词
        )
        
        # 将关键词列表转换为逗号分隔的字符串
        return ','.join(keywords)
    except Exception as e:
        print(f"关键词提取出错: {e}")
        return ''


def extract_keywords_with_weights(text, topK=20):
    """
    对文本进行分词并使用TF-IDF算法提取关键词（带权重）
    
    参数:
        text: 电影剧情简介字符串
        topK: 提取的关键词数量，默认20个
    
    返回:
        关键词和权重的字典列表
    """
    # 检查文本是否为空或None
    if not text or pd.isna(text):
        return []
    
    # 转换为字符串并去除首尾空格
    text = str(text).strip()
    
    # 检查文本长度
    if len(text) < 10:
        return []
    
    try:
        # 使用TF-IDF算法提取关键词，返回权重
        keywords = jieba.analyse.extract_tags(
            text, 
            topK=topK,
            withWeight=True,     # 返回权重值
            allowPOS=('n', 'nr', 'ns', 'nt', 'v', 'a')
        )
        
        # 返回关键词和权重的列表
        return [(word, weight) for word, weight in keywords]
    except Exception as e:
        print(f"关键词提取出错: {e}")
        return []


def process_movie_keywords(input_file, output_file):
    """
    对电影数据进行关键词提取
    
    参数:
        input_file: 输入CSV文件路径
        output_file: 输出CSV文件路径
    """
    print(f"正在读取文件: {input_file}")
    
    # 读取CSV文件
    try:
        df = pd.read_csv(input_file, encoding='utf-8')
        print(f"成功读取数据，共 {len(df)} 条记录")
    except Exception as e:
        print(f"读取文件失败: {e}")
        return None
    
    # 检查是否存在plot_summary列
    if 'plot_summary' not in df.columns:
        print("错误: 找不到 'plot_summary' 列")
        return None
    
    print("\n=== 开始关键词提取 ===")
    print("这可能需要一些时间，请耐心等待...\n")
    
    # 应用关键词提取函数到plot_summary列
    df['Keywords'] = df['plot_summary'].apply(lambda x: extract_keywords(x, topK=20))
    
    # 统计信息
    valid_count = len(df[df['Keywords'] != ''])
    empty_count = len(df[df['Keywords'] == ''])
    
    print("=== 关键词提取结果统计 ===")
    print(f"总记录数: {len(df)}")
    print(f"成功提取关键词: {valid_count} 部")
    print(f"未提取到关键词: {empty_count} 部")
    
    # 显示部分电影的关键词示例
    print("\n=== 关键词提取示例（前10部电影）===")
    sample_movies = df[['rank', 'title', 'plot_summary', 'Keywords']].head(10)
    for _, row in sample_movies.iterrows():
        print(f"\n排名{int(row['rank'])}: {row['title']}")
        print(f"  简介: {row['plot_summary'][:60]}...")
        print(f"  关键词: {row['Keywords']}")
    
    # 统计最常见的关键词
    print("\n=== 最常见关键词TOP 20 ===")
    all_keywords = []
    for keywords_str in df['Keywords']:
        if keywords_str:
            all_keywords.extend(keywords_str.split(','))
    
    # 统计词频
    from collections import Counter
    keyword_counter = Counter(all_keywords)
    top_20_keywords = keyword_counter.most_common(20)
    
    for i, (keyword, count) in enumerate(top_20_keywords, 1):
        print(f"{i:2d}. {keyword:10s} - 出现 {count:3d} 次")
    
    # 保存处理后的数据
    print(f"\n正在保存处理后的数据到: {output_file}")
    try:
        df.to_csv(output_file, index=False, encoding='utf-8-sig')
        print("✓ 数据保存成功！")
    except Exception as e:
        print(f"✗ 保存文件失败: {e}")
        return None
    
    # 显示包含新列的数据预览
    print("\n=== 处理后的数据预览（前5条）===")
    columns_to_show = ['rank', 'title', 'Keywords', 'plot_summary']
    available_columns = [col for col in columns_to_show if col in df.columns]
    print(df[available_columns].head())
    
    return df


def analyze_single_movie(text, title=""):
    """
    分析单个电影的关键词（用于测试）
    
    参数:
        text: 电影剧情简介
        title: 电影标题
    """
    if title:
        print(f"\n{'='*60}")
        print(f"电影: {title}")
        print(f"{'='*60}")
    
    print(f"原文: {text}\n")
    
    # 方法1: 简单分词
    words = jieba.cut(text)
    print(f"分词结果: {' / '.join(words)}\n")
    
    # 方法2: TF-IDF提取关键词（不带权重）
    keywords = extract_keywords(text, topK=20)
    print(f"关键词 (TF-IDF): {keywords}\n")
    
    # 方法3: TF-IDF提取关键词（带权重）
    keywords_with_weight = extract_keywords_with_weights(text, topK=10)
    print("关键词及权重 (TF-IDF):")
    for word, weight in keywords_with_weight:
        print(f"  {word:10s} - 权重: {weight:.4f}")


def main():
    """主函数"""
    # 设置文件路径
    input_file = 'end/douban_top250_with_sentiment.csv'
    output_file = 'end/douban_top250_with_keywords.csv'
    
    # 检查输入文件是否存在
    if not os.path.exists(input_file):
        print(f"错误: 找不到输入文件 '{input_file}'")
        print("请确保文件存在，或修改脚本中的文件路径")
        return
    
    # 执行关键词提取
    df = process_movie_keywords(input_file, output_file)
    
    if df is not None:
        print("\n" + "="*50)
        print("关键词提取完成！")
        print(f"输入文件: {input_file}")
        print(f"输出文件: {output_file}")
        print("="*50)
        
        # 询问是否进行测试演示
        test = input("\n是否要查看单部电影的分词演示？(y/n): ").strip().lower()
        if test == 'y':
            # 选择一部电影进行测试
            sample_text = "一位父亲在集中营中用游戏的方式保护儿子纯真的心灵。"
            analyze_single_movie(sample_text, "美丽人生")


if __name__ == '__main__':
    main()
