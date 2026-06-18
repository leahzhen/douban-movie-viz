import requests
from bs4 import BeautifulSoup
import csv
import time
import re

def fetch_douban_page(start=0):
    """
    获取豆瓣电影Top250指定页面的内容
    :param start: 起始位置 (0, 25, 50, ..., 225)
    :return: HTML内容或None
    """
    url = f"https://movie.douban.com/top250?start={start}&filter="
    
    # 设置请求头，模拟浏览器访问
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            return response.text
        else:
            print(f"请求失败，状态码: {response.status_code}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"请求发生错误: {e}")
        return None

def parse_movie_details(html_content, base_rank=1):
    """
    使用BeautifulSoup解析电影详细信息
    :param html_content: HTML内容
    :param base_rank: 基础排名
    :return: 电影信息列表
    """
    if not html_content:
        return []
    
    soup = BeautifulSoup(html_content, 'html.parser')
    movies = []
    
    # 查找所有电影条目
    movie_items = soup.find_all('div', class_='item')
    
    for idx, item in enumerate(movie_items):
        try:
            movie_info = {}
            
            # 1. 获取排名
            rank_elem = item.find('em')
            movie_info['rank'] = int(rank_elem.get_text()) if rank_elem else base_rank + idx
            
            # 2. 获取电影名称（Title）
            title_span = item.find('span', class_='title')
            movie_info['title'] = title_span.get_text().strip() if title_span else "未知标题"
            
            # 3. 获取导演和主演（Director & Cast）
            bd_div = item.find('div', class_='bd')
            director_cast = ""
            if bd_div:
                p_tags = bd_div.find_all('p')
                if p_tags:
                    # 第一个p标签包含导演和主演信息
                    director_cast = p_tags[0].get_text().strip()
                    # 清理多余空白
                    director_cast = re.sub(r'\s+', ' ', director_cast)
            movie_info['director_cast'] = director_cast
            
            # 4. 获取类型（Genre）、年份、地区
            genre_info = ""
            year = ""
            region = ""
            if bd_div:
                p_tags = bd_div.find_all('p')
                if len(p_tags) > 0:
                    # 第二个p标签或br后面的内容包含年份/地区/类型
                    br_tag = p_tags[0].find('br')
                    if br_tag and br_tag.next_sibling:
                        info_text = str(br_tag.next_sibling).strip()
                        # 格式通常是: "年份 / 地区 / 类型"
                        parts = [part.strip() for part in info_text.split('/')]
                        if len(parts) >= 3:
                            year = parts[0]
                            region = parts[1]
                            genre_info = parts[2]
                        elif len(parts) == 2:
                            year = parts[0]
                            region = parts[1]
            
            movie_info['year'] = year
            movie_info['region'] = region
            movie_info['genre'] = genre_info
            
            # 5. 获取评分（Rating）
            rating_span = item.find('span', class_='rating_num')
            movie_info['rating'] = rating_span.get_text().strip() if rating_span else "暂无评分"
            
            # 6. 获取评价人数
            comment_count = "0"
            if rating_span:
                parent_div = rating_span.parent
                if parent_div:
                    for span in parent_div.find_all('span'):
                        text = span.get_text()
                        if '人评价' in text:
                            comment_count = text.replace('人评价', '').strip()
                            break
            movie_info['comment_count'] = comment_count
            
            # 7. 获取电影详情页链接（用于后续爬取剧情简介）
            hd_div = item.find('div', class_='hd')
            detail_url = ""
            if hd_div:
                link = hd_div.find('a')
                if link and link.has_attr('href'):
                    detail_url = link['href']
            movie_info['detail_url'] = detail_url
            
            # 8. 获取简介/名言
            quote_span = item.find('span', class_='inq')
            movie_info['quote'] = quote_span.get_text().strip() if quote_span else "暂无简介"
            
            movies.append(movie_info)
            
        except Exception as e:
            print(f"解析第{base_rank + idx}部电影时出错: {e}")
            continue
    
    return movies

def save_to_csv(movies, filename='douban_top250_detailed.csv'):
    """
    将电影详细数据保存到CSV文件
    """
    if not movies:
        print("没有数据可保存")
        return
    
    fieldnames = ['rank', 'title', 'director_cast', 'year', 'region', 'genre', 
                  'rating', 'comment_count', 'detail_url', 'quote']
    
    with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(movies)
    
    print(f"\n数据已保存到 {filename}")

def display_movie_info(movie, index):
    """
    格式化显示单部电影信息
    """
    print(f"{index}. 《{movie['title']}》")
    print(f"   排名: {movie['rank']}")
    print(f"   导演/主演: {movie['director_cast'][:80]}...")
    print(f"   年份: {movie['year']} | 地区: {movie['region']} | 类型: {movie['genre']}")
    print(f"   评分: {movie['rating']} | 评价人数: {movie['comment_count']}")
    print(f"   详情页: {movie['detail_url']}")
    print(f"   简介: {movie['quote']}")
    print()

if __name__ == "__main__":
    print("="*80)
    print("开始爬取豆瓣电影Top250详细信息...")
    print("提取字段: 电影名称、导演主演、类型、评分、详情页链接")
    print("="*80)
    
    all_movies = []
    total_pages = 10  # Top250共10页，每页25部
    
    for page in range(total_pages):
        start = page * 25
        current_page = page + 1
        
        print(f"\n[{current_page}/{total_pages}] 正在爬取第 {start+1}-{start+25} 部电影...")
        
        # 获取页面内容
        html_content = fetch_douban_page(start)
        
        if html_content:
            # 解析电影详细信息
            movies = parse_movie_details(html_content, base_rank=start+1)
            
            if movies:
                all_movies.extend(movies)
                print(f"  ✓ 成功解析 {len(movies)} 部电影")
            else:
                print(f"  ✗ 未能解析到电影信息")
        else:
            print(f"  ✗ 未能获取页面内容")
        
        # 礼貌性延迟，避免请求过快被封IP
        if page < total_pages - 1:
            time.sleep(2)
    
    print("\n" + "="*80)
    print(f"爬取完成！共获取 {len(all_movies)} 部电影")
    print("="*80)
    
    if all_movies:
        # 显示前5部电影作为示例
        print("\n前5部电影详细信息预览：")
        print("-" * 80)
        for i, movie in enumerate(all_movies[:5], 1):
            display_movie_info(movie, i)
        
        # 保存到CSV文件
        save_to_csv(all_movies)
        
        print(f"\n统计信息：")
        print(f"  - 总共解析到 {len(all_movies)} 部电影")
        print(f"  - 有详情页链接的电影: {sum(1 for m in all_movies if m['detail_url'])} 部")
        print(f"  - 平均评分: {sum(float(m['rating']) for m in all_movies if m['rating'] != '暂无评分') / len([m for m in all_movies if m['rating'] != '暂无评分']):.2f}")
    else:
        print("未能获取任何电影数据")
