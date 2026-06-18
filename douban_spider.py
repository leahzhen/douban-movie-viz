import requests
from bs4 import BeautifulSoup
import csv
import time
import random
import os

class DoubanMovieSpider:
    def __init__(self):
        self.base_url = "https://movie.douban.com/top250"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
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
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        # 添加cookies
        self.session.cookies.set('bid', '')
        
    def get_page(self, start):
        """获取单个页面的内容"""
        params = {'start': start, 'filter': ''}
        try:
            response = self.session.get(self.base_url, params=params, timeout=15)
            response.raise_for_status()
            response.encoding = 'utf-8'
            # 检查是否被重定向到登录页面
            if 'accounts.douban.com' in response.url:
                print("检测到需要登录，可能需要添加Cookie")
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
        movie_list = soup.find('ol', class_='grid_view')
        if not movie_list:
            return []
        
        movies = []
        for item in movie_list.find_all('li'):
            try:
                # 提取标题
                title_elem = item.find('span', class_='title')
                title = title_elem.get_text().strip() if title_elem else ''
                
                # 提取评分
                rating_elem = item.find('span', class_='rating_num')
                rating = rating_elem.get_text().strip() if rating_elem else ''
                
                # 提取短评（ quote ）
                quote_elem = item.find('span', class_='inq')
                quote = quote_elem.get_text().strip() if quote_elem else ''
                
                movies.append({
                    'title': title,
                    'rating': rating,
                    'quote': quote
                })
            except Exception as e:
                print(f"解析电影信息时出错: {e}")
                continue
        
        return movies
    
    def crawl(self):
        """执行爬取任务"""
        all_movies = []
        
        print("开始爬取豆瓣电影Top250...")
        
        # Top250共10页，每页25部电影
        for page in range(10):
            start = page * 25
            print(f"正在爬取第 {page + 1} 页...")
            
            html = self.get_page(start)
            if html:
                movies = self.parse_page(html)
                all_movies.extend(movies)
                print(f"第 {page + 1} 页爬取完成，获取到 {len(movies)} 部电影")
            else:
                print(f"第 {page + 1} 页爬取失败")
            
            # 随机延时，防止被封（增加延时时间）
            delay = random.uniform(3, 6)
            print(f"等待 {delay:.2f} 秒...")
            time.sleep(delay)
        
        print(f"爬取完成！总共获取到 {len(all_movies)} 部电影")
        return all_movies
    
    def save_to_csv(self, movies, filename='douban_top250.csv'):
        """将数据保存为CSV文件"""
        if not movies:
            print("没有数据可保存")
            return False
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
                fieldnames = ['title', 'rating', 'quote']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for movie in movies:
                    writer.writerow(movie)
            
            print(f"数据已保存到 {filename}")
            return True
        except Exception as e:
            print(f"保存CSV文件时出错: {e}")
            return False

def main():
    spider = DoubanMovieSpider()
    
    # 执行爬取
    movies = spider.crawl()
    
    # 保存数据
    if movies:
        spider.save_to_csv(movies)
        print("爬取任务完成！")
    else:
        print("未获取到任何数据")

if __name__ == "__main__":
    main()