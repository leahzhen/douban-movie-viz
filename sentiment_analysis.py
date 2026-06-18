import csv
import os
from snownlp import SnowNLP


def analyze_sentiment(text):
    """
    使用SnowNLP分析文本情感得分
    :param text: 待分析的文本
    :return: 情感得分（0-1之间），越接近1表示越积极
    """
    if not text or not text.strip():
        return 0.5  # 空文本返回中性值
    
    try:
        s = SnowNLP(text)
        return round(s.sentiments, 4)  # 保留4位小数
    except Exception as e:
        print(f"  ⚠ 情感分析失败: {e}")
        return 0.5


def split_comments(comment_string):
    """
    将合并的评论字符串拆分为单独的评论列表
    格式：用户名(评分星): 评论内容 | 用户名(评分星): 评论内容
    """
    if not comment_string or comment_string.strip() == '':
        return []
    
    # 按 " | " 分割多条评论
    comments = comment_string.split(' | ')
    return [c.strip() for c in comments if c.strip()]


def extract_comment_text(comment):
    """
    从评论字符串中提取纯文本内容（去除用户名和评分）
    格式：用户名(评分星): 评论内容
    """
    if ':' in comment:
        # 找到第一个冒号后的内容
        parts = comment.split(':', 1)
        if len(parts) > 1:
            return parts[1].strip()
    return comment


def main():
    """主函数"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    input_csv = os.path.join(current_dir, 'douban_top250_with_comments.csv')
    output_csv = os.path.join(current_dir, 'douban_top250_with_sentiment.csv')
    
    print("=" * 70)
    print("豆瓣电影评论情感分析")
    print("=" * 70)
    print("功能：")
    print("  1. 读取包含评论的CSV文件")
    print("  2. 对每条评论进行情感分析（SnowNLP）")
    print("  3. 计算每部电影的平均情感得分")
    print("  4. 保存结果到新的CSV文件")
    print("=" * 70)
    
    # 检查输入文件是否存在
    if not os.path.exists(input_csv):
        print(f"✗ 错误：找不到文件 {input_csv}")
        return
    
    # 读取CSV文件
    print("\n正在读取CSV文件...")
    movies = []
    with open(input_csv, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        for row in reader:
            movies.append(row)
    
    print(f"✓ 成功读取 {len(movies)} 部电影")
    
    # 对每部电影进行情感分析
    print("\n开始情感分析...")
    print("-" * 70)
    
    total_comments = 0
    processed_movies = 0
    
    for idx, movie in enumerate(movies, 1):
        comment_string = movie.get('comments', '')
        
        # 拆分评论
        comments = split_comments(comment_string)
        
        if not comments:
            movie['sentiment_score'] = ''
            movie['avg_sentiment'] = ''
            movie['comment_count_analyzed'] = '0'
            continue
        
        # 对每条评论进行情感分析
        sentiment_scores = []
        for comment in comments:
            # 提取纯文本内容
            comment_text = extract_comment_text(comment)
            
            # 情感分析
            score = analyze_sentiment(comment_text)
            sentiment_scores.append(score)
            total_comments += 1
        
        # 计算平均情感得分
        if sentiment_scores:
            avg_sentiment = round(sum(sentiment_scores) / len(sentiment_scores), 4)
            movie['avg_sentiment'] = str(avg_sentiment)
            movie['comment_count_analyzed'] = str(len(sentiment_scores))
            
            # 将所有情感得分用逗号分隔保存
            movie['sentiment_score'] = ','.join([str(s) for s in sentiment_scores])
        else:
            movie['avg_sentiment'] = ''
            movie['sentiment_score'] = ''
            movie['comment_count_analyzed'] = '0'
        
        processed_movies += 1
        
        # 每20部电影显示进度
        if idx % 20 == 0:
            print(f"[{idx}/{len(movies)}] 已处理 {processed_movies} 部电影，共分析 {total_comments} 条评论")
    
    print("-" * 70)
    print(f"✓ 完成！共处理 {processed_movies} 部电影")
    print(f"✓ 共分析 {total_comments} 条评论")
    
    # 添加新字段到fieldnames
    new_fieldnames = list(fieldnames) + ['sentiment_score', 'avg_sentiment', 'comment_count_analyzed']
    
    # 保存到新的CSV文件
    print(f"\n正在保存结果到: {output_csv}")
    with open(output_csv, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=new_fieldnames)
        writer.writeheader()
        writer.writerows(movies)
    
    print(f"✓ 数据已成功保存！")
    
    # 统计信息
    print("\n" + "=" * 70)
    print("情感分析统计")
    print("=" * 70)
    
    # 计算整体统计
    all_avg_scores = []
    for movie in movies:
        avg = movie.get('avg_sentiment', '')
        if avg and avg != '':
            try:
                all_avg_scores.append(float(avg))
            except:
                pass
    
    if all_avg_scores:
        print(f"总电影数（有评论）: {len(all_avg_scores)}")
        print(f"平均情感得分: {round(sum(all_avg_scores) / len(all_avg_scores), 4)}")
        print(f"最高平均情感得分: {round(max(all_avg_scores), 4)}")
        print(f"最低平均情感得分: {round(min(all_avg_scores), 4)}")
        
        # 情感分布
        positive = sum(1 for s in all_avg_scores if s >= 0.6)
        neutral = sum(1 for s in all_avg_scores if 0.4 <= s < 0.6)
        negative = sum(1 for s in all_avg_scores if s < 0.4)
        
        print(f"\n情感分布:")
        print(f"  积极 (>=0.6): {positive} 部 ({round(positive/len(all_avg_scores)*100, 2)}%)")
        print(f"  中性 (0.4-0.6): {neutral} 部 ({round(neutral/len(all_avg_scores)*100, 2)}%)")
        print(f"  消极 (<0.4): {negative} 部 ({round(negative/len(all_avg_scores)*100, 2)}%)")
    
    print("=" * 70)


if __name__ == '__main__':
    main()
