"""
电影剧情简介情感分析脚本
功能：使用SnowNLP计算电影剧情的情感得分
"""

import pandas as pd
from snownlp import SnowNLP
import os


def calculate_sentiment_score(text):
    """
    计算文本的情感得分
    
    参数:
        text: 电影剧情简介字符串
    
    返回:
        情感得分 (0-1之间)，0表示负面，1表示正面
        - 如果文本为空或None，返回0
        - 如果文本过短（少于10字），返回0
    """
    # 检查文本是否为空或None
    if not text or pd.isna(text):
        return 0
    
    # 转换为字符串并去除首尾空格
    text = str(text).strip()
    
    # 检查文本长度（中文字符）
    if len(text) < 10:
        return 0
    
    try:
        # 使用SnowNLP计算情感得分
        s = SnowNLP(text)
        sentiment_score = s.sentiments
        
        # SnowNLP的sentiments返回0-1之间的值
        # 接近1表示正面情感，接近0表示负面情感
        return round(sentiment_score, 4)
    except Exception as e:
        print(f"情感分析出错: {e}")
        return 0


def analyze_movie_sentiments(input_file, output_file):
    """
    对电影数据进行情感分析
    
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
    
    print("\n=== 开始情感分析 ===")
    print("这可能需要一些时间，请耐心等待...\n")
    
    # 应用情感分析函数到plot_summary列
    df['Sentiment-score'] = df['plot_summary'].apply(calculate_sentiment_score)
    
    # 显示情感分析结果统计
    print("=== 情感分析结果统计 ===")
    print(f"总记录数: {len(df)}")
    print(f"平均情感得分: {df['Sentiment-score'].mean():.4f}")
    print(f"最高情感得分: {df['Sentiment-score'].max():.4f}")
    print(f"最低情感得分: {df['Sentiment-score'].min():.4f}")
    print(f"情感得分中位数: {df['Sentiment-score'].median():.4f}")
    
    # 统计不同情感区间的电影数量
    positive_count = len(df[df['Sentiment-score'] >= 0.6])  # 正面情感
    neutral_count = len(df[(df['Sentiment-score'] >= 0.4) & (df['Sentiment-score'] < 0.6)])  # 中性情感
    negative_count = len(df[df['Sentiment-score'] < 0.4])  # 负面情感
    zero_count = len(df[df['Sentiment-score'] == 0])  # 无效文本
    
    print(f"\n情感分布:")
    print(f"  正面情感 (>=0.6): {positive_count} 部 ({positive_count/len(df)*100:.1f}%)")
    print(f"  中性情感 (0.4-0.6): {neutral_count} 部 ({neutral_count/len(df)*100:.1f}%)")
    print(f"  负面情感 (<0.4): {negative_count} 部 ({negative_count/len(df)*100:.1f}%)")
    print(f"  无效文本 (=0): {zero_count} 部 ({zero_count/len(df)*100:.1f}%)")
    
    # 显示情感得分最高的前5部电影
    print("\n=== 情感得分最高的前5部电影 ===")
    top_positive = df.nlargest(5, 'Sentiment-score')[['rank', 'title', 'Sentiment-score', 'plot_summary']]
    for _, row in top_positive.iterrows():
        print(f"排名{int(row['rank'])}: {row['title']} - 得分: {row['Sentiment-score']:.4f}")
        print(f"  简介: {row['plot_summary'][:50]}...")
    
    # 显示情感得分最低的前5部电影（排除得分为0的）
    print("\n=== 情感得分最低的前5部电影 ===")
    valid_negative = df[df['Sentiment-score'] > 0].nsmallest(5, 'Sentiment-score')
    if len(valid_negative) > 0:
        for _, row in valid_negative.iterrows():
            print(f"排名{int(row['rank'])}: {row['title']} - 得分: {row['Sentiment-score']:.4f}")
            print(f"  简介: {row['plot_summary'][:50]}...")
    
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
    columns_to_show = ['rank', 'title', 'rating', 'Sentiment-score', 'plot_summary']
    available_columns = [col for col in columns_to_show if col in df.columns]
    print(df[available_columns].head())
    
    return df


def main():
    """主函数"""
    # 设置文件路径
    input_file = 'end/douban_top250_processed.csv'
    output_file = 'end/douban_top250_with_sentiment.csv'
    
    # 检查输入文件是否存在
    if not os.path.exists(input_file):
        print(f"错误: 找不到输入文件 '{input_file}'")
        print("请确保文件存在，或修改脚本中的文件路径")
        return
    
    # 执行情感分析
    df = analyze_movie_sentiments(input_file, output_file)
    
    if df is not None:
        print("\n" + "="*50)
        print("情感分析完成！")
        print(f"输入文件: {input_file}")
        print(f"输出文件: {output_file}")
        print("="*50)


if __name__ == '__main__':
    main()
