import requests
from bs4 import BeautifulSoup
import csv
import time
import random
import os
from datetime import datetime

class MovieSummaryUpdater:
    """电影剧情简介更新器"""
    
    def __init__(self, csv_file='douban_top250_with_summary_demo.csv'):
        self.csv_file = csv_file
        self.session = requests.Session()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3',
            'Connection': 'keep-alive',
        }
        
        # 添加Cookie（从douban_spider_improved.py复制）
        cookie_string = 'bid=_C6JgsYmG6E; dbcl2="293143350:o+kOr3wNQew"; ck=CA2j; ll="118284"; push_doumail_num=0; push_noty_num=0; _pk_id.100001.4cf6=3359c81c2c727114.1776433730.; _pk_ses.100001.4cf6=1; __utma=223695111.1836171554.1776433730.1776433730.1776433730.1; __utmb=223695111.0.10.1776433730; __utmc=223695111; __utmz=223695111.1776433730.1.1.utmcsr=(direct)|utmccn=(direct)|utmcmd=(none); tma=30149280.1859856037.1776433730.1776433730.1776433730.1; __utmb=30149280.0.10.1776433730; __utmc=30149280; __utmz=30149280.1776433730.1.1.utmcsr=(direct)|utmccn=(direct)|utmcmd=(none); __yadk_uid=W770Ds9DJXCbdQg76NK2hOzqKMaMa0YI; _vwo_uuid_v2=D183A7580D116B0D3C1DE9CBF644A44D5|bdfacac04b2a2968519ce6ce0bd09971; ap_v=0,6.0'
        self.session.headers['Cookie'] = cookie_string
        
        # 统计信息
        self.success_count = 0
        self.fail_count = 0
        self.skip_count = 0
        
    def fetch_movie_detail(self, detail_url, retries=3):
        """获取电影详情页内容（带重试机制）"""
        for attempt in range(retries):
            try:
                response = self.session.get(detail_url, headers=self.headers, timeout=15)
                if response.status_code == 200:
                    return response.text
                elif response.status_code == 403:
                    print(f"    ⚠ 访问被拒绝(403)")
                    return None
                else:
                    print(f"    ⚠ 请求失败，状态码: {response.status_code}")
                    if attempt < retries - 1:
                        wait_time = random.uniform(3, 5)
                        time.sleep(wait_time)
            except requests.exceptions.RequestException as e:
                print(f"    ⚠ 请求错误: {e}")
                if attempt < retries - 1:
                    wait_time = random.uniform(3, 5)
                    time.sleep(wait_time)
        return None
    
    def parse_movie_summary(self, html_content):
        """从电影详情页解析剧情简介"""
        if not html_content:
            return ""
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 方法1: 查找 v:summary 标签
        summary_span = soup.find('span', property='v:summary')
        if summary_span:
            summary = summary_span.get_text().strip()
            summary = ' '.join(summary.split())
            if summary and len(summary) > 10:
                return summary
        
        # 方法2: 查找 id="link-report"
        link_report = soup.find('div', id='link-report')
        if link_report:
            for tag in link_report.find_all(['span', 'div', 'p']):
                text = tag.get_text().strip()
                text = ' '.join(text.split())
                if text and len(text) > 20:
                    return text
        
        # 方法3: 查找 class="indent"
        indent_div = soup.find('div', class_='indent')
        if indent_div:
            summary = indent_div.get_text().strip()
            summary = ' '.join(summary.split())
            if summary and len(summary) > 20:
                return summary
        
        return "暂无剧情简介"
    
    def read_movies(self):
        """从CSV文件中读取电影信息"""
        movies = []
        if not os.path.exists(self.csv_file):
            print(f"❌ 文件不存在: {self.csv_file}")
            return movies
        
        with open(self.csv_file, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                movies.append(row)
        
        print(f"✓ 已读取 {len(movies)} 部电影")
        return movies
    
    def save_to_csv(self, movies):
        """保存数据到CSV文件"""
        fieldnames = ['rank', 'title', 'director_cast', 'year', 'region', 'genre', 
                      'rating', 'comment_count', 'detail_url', 'quote', 'plot_summary']
        
        with open(self.csv_file, 'w', newline='', encoding='utf-8-sig') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(movies)
    
    def update_summaries(self, max_movies=5, min_delay=2.0, max_delay=4.0):
        """
        更新电影剧情简介
        :param max_movies: 最多处理的电影数量
        :param min_delay: 最小延迟时间（秒）
        :param max_delay: 最大延迟时间（秒）
        """
        print("="*80)
        print("开始更新豆瓣电影剧情简介")
        print("="*80)
        print(f"文件: {self.csv_file}")
        print(f"最多处理: {max_movies} 部电影")
        print(f"延迟范围: {min_delay}-{max_delay} 秒（随机）")
        print("="*80)
        
        # 读取电影数据
        movies = self.read_movies()
        if not movies:
            print("❌ 没有电影数据可处理")
            return
        
        # 找出需要更新的电影
        movies_to_update = []
        for movie in movies:
            summary = movie.get('plot_summary', '').strip()
            if not summary or summary == '待爬取' or summary == '暂无简介' or summary == '暂无剧情简介' or len(summary) <= 10:
                movies_to_update.append(movie)
        
        print(f"\n需要更新: {len(movies_to_update)} 部")
        print(f"将处理前 {min(max_movies, len(movies_to_update))} 部\n")
        
        # 限制处理数量
        movies_to_process = movies_to_update[:max_movies]
        total = len(movies_to_process)
        
        processed_count = 0
        
        for i, movie in enumerate(movies_to_process, 1):
            rank = movie.get('rank', '?')
            title = movie.get('title', '未知')
            detail_url = movie.get('detail_url', '')
            
            print(f"[{i}/{total}] 正在爬取: 《{title}》 (排名: {rank})")
            print(f"  URL: {detail_url}")
            
            if not detail_url:
                print(f"  ❌ 无详情页链接")
                movie['plot_summary'] = "无链接"
                self.fail_count += 1
                continue
            
            # 获取详情页内容
            html_content = self.fetch_movie_detail(detail_url)
            
            if html_content:
                # 解析剧情简介
                summary = self.parse_movie_summary(html_content)
                
                if summary and summary != "暂无剧情简介":
                    print(f"  ✓ 成功获取剧情简介（{len(summary)}字）")
                    print(f"  简介: {summary[:100]}..." if len(summary) > 100 else f"  简介: {summary}")
                    movie['plot_summary'] = summary
                    self.success_count += 1
                    processed_count += 1
                else:
                    print(f"  ⚠ 未找到剧情简介")
                    movie['plot_summary'] = "暂无剧情简介"
                    self.fail_count += 1
            else:
                print(f"  ❌ 获取详情页失败")
                movie['plot_summary'] = "获取失败"
                self.fail_count += 1
            
            # 每处理一部电影就保存
            self.save_to_csv(movies)
            print(f"  💾 已保存\n")
            
            # 随机延迟
            if i < total:
                delay = random.uniform(min_delay, max_delay)
                print(f"  ⏳ 等待 {delay:.1f} 秒...\n")
                time.sleep(delay)
        
        # 打印统计信息
        self.print_statistics(total)
    
    def print_statistics(self, total):
        """打印统计信息"""
        print("\n" + "="*80)
        print("更新完成！统计信息：")
        print("="*80)
        print(f"  总处理数: {total} 部")
        print(f"  ✓ 成功: {self.success_count} 部")
        print(f"  ⚠ 失败/无简介: {self.fail_count} 部")
        if self.success_count > 0:
            print(f"  成功率: {self.success_count/(self.success_count+self.fail_count)*100:.1f}%")
        print("="*80)
        print(f"\n数据已保存到: {self.csv_file}")
        print(f"完成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)

def main():
    """主函数"""
    # 创建更新器实例
    updater = MovieSummaryUpdater(csv_file='douban_top250_with_summary_demo.csv')
    
    # 测试模式：处理前5部需要更新的电影
    updater.update_summaries(
        max_movies=5,
        min_delay=2.0,
        max_delay=4.0
    )

if __name__ == "__main__":
    main()
