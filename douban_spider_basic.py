import requests
from bs4 import BeautifulSoup
import csv
import time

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
        # 发送GET请求
        response = requests.get(url, headers=headers, timeout=10)
        
        # 检查响应状态码
        if response.status_code == 200:
            return response.text
        else:
            print(f"请求失败，状态码: {response.status_code}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"请求发生错误: {e}")
        return None

def parse_movie_info(html_content, base_rank=1):
    """
    解析电影信息
    :param html_content: HTML内容
    :param base_rank: 基础排名（用于计算实际排名）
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
            # 获取排名
            rank_elem = item.find('em')
            rank = int(rank_elem.get_text()) if rank_elem else base_rank + idx
            
            # 获取标题（可能有多个title span，取第一个）
            title_span = item.find('span', class_='title')
            title = title_span.get_text().strip() if title_span else "未知标题"
            
            # 获取评分和评价人数（它们在同一个div中）
            rating_span = item.find('span', class_='rating_num')
            rating = rating_span.get_text().strip() if rating_span else "暂无评分"
            
            # 获取评价人数 - 查找包含"人评价"的span
            comment_count = "0"
            # 在rating_num后面的兄弟节点中查找
            if rating_span:
                # 查找父div中的所有span
                parent_div = rating_span.parent
                if parent_div:
                    for span in parent_div.find_all('span'):
                        text = span.get_text()
                        if '人评价' in text:
                            comment_count = text.replace('人评价', '').strip()
                            break
            
            # 获取简介
            quote = item.find('span', class_='inq')
            quote_text = quote.get_text().strip() if quote else "暂无简介"
            
            # 获取导演和主演信息（从bd div中提取）
            bd_div = item.find('div', class_='bd')
            info_text = ""
            if bd_div:
                p_tags = bd_div.find_all('p')
                if p_tags:
                    info_text = p_tags[0].get_text().strip()
            
            movie_info = {
                'rank': rank,
                'title': title,
                'rating': rating,
                'comment_count': comment_count,
                'quote': quote_text,
                'info': info_text
            }
            
            movies.append(movie_info)
            
        except Exception as e:
            print(f"解析第{base_rank + idx}部电影时出错: {e}")
            continue
    
    return movies

def save_to_csv(movies, filename='douban_top250_complete.csv'):
    """
    将电影数据保存到CSV文件
    """
    if not movies:
        print("没有数据可保存")
        return
    
    fieldnames = ['rank', 'title', 'rating', 'comment_count', 'quote', 'info']
    
    with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(movies)
    
    print(f"\n数据已保存到 {filename}")

if __name__ == "__main__":
    print("="*60)
    print("开始爬取豆瓣电影Top250全部数据...")
    print("="*60)
    
    all_movies = []
    total_pages = 10  # Top250共10页，每页25部
    
    for page in range(total_pages):
        start = page * 25
        current_page = page + 1
        
        print(f"\n[{current_page}/{total_pages}] 正在爬取第 {start+1}-{start+25} 部电影...")
        
        # 获取页面内容
        html_content = fetch_douban_page(start)
        
        if html_content:
            # 解析电影信息
            movies = parse_movie_info(html_content, base_rank=start+1)
            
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
    
    print("\n" + "="*60)
    print(f"爬取完成！共获取 {len(all_movies)} 部电影")
    print("="*60)
    
    if all_movies:
        # 显示前10部电影作为示例
        print("\n前10部电影预览：")
        print("-" * 60)
        for i, movie in enumerate(all_movies[:10], 1):
            print(f"{i}. 《{movie['title']}》")
            print(f"   排名: {movie['rank']}")
            print(f"   评分: {movie['rating']}")
            print(f"   评价人数: {movie['comment_count']}")
            print(f"   简介: {movie['quote']}")
            print()
        
        # 保存到CSV文件
        save_to_csv(all_movies)
        
        print(f"\n总共解析到 {len(all_movies)} 部电影的信息")
    else:
        print("未能获取任何电影数据")