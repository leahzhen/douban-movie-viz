#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
豆瓣电影Top250批量解析器
解析10个HTML文件，提取完整250部电影数据
"""

import os
import csv
from bs4 import BeautifulSoup


def parse_single_html(html_file):
    """解析单个HTML文件，提取电影信息"""
    print(f"\n正在解析: {os.path.basename(html_file)}")
    
    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    soup = BeautifulSoup(html_content, 'lxml')
    movie_list = soup.find('ol', class_='grid_view')
    
    if not movie_list:
        print(f"  ⚠ 未找到电影列表")
        return []
    
    movies = []
    items = movie_list.find_all('div', class_='item')
    
    for idx, item in enumerate(items, 1):
        try:
            # 提取排名
            rank_elem = item.find('em')
            rank = rank_elem.get_text().strip() if rank_elem else str(idx)
            
            # 提取标题（可能有多个title span）
            title_elems = item.find_all('span', class_='title')
            if title_elems:
                title = title_elems[0].get_text().strip()
                if len(title_elems) > 1:
                    english_title = title_elems[1].get_text().strip()
                    title = f"{title} {english_title}"
            else:
                title = ''
            
            # 提取评分
            rating_elem = item.find('span', class_='rating_num')
            rating = rating_elem.get_text().strip() if rating_elem else ''
            
            # 提取评价人数
            eval_span = item.find('span', string=lambda text: text and '人评价' in text)
            eval_count = eval_span.get_text().strip().replace('人评价', '') if eval_span else ''
            
            # 提取短评
            quote_p = item.find('p', class_='quote')
            if quote_p:
                quote_span = quote_p.find('span')
                quote = quote_span.get_text().strip() if quote_span else '暂无短评'
            else:
                quote = '暂无短评'
            
            # 提取导演、年份等信息
            info_p = item.find('div', class_='bd').find('p')
            info = info_p.get_text().strip() if info_p else ''
            # 清理多余空白
            info = ' '.join(info.split())
            
            movies.append({
                'rank': rank,
                'title': title,
                'rating': rating,
                'eval_count': eval_count,
                'quote': quote,
                'info': info
            })
            
        except Exception as e:
            print(f"  ⚠ 第{idx}部电影解析失败: {e}")
            continue
    
    print(f"  ✓ 成功提取 {len(movies)} 部电影")
    return movies


def parse_all_html_files(html_dir):
    """解析目录下所有HTML文件"""
    # 定义HTML文件列表（按页码顺序）
    html_files = [
        '豆瓣电影 Top 250.html',
        '豆瓣电影 Top 250（2）.html',
        '豆瓣电影 Top 250（3）.html',
        '豆瓣电影 Top 250（4）.html',
        '豆瓣电影 Top 250（5）.html',
        '豆瓣电影 Top 250（6）.html',
        '豆瓣电影 Top 250（7）.html',
        '豆瓣电影 Top 250（8）.html',
        '豆瓣电影 Top 250（9）.html',
        '豆瓣电影 Top 250（10）.html'
    ]
    
    all_movies = []
    
    print("=" * 60)
    print("开始批量解析豆瓣电影Top250 HTML文件")
    print("=" * 60)
    
    for html_file in html_files:
        file_path = os.path.join(html_dir, html_file)
        
        if not os.path.exists(file_path):
            print(f"\n⚠ 文件不存在: {html_file}")
            continue
        
        movies = parse_single_html(file_path)
        all_movies.extend(movies)
    
    return all_movies


def save_to_csv(movies, output_file):
    """将电影数据保存为CSV文件"""
    if not movies:
        print("没有数据可保存")
        return
    
    # 按排名排序
    movies.sort(key=lambda x: int(x['rank']))
    
    fieldnames = ['rank', 'title', 'rating', 'eval_count', 'quote', 'info']
    
    with open(output_file, 'w', newline='', encoding='utf-8-sig') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(movies)
    
    print(f"\n✓ 数据已保存到 {output_file}")
    print(f"✓ 共保存 {len(movies)} 条记录")


def print_statistics(movies):
    """打印统计信息"""
    if not movies:
        return
    
    ratings = [float(m['rating']) for m in movies if m['rating']]
    
    print("\n" + "=" * 60)
    print("统计信息:")
    print("=" * 60)
    print(f"  总电影数: {len(movies)}")
    if ratings:
        print(f"  最高评分: {max(ratings)}")
        print(f"  最低评分: {min(ratings)}")
        print(f"  平均评分: {sum(ratings)/len(ratings):.2f}")
    
    # 显示前10部电影
    print("\n前10部电影:")
    print("-" * 60)
    for movie in movies[:10]:
        print(f"  {movie['rank']:>3}. {movie['title'][:30]:<30} 评分: {movie['rating']}")
    
    # 显示最后10部电影
    print("\n最后10部电影:")
    print("-" * 60)
    for movie in movies[-10:]:
        print(f"  {movie['rank']:>3}. {movie['title'][:30]:<30} 评分: {movie['rating']}")


def main():
    """主函数"""
    # 获取当前目录
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 输出文件路径
    output_file = os.path.join(current_dir, 'douban_top250_complete.csv')
    
    # 解析所有HTML文件
    all_movies = parse_all_html_files(current_dir)
    
    # 打印统计信息
    print_statistics(all_movies)
    
    # 保存到CSV
    save_to_csv(all_movies, output_file)
    
    print("\n" + "=" * 60)
    print("解析完成！")
    print("=" * 60)


if __name__ == '__main__':
    main()
