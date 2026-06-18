import requests
from bs4 import BeautifulSoup
import csv
import time
import random
import os
from datetime import datetime

class MovieSummaryCrawler:
    """电影剧情简介爬虫类"""
    
    def __init__(self, input_csv='douban_top250_detailed.csv', output_csv='douban_top250_with_summary.csv'):
        self.input_csv = input_csv
        self.output_csv = output_csv
        self.session = requests.Session()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3',
            'Connection': 'keep-alive',
        }
        
        # 统计信息
        self.success_count = 0
        self.fail_count = 0
        self.skip_count = 0
        
    def fetch_movie_detail(self, detail_url, retries=3):
        """
        获取电影详情页内容（带重试机制）
        :param detail_url: 电影详情页URL
        :param retries: 重试次数
        :return: HTML内容或None
        """
        for attempt in range(retries):
            try:
                response = self.session.get(detail_url, headers=self.headers, timeout=15)
                if response.status_code == 200:
                    return response.text
                elif response.status_code == 403:
                    print(f"    ⚠ 访问被拒绝(403)，可能需要登录")
                    return None
                else:
                    print(f"    ⚠ 请求失败，状态码: {response.status_code}")
                    if attempt < retries - 1:
                        wait_time = random.uniform(3, 5)
                        print(f"    ⏳ {wait_time:.1f}秒后重试...")
                        time.sleep(wait_time)
            except requests.exceptions.RequestException as e:
                print(f"    ⚠ 请求错误: {e}")
                if attempt < retries - 1:
                    wait_time = random.uniform(3, 5)
                    print(f"    ⏳ {wait_time:.1f}秒后重试...")
                    time.sleep(wait_time)
        
        return None
    
    def parse_movie_summary(self, html_content):
        """
        从电影详情页解析剧情简介
        :param html_content: HTML内容
        :return: 剧情简介文本
        """
        if not html_content:
            return ""
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 方法1: 查找 v:summary 标签
        summary_span = soup.find('span', property='v:summary')
        if summary_span:
            summary = summary_span.get_text().strip()
            summary = ' '.join(summary.split())  # 清理多余空白
            if summary and len(summary) > 10:
                return summary
        
        # 方法2: 查找 id="link-report" 下的所有文本
        link_report = soup.find('div', id='link-report')
        if link_report:
            # 尝试找到包含剧情的span或div
            for tag in link_report.find_all(['span', 'div', 'p']):
                text = tag.get_text().strip()
                text = ' '.join(text.split())
                if text and len(text) > 20 and '剧情' not in text and '简介' not in text:
                    return text
        
        # 方法3: 查找 class="indent" 的div
        indent_div = soup.find('div', class_='indent')
        if indent_div:
            summary = indent_div.get_text().strip()
            summary = ' '.join(summary.split())
            if summary and len(summary) > 20:
                return summary
        
        return "暂无剧情简介"
    
    def read_movies(self):
        """
        从CSV文件中读取电影信息
        :return: 电影信息列表
        """
        movies = []
        if not os.path.exists(self.input_csv):
            print(f"❌ 文件不存在: {self.input_csv}")
            return movies
        
        with open(self.input_csv, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                movies.append(row)
        
        print(f"✓ 已读取 {len(movies)} 部电影")
        return movies
    
    def load_processed_urls(self):
        """
        加载已处理的URL（断点续传）
        :return: 已处理的URL集合
        """
        processed = set()
        if os.path.exists(self.output_csv):
            with open(self.output_csv, 'r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if 'detail_url' in row:
                        processed.add(row['detail_url'])
        return processed
    
    def save_to_csv(self, movies, fieldnames):
        """
        保存数据到CSV文件
        """
        with open(self.output_csv, 'w', newline='', encoding='utf-8-sig') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(movies)
    
    def crawl_summaries(self, start_index=0, end_index=None, min_delay=1.0, max_delay=3.0):
        """
        爬取电影剧情简介
        :param start_index: 起始索引
        :param end_index: 结束索引（None表示全部）
        :param min_delay: 最小延迟时间（秒）
        :param max_delay: 最大延迟时间（秒）
        """
        print("="*80)
        print("开始爬取豆瓣电影剧情简介")
        print("="*80)
        print(f"输入文件: {self.input_csv}")
        print(f"输出文件: {self.output_csv}")
        print(f"延迟范围: {min_delay}-{max_delay} 秒（随机）")
        print("="*80)
        
        # 读取电影数据
        movies = self.read_movies()
        if not movies:
            print("❌ 没有电影数据可处理")
            return
        
        # 设置处理范围
        if end_index is None:
            end_index = len(movies)
        
        movies_to_process = movies[start_index:end_index]
        total = len(movies_to_process)
        
        print(f"\n处理范围: 第 {start_index+1} - {end_index} 部（共 {total} 部）\n")
        
        # 加载已处理的URL（断点续传）
        processed_urls = self.load_processed_urls()
        print(f"已处理: {len(processed_urls)} 部")
        print(f"待处理: {total - len([m for m in movies_to_process if m['detail_url'] in processed_urls])} 部\n")
        
        # 准备结果列表
        results = []
        
        # CSV字段
        fieldnames = ['rank', 'title', 'director_cast', 'year', 'region', 'genre', 
                      'rating', 'comment_count', 'detail_url', 'quote', 'plot_summary']
        
        for i, movie in enumerate(movies_to_process, start_index + 1):
            title = movie.get('title', '未知')
            detail_url = movie.get('detail_url', '')
            
            # 检查是否已处理
            if detail_url in processed_urls:
                print(f"[{i}/{len(movies)}] ⏭ 跳过（已处理）: 《{title}》")
                self.skip_count += 1
                # 仍然添加到结果中
                movie['plot_summary'] = "已处理"
                results.append(movie)
                continue
            
            print(f"[{i}/{len(movies)}] 正在爬取: 《{title}》")
            print(f"  URL: {detail_url}")
            
            if not detail_url:
                print(f"  ❌ 无详情页链接")
                movie['plot_summary'] = "无链接"
                results.append(movie)
                self.fail_count += 1
                continue
            
            # 获取详情页内容
            html_content = self.fetch_movie_detail(detail_url)
            
            if html_content:
                # 解析剧情简介
                summary = self.parse_movie_summary(html_content)
                
                if summary and summary != "暂无剧情简介":
                    print(f"  ✓ 成功获取剧情简介（{len(summary)}字）")
                    movie['plot_summary'] = summary
                    self.success_count += 1
                else:
                    print(f"  ⚠ 未找到剧情简介")
                    movie['plot_summary'] = "暂无剧情简介"
                    self.fail_count += 1
            else:
                print(f"  ❌ 获取详情页失败")
                movie['plot_summary'] = "获取失败"
                self.fail_count += 1
            
            results.append(movie)
            
            # 每处理10部电影保存一次（防止中断丢失数据）
            if i % 10 == 0 or i == len(movies):
                self.save_to_csv(results, fieldnames)
                print(f"  💾 已保存 {len(results)} 条数据到 {self.output_csv}\n")
            
            # 随机延迟（遵守爬虫协议）
            if i < len(movies):
                delay = random.uniform(min_delay, max_delay)
                print(f"  ⏳ 等待 {delay:.1f} 秒...\n")
                time.sleep(delay)
        
        # 最终保存
        self.save_to_csv(results, fieldnames)
        
        # 打印统计信息
        self.print_statistics(total)
    
    def print_statistics(self, total):
        """打印统计信息"""
        print("\n" + "="*80)
        print("爬取完成！统计信息：")
        print("="*80)
        print(f"  总处理数: {total} 部")
        print(f"  ✓ 成功: {self.success_count} 部")
        print(f"  ⚠ 失败/无简介: {self.fail_count} 部")
        print(f"  ⏭ 跳过（已处理）: {self.skip_count} 部")
        print(f"  成功率: {self.success_count/total*100:.1f}%")
        print("="*80)
        print(f"\n数据已保存到: {self.output_csv}")
        print(f"完成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)

def main():
    """主函数"""
    # 创建爬虫实例
    crawler = MovieSummaryCrawler(
        input_csv='douban_top250_detailed.csv',
        output_csv='douban_top250_with_summary.csv'
    )
    
    # 配置参数
    START_INDEX = 0      # 起始索引（0表示从头开始）
    END_INDEX = 5        # 结束索引（None表示全部，这里先测试5部）
    MIN_DELAY = 1.0      # 最小延迟（秒）
    MAX_DELAY = 3.0      # 最大延迟（秒）
    
    # 开始爬取
    crawler.crawl_summaries(
        start_index=START_INDEX,
        end_index=END_INDEX,
        min_delay=MIN_DELAY,
        max_delay=MAX_DELAY
    )

if __name__ == "__main__":
    main()
