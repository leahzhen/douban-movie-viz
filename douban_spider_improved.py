import requests
from bs4 import BeautifulSoup
import csv
import time
import random

class DoubanMovieSpider:
    def __init__(self):
        self.base_url = "https://movie.douban.com/top250"
        # 使用更完整的请求头
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Cache-Control': 'max-age=0',
            'sec-ch-ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1'
        }
        # 创建持久的session
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
        # 添加Cookie
        cookie_string = 'bid=_C6JgsYmG6E; dbcl2="293143350:o+kOr3wNQew"; ck=CA2j; ll="118284"; push_doumail_num=0; push_noty_num=0; _pk_id.100001.4cf6=3359c81c2c727114.1776433730.; _pk_ses.100001.4cf6=1; __utma=223695111.1836171554.1776433730.1776433730.1776433730.1; __utmb=223695111.0.10.1776433730; __utmc=223695111; __utmz=223695111.1776433730.1.1.utmcsr=(direct)|utmccn=(direct)|utmcmd=(none); tma=30149280.1859856037.1776433730.1776433730.1776433730.1; __utmb=30149280.0.10.1776433730; __utmc=30149280; __utmz=30149280.1776433730.1.1.utmcsr=(direct)|utmccn=(direct)|utmcmd=(none); __yadk_uid=W770Ds9DJXCbdQg76NK2hOzqKMaMa0YI; _vwo_uuid_v2=D183A7580D116B0D3C1DE9CBF644A44D5|bdfacac04b2a2968519ce6ce0bd09971; ap_v=0,6.0'
        self.session.headers['Cookie'] = cookie_string
        
    def get_page(self, start):
        """获取单个页面的内容"""
        params = {'start': start, 'filter': ''}
        try:
            # 使用持久的session，保持Cookie
            response = self.session.get(self.base_url, params=params, timeout=15)
            response.raise_for_status()
            response.encoding = 'utf-8'
            
            # 调试信息
            print(f"  状态码: {response.status_code}, 长度: {len(response.text)}")
            
            # 检查响应内容是否正常
            if len(response.text) < 1000:
                print("警告：返回的内容过短，可能被反爬")
                return None
            
            # 检查是否包含关键内容
            if 'grid_view' not in response.text:
                print("警告：页面中未找到电影列表")
                # 保存HTML以便调试
                with open(f'debug_page_{start}.html', 'w', encoding='utf-8') as f:
                    f.write(response.text)
                print(f"已保存HTML到 debug_page_{start}.html")
                return None
                
            return response.text
        except requests.RequestException as e:
            print(f"请求页面失败: {e}")
            return None
    
    def parse_page(self, html):
        """解析页面内容，提取电影信息"""
        if not html:
            return []
        
        soup = BeautifulSoup(html, 'html.parser')
        
        # 尝试多种选择器
        movie_list = soup.find('ol', class_='grid_view')
        if not movie_list:
            # 如果找不到，尝试其他可能的结构
            print("未找到电影列表，可能是页面结构变化或被限制访问")
            return []
        
        movies = []
        items = movie_list.find_all('div', class_='item')
        
        for item in items:
            try:
                # 提取标题
                title_elem = item.find('span', class_='title')
                title = title_elem.get_text().strip() if title_elem else ''
                
                # 提取评分
                rating_elem = item.find('span', class_='rating_num')
                rating = rating_elem.get_text().strip() if rating_elem else ''
                
                # 提取短评（quote）
                quote_elem = item.find('span', class_='inq')
                quote = quote_elem.get_text().strip() if quote_elem else '暂无短评'
                
                if title and rating:
                    movies.append({
                        'title': title,
                        'rating': rating,
                        'quote': quote
                    })
            except Exception as e:
                print(f"解析单部电影信息时出错: {e}")
                continue
        
        return movies
    
    def crawl(self):
        """执行爬取任务"""
        all_movies = []
        
        print("="*50)
        print("开始爬取豆瓣电影Top250...")
        print("="*50)
        
        # Top250共10页，每页25部电影
        for page in range(10):
            start = page * 25
            print(f"\n正在爬取第 {page + 1}/10 页...")
            
            html = self.get_page(start)
            if html:
                movies = self.parse_page(html)
                if movies:
                    all_movies.extend(movies)
                    print(f"✓ 第 {page + 1} 页爬取成功，获取到 {len(movies)} 部电影")
                else:
                    print(f"✗ 第 {page + 1} 页未解析到数据")
            else:
                print(f"✗ 第 {page + 1} 页爬取失败")
            
            # 如果不是最后一页，添加随机延时
            if page < 9:
                delay = random.uniform(3, 6)
                print(f"⏱ 等待 {delay:.2f} 秒...")
                time.sleep(delay)
        
        print("\n" + "="*50)
        print(f"爬取完成！总共获取到 {len(all_movies)} 部电影")
        print("="*50)
        return all_movies
    
    def save_to_csv(self, movies, filename='douban_top250.csv'):
        """将数据保存为CSV文件"""
        if not movies:
            print("⚠ 没有数据可保存")
            return False
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
                fieldnames = ['rank', 'title', 'rating', 'quote']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for idx, movie in enumerate(movies, 1):
                    writer.writerow({
                        'rank': idx,
                        'title': movie['title'],
                        'rating': movie['rating'],
                        'quote': movie['quote']
                    })
            
            print(f"✓ 数据已保存到 {filename}")
            print(f"✓ 共保存 {len(movies)} 条记录")
            return True
        except Exception as e:
            print(f"✗ 保存CSV文件时出错: {e}")
            return False

def main():
    spider = DoubanMovieSpider()
    
    # 执行爬取
    movies = spider.crawl()
    
    # 保存数据
    if movies:
        spider.save_to_csv(movies)
        print("\n🎉 爬取任务完成！")
    else:
        print("\n⚠ 未获取到任何数据")
        print("\n提示：")
        print("1. 豆瓣有较强的反爬虫机制，可能需要登录后的Cookie")
        print("2. 可以尝试在浏览器中登录后，复制Cookie添加到代码中")
        print("3. 也可以考虑使用豆瓣API获取数据")

if __name__ == "__main__":
    main()
