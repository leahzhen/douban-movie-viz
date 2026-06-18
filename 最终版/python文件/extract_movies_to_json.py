"""
从豆瓣电影_搜索增强版.html中提取电影数据并生成JSON文件
"""

import json
from bs4 import BeautifulSoup
import re


def clean_year(year_str):
    """清理年份字段，提取纯数字年份"""
    if not year_str:
        return ""
    
    # 提取第一个4位数字作为年份
    match = re.search(r'(\d{4})', year_str)
    if match:
        return match.group(1)
    
    return year_str.strip()


def clean_region(region_str):
    """清理地区字段"""
    if not region_str:
        return ""
    return region_str.strip()


def clean_genre(genre_str):
    """清理类型字段"""
    if not genre_str:
        return ""
    return genre_str.strip()


def extract_movies_from_html(html_file):
    """
    从HTML文件中提取所有电影数据
    
    Args:
        html_file: HTML文件路径
        
    Returns:
        list: 电影数据列表
    """
    print("=" * 70)
    print("开始从HTML文件提取电影数据...")
    print("=" * 70)
    
    # 读取HTML文件
    print(f"\n正在读取文件: {html_file}")
    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    print(f"✓ 文件读取成功，大小: {len(html_content)} 字节")
    
    # 解析HTML
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # 查找所有movie-item元素
    movie_items = soup.find_all('div', class_='movie-item')
    print(f"✓ 找到 {len(movie_items)} 个电影项")
    
    movies = []
    need_review = []  # 需要人工核对的电影
    
    for idx, item in enumerate(movie_items, 1):
        try:
            # 从data属性中提取基本信息
            title = item.get('data-title', '').strip()
            director_cast = item.get('data-director', '').strip()
            genre = item.get('data-genre', '').strip()
            year_raw = item.get('data-year', '').strip()
            region = item.get('data-region', '').strip()
            
            # 从HTML结构中提取排名、评分和情感分数
            rank_elem = item.find('div', class_='movie-rank')
            rank = int(rank_elem.get_text().strip()) if rank_elem else idx
            
            rating_elem = item.find('span', class_='movie-rating')
            rating = 0.0
            if rating_elem:
                rating_text = rating_elem.get_text().strip()
                # 提取数字部分
                rating_match = re.search(r'([\d.]+)', rating_text)
                if rating_match:
                    rating = float(rating_match.group(1))
            
            sentiment_elem = item.find('span', class_='movie-sentiment')
            sentiment = 0.0
            if sentiment_elem:
                sentiment_text = sentiment_elem.get_text().strip()
                # 提取数字部分
                sentiment_match = re.search(r'([\d.]+)', sentiment_text)
                if sentiment_match:
                    sentiment = float(sentiment_match.group(1))
            
            # 清理数据
            year = clean_year(year_raw)
            region = clean_region(region)
            genre = clean_genre(genre)
            
            # 检查是否有异常数据
            needs_check = False
            check_reasons = []
            
            # 检查年份是否异常（包含非数字字符）
            if year_raw and year != year_raw:
                needs_check = True
                check_reasons.append(f"年份原始值: '{year_raw}' -> 清理后: '{year}'")
            
            # 特殊标记已知的错乱电影
            problematic_titles = ['大闹天宫', '天书奇谭', '高山下的花环']
            if title in problematic_titles:
                needs_check = True
                check_reasons.append("已知数据错乱电影，需人工核对")
            
            movie_data = {
                "rank": rank,
                "title": title,
                "year": year,
                "region": region,
                "genre": genre,
                "rating": rating,
                "sentiment": sentiment,
                "director_cast": director_cast
            }
            
            if needs_check:
                movie_data["_needs_review"] = True
                movie_data["_review_reasons"] = check_reasons
                need_review.append({
                    "rank": rank,
                    "title": title,
                    "reasons": check_reasons
                })
            
            movies.append(movie_data)
            
            # 显示进度
            if idx % 50 == 0:
                print(f"  已处理: {idx}/{len(movie_items)}")
                
        except Exception as e:
            print(f"  ✗ 处理第 {idx} 个电影时出错: {e}")
            continue
    
    print(f"\n✓ 数据处理完成!")
    print(f"  总计: {len(movies)} 部电影")
    print(f"  需要人工核对: {len(need_review)} 部")
    
    if need_review:
        print("\n需要人工核对的电影:")
        print("-" * 70)
        for movie in need_review:
            print(f"  #{movie['rank']} {movie['title']}")
            for reason in movie['reasons']:
                print(f"    - {reason}")
    
    return movies


def save_to_json(movies, output_file='movies.json'):
    """
    保存电影数据为JSON文件
    
    Args:
        movies: 电影数据列表
        output_file: 输出文件路径
    """
    print(f"\n{'=' * 70}")
    print("保存JSON文件...")
    print("=" * 70)
    
    # 移除内部标记字段（可选，保留以便后续处理）
    # clean_movies = []
    # for movie in movies:
    #     clean_movie = {k: v for k, v in movie.items() if not k.startswith('_')}
    #     clean_movies.append(clean_movie)
    
    # 保存完整的JSON（包含标记字段）
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(movies, f, ensure_ascii=False, indent=2)
    
    print(f"✓ JSON文件已保存: {output_file}")
    print(f"  文件大小: {len(json.dumps(movies, ensure_ascii=False, indent=2))} 字节")
    
    # 统计信息
    print(f"\n数据统计:")
    print(f"  总电影数: {len(movies)}")
    
    # 评分分布
    ratings = [m['rating'] for m in movies if m['rating'] > 0]
    if ratings:
        print(f"  平均评分: {sum(ratings)/len(ratings):.2f}")
        print(f"  最高评分: {max(ratings):.1f}")
        print(f"  最低评分: {min(ratings):.1f}")
    
    # 情感分数分布
    sentiments = [m['sentiment'] for m in movies if m['sentiment'] > 0]
    if sentiments:
        print(f"  平均情感分: {sum(sentiments)/len(sentiments):.2f}")
    
    # 需要核对的电影数量
    need_review_count = sum(1 for m in movies if m.get('_needs_review'))
    print(f"  需要人工核对: {need_review_count} 部")


def main():
    """主函数"""
    input_file = '豆瓣电影_搜索增强版.html'
    output_file = 'movies.json'
    
    try:
        # 提取电影数据
        movies = extract_movies_from_html(input_file)
        
        if not movies:
            print("\n❌ 未提取到任何电影数据")
            return
        
        # 保存到JSON
        save_to_json(movies, output_file)
        
        print(f"\n🎉 任务完成！")
        print(f"   输出文件: {output_file}")
        
        # 显示示例数据
        print(f"\n示例数据 (前3部):")
        print("-" * 70)
        for movie in movies[:3]:
            print(f"  #{movie['rank']} {movie['title']}")
            print(f"     年份: {movie['year']}, 地区: {movie['region']}")
            print(f"     类型: {movie['genre']}")
            print(f"     评分: {movie['rating']}, 情感: {movie['sentiment']}")
            if movie.get('_needs_review'):
                print(f"     ⚠️  需要核对: {movie.get('_review_reasons', [])}")
            print()
        
    except FileNotFoundError:
        print(f"\n❌ 文件不存在: {input_file}")
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
