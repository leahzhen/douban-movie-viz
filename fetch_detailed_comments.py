#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
豆瓣电影Top250详细评论爬取器
从CSV文件读取电影列表，访问每部电影的详情页获取更多评论
"""

import os
import csv
import time
import random
import requests
from bs4 import BeautifulSoup


class DoubanCommentSpider:
    def __init__(self):
        self.session = requests.Session()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Connection': 'keep-alive',
        }
        self.session.headers.update(self.headers)
        
        # 添加Cookie（如果需要）
        cookie_string = 'bid=_C6JgsYmG6E; dbcl2="293143350:o+kOr3wNQew"; ck=CA2j'
        self.session.headers['Cookie'] = cookie_string
    
    def get_movie_comments(self, movie_id, max_comments=20):
        """获取单部电影的热门评论（包括长评）"""
        url = f"https://movie.douban.com/subject/{movie_id}/comments?sort=new_score&status=P"
        
        comments = []
        
        try:
            response = self.session.get(url, timeout=10)
            
            if response.status_code != 200:
                print(f"  ⚠ 请求失败，状态码: {response.status_code}")
                return comments
            
            soup = BeautifulSoup(response.text, 'lxml')
            comment_items = soup.find_all('div', class_='comment-item')
            
            for item in comment_items[:max_comments]:
                try:
                    # 提取用户名
                    user_elem = item.find('span', class_='comment-info')
                    username = ''
                    if user_elem:
                        user_link = user_elem.find('a')
                        if user_link:
                            username = user_link.get_text().strip()
                    
                    # 提取评分
                    rating_elem = item.find('span', class_='rating')
                    rating = ''
                    if rating_elem:
                        rating_class = rating_elem.get('class', [])
                        for cls in rating_class:
                            if 'allstar' in cls:
                                rating = cls.replace('allstar', '')
                                break
                    
                    # 提取评论内容（包括长评）
                    comment_p = item.find('p', class_='comment-content')
                    comment_text = ''
                    if comment_p:
                        # 先尝试获取短评
                        comment_span = comment_p.find('span', class_='short')
                        if comment_span:
                            comment_text = comment_span.get_text().strip()
                        else:
                            # 如果没有short类，直接获取p标签的文本（长评）
                            comment_text = comment_p.get_text().strip()
                    
                    # 提取有用数
                    vote_elem = item.find('span', class_='votes')
                    votes = vote_elem.get_text().strip() if vote_elem else '0'
                    
                    # 提取日期
                    date_elem = item.find('span', class_='comment-time')
                    comment_date = date_elem.get('title', '') if date_elem else ''
                    
                    # 保存所有有内容的评论（不再跳过）
                    if comment_text:
                        comments.append({
                            'username': username,
                            'rating': rating,
                            'comment': comment_text,
                            'votes': votes,
                            'date': comment_date
                        })
                        
                except Exception as e:
                    continue
            
            print(f"  ✓ 获取到 {len(comments)} 条评论")
            
        except Exception as e:
            print(f"  ✗ 请求异常: {e}")
        
        return comments
    
    def extract_movie_id_from_info(self, info_text):
        """从info文本中提取电影ID（这个方法不太可靠，建议使用URL映射）"""
        # 这里我们使用一个简化的方法，实际应该从HTML中直接获取URL
        return None


def load_movies_from_csv(csv_file):
    """从CSV文件加载电影列表"""
    movies = []
    
    with open(csv_file, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            movies.append(row)
    
    print(f"✓ 从CSV加载了 {len(movies)} 部电影")
    return movies


def create_movie_url_mapping(html_dir):
    """从HTML文件中创建电影ID到排名的映射"""
    movie_id_map = {}
    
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
    
    for html_file in html_files:
        file_path = os.path.join(html_dir, html_file)
        if not os.path.exists(file_path):
            continue
        
        with open(file_path, 'r', encoding='utf-8') as f:
            soup = BeautifulSoup(f.read(), 'lxml')
        
        items = soup.find_all('div', class_='item')
        for item in items:
            rank_elem = item.find('em')
            link_elem = item.find('div', class_='pic').find('a')
            
            if rank_elem and link_elem:
                rank = rank_elem.get_text().strip()
                href = link_elem.get('href', '')
                
                # 从URL中提取电影ID
                if '/subject/' in href:
                    movie_id = href.split('/subject/')[1].split('/')[0]
                    movie_id_map[rank] = movie_id
    
    print(f"✓ 创建了 {len(movie_id_map)} 个电影ID映射")
    return movie_id_map


def parse_info_field(info_text):
    """解析info字段，提取导演、主演、年份、地区、类型"""
    result = {
        'director': '',
        'actors': '',
        'year': '',
        'region': '',
        'genre': ''
    }
    
    if not info_text:
        return result
    
    # 清理多余空白
    info_text = ' '.join(info_text.split())
    
    # 提取导演
    if '导演:' in info_text:
        director_part = info_text.split('导演:')[1].split('主演:')[0] if '主演:' in info_text else info_text.split('导演:')[1]
        result['director'] = director_part.strip()
    
    # 提取主演
    if '主演:' in info_text:
        actors_part = info_text.split('主演:')[1]
        # 主演后面通常是年份，用<br>或年份分隔
        if '<br>' in actors_part:
            actors_part = actors_part.split('<br>')[0]
        else:
            # 查找年份模式（4位数字）
            import re
            year_match = re.search(r'\d{4}', actors_part)
            if year_match:
                actors_part = actors_part[:year_match.start()]
        result['actors'] = actors_part.strip()
    
    # 提取年份、地区、类型（通常在最后一行）
    # 格式类似：2008 / 日本 / 动画 奇幻 冒险
    parts = info_text.split('\n') if '\n' in info_text else info_text.split('<br>')
    if len(parts) >= 2:
        last_part = parts[-1].strip()
        # 清理HTML标签
        last_part = last_part.replace('<br>', '').strip()
        
        # 分割各部分
        segments = [s.strip() for s in last_part.split('/') if s.strip()]
        
        if len(segments) >= 1:
            result['year'] = segments[0].strip()
        if len(segments) >= 2:
            result['region'] = segments[1].strip()
        if len(segments) >= 3:
            result['genre'] = segments[2].strip()
    
    return result


def main():
    """主函数"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 输入输出文件
    input_csv = os.path.join(current_dir, 'douban_top250_complete.csv')
    output_csv = os.path.join(current_dir, 'douban_top250_with_comments.csv')
    
    print("=" * 70)
    print("豆瓣电影Top250详细评论爬取（增强版）")
    print("=" * 70)
    print("功能：")
    print("  1. 每部电影最多爬取20条评论（包括长评）")
    print("  2. 即使没有短评也会爬取其他评论")
    print("  3. 将info字段拆分为：导演、主演、年份、地区、类型")
    print("=" * 70)
    
    # 加载电影列表
    if not os.path.exists(input_csv):
        print(f"错误: 找不到文件 {input_csv}")
        return
    
    movies = load_movies_from_csv(input_csv)
    
    # 创建电影ID映射
    movie_id_map = create_movie_url_mapping(current_dir)
    
    # 初始化爬虫
    spider = DoubanCommentSpider()
    
    # 为每部电影添加评论
    enriched_movies = []
    
    print("\n开始爬取评论（每部电影最多10条热门评论）...")
    print("-" * 70)
    
    for idx, movie in enumerate(movies, 1):
        rank = movie['rank']
        title = movie['title'][:20]
        
        print(f"\n[{idx}/{len(movies)}] 排名{rank}: {title}")
        
        # 获取电影ID
        movie_id = movie_id_map.get(rank)
        
        if not movie_id:
            print(f"  ⚠ 未找到电影ID，跳过")
            movie['comments'] = ''
            movie['comment_count'] = '0'
            enriched_movies.append(movie)
            continue
        
        # 获取评论（最多20条）
        comments = spider.get_movie_comments(movie_id, max_comments=20)
        
        # 解析info字段
        info_parsed = parse_info_field(movie.get('info', ''))
        movie['director'] = info_parsed['director']
        movie['actors'] = info_parsed['actors']
        movie['year'] = info_parsed['year']
        movie['region'] = info_parsed['region']
        movie['genre'] = info_parsed['genre']
        
        # 删除原始info字段（已被拆分）
        if 'info' in movie:
            del movie['info']
        
        # 将评论合并为字符串
        if comments:
            comment_texts = [f"{c['username']}({c['rating']}星): {c['comment']}" for c in comments]
            movie['comments'] = ' | '.join(comment_texts)
            movie['comment_count'] = str(len(comments))
        else:
            movie['comments'] = ''
            movie['comment_count'] = '0'
        
        enriched_movies.append(movie)
        
        # 随机延时，避免被封
        delay = random.uniform(2, 4)
        time.sleep(delay)
        
        # 每20部电影显示进度
        if idx % 20 == 0:
            print(f"\n{'='*70}")
            print(f"进度: {idx}/{len(movies)} ({idx/len(movies)*100:.1f}%)")
            print(f"{'='*70}")
    
    # 保存到新的CSV文件
    fieldnames = ['rank', 'title', 'rating', 'eval_count', 'quote', 
                  'director', 'actors', 'year', 'region', 'genre',
                  'comment_count', 'comments']
    
    with open(output_csv, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(enriched_movies)
    
    print("\n" + "=" * 70)
    print(f"✓ 完成！数据已保存到: {output_csv}")
    print(f"✓ 共处理 {len(enriched_movies)} 部电影")
    
    # 统计有评论的电影数量
    with_comments = sum(1 for m in enriched_movies if m['comment_count'] != '0')
    print(f"✓ 成功获取评论的电影: {with_comments} 部")
    print("=" * 70)


if __name__ == '__main__':
    main()
