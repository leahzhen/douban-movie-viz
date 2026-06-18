import requests
from bs4 import BeautifulSoup
import csv
import time
import random
import os
from datetime import datetime

class MovieSummaryCrawler:
    """电影剧情简介爬虫类 - 支持断点续传和随机延时"""
    
    def __init__(self, input_csv='douban_top250_detailed.csv', output_csv='douban_top250_with_summary.csv'):
        self.input_csv = input_csv
        self.output_csv = output_csv
        self.session = requests.Session()
        
        # 设置请求头（模拟真实浏览器）
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Cache-Control': 'max-age=0',
        }
        
        # 统计信息
        self.success_count = 0
        self.fail_count = 0
        self.skip_count = 0
        
    def fetch_movie_detail(self, detail_url, retries=2):
        """
        获取电影详情页内容（带重试机制）
        :param detail_url: 电影详情页URL
        :param retries: 重试次数
        :return: HTML内容或None
        """
        for attempt in range(retries):
            try:
                print(f"    🌐 正在请求...")
                response = self.session.get(detail_url, headers=self.headers, timeout=15)
                
                if response.status_code == 200:
                    # 检查是否被重定向到登录页
                    if 'login' in response.url.lower():
                        print(f"    ⚠ 需要登录才能访问")
                        return None
                    return response.text
                    
                elif response.status_code == 403:
                    print(f"    ⚠ 访问被拒绝(403)，可能需要登录或使用Cookie")
                    return None
                    
                elif response.status_code == 404:
                    print(f"    ⚠ 页面不存在(404)")
                    return None
                    
                else:
                    print(f"    ⚠ 请求失败，状态码: {response.status_code}")
                    
            except requests.exceptions.Timeout:
                print(f"    ⚠ 请求超时")
            except requests.exceptions.ConnectionError:
                print(f"    ⚠ 连接错误")
            except requests.exceptions.RequestException as e:
                print(f"    ⚠ 请求异常: {str(e)[:50]}")
            
            # 重试前等待
            if attempt < retries - 1:
                wait_time = random.uniform(3, 5)
                print(f"    ⏳ {wait_time:.1f}秒后重试 ({attempt+1}/{retries})...")
                time.sleep(wait_time)
        
        return None
    
    def parse_movie_summary(self, html_content):
        """
        从电影详情页解析剧情简介（多种策略）
        :param html_content: HTML内容
        :return: 剧情简介文本
        """
        if not html_content:
            return ""
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 策略1: 查找 v:summary 标签（标准方式）
        summary_span = soup.find('span', property='v:summary')
        if summary_span:
            summary = summary_span.get_text().strip()
            summary = ' '.join(summary.split())  # 清理多余空白
            if summary and len(summary) > 20:
                return summary
        
        # 策略2: 查找 id="link-report" 下的内容
        link_report = soup.find('div', id='link-report')
        if link_report:
            # 查找所有span，找到最长的文本
            spans = link_report.find_all('span')
            longest_text = ""
            for span in spans:
                text = span.get_text().strip()
                text = ' '.join(text.split())
                if len(text) > len(longest_text) and len(text) > 30:
                    longest_text = text
            
            if longest_text:
                return longest_text
        
        # 策略3: 查找 class="indent" 的div
        indent_div = soup.find('div', class_='indent')
        if indent_div:
            summary = indent_div.get_text().strip()
            summary = ' '.join(summary.split())
            if summary and len(summary) > 30:
                return summary
        
        # 策略4: 查找包含"剧情简介"或"剧情介绍"的段落
        for p_tag in soup.find_all('p'):
            text = p_tag.get_text().strip()
            if ('剧情简介' in text or '剧情介绍' in text or '故事简介' in text) and len(text) > 30:
                text = ' '.join(text.split())
                return text
        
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
        加载已处理的URL（断点续传功能）
        :return: 已处理的URL集合
        """
        processed = set()
        if os.path.exists(self.output_csv):
            try:
                with open(self.output_csv, 'r', encoding='utf-8-sig') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        if 'detail_url' in row and row['detail_url']:
                            processed.add(row['detail_url'])
            except Exception as e:
                print(f"⚠ 读取已处理记录时出错: {e}")
        return processed
    
    def save_to_csv(self, movies, fieldnames):
        """
        保存数据到CSV文件
        """
        try:
            with open(self.output_csv, 'w', newline='', encoding='utf-8-sig') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(movies)
            return True
        except Exception as e:
            print(f"❌ 保存文件失败: {e}")
            return False
    
    def crawl_summaries(self, start_index=0, end_index=None, min_delay=1.0, max_delay=3.0):
        """
        爬取电影剧情简介
        :param start_index: 起始索引（从0开始）
        :param end_index: 结束索引（None表示全部）
        :param min_delay: 最小延迟时间（秒）
        :param max_delay: 最大延迟时间（秒）
        """
        print("="*80)
        print("🎬 豆瓣电影剧情简介爬虫")
        print("="*80)
        print(f"📂 输入文件: {self.input_csv}")
        print(f"💾 输出文件: {self.output_csv}")
        print(f"⏱  延迟范围: {min_delay}-{max_delay} 秒（随机）")
        print(f"🔄 支持断点续传")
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
        
        print(f"\n📊 处理范围: 第 {start_index+1} - {end_index} 部（共 {total} 部）\n")
        
        # 加载已处理的URL（断点续传）
        processed_urls = self.load_processed_urls()
        pending_count = total - len([m for m in movies_to_process if m.get('detail_url', '') in processed_urls])
        
        print(f"✅ 已处理: {len(processed_urls)} 部")
        print(f"⏳ 待处理: {pending_count} 部\n")
        
        # CSV字段（添加plot_summary字段）
        fieldnames = ['rank', 'title', 'director_cast', 'year', 'region', 'genre', 
                      'rating', 'comment_count', 'detail_url', 'quote', 'plot_summary']
        
        # 如果输出文件已存在，先读取已有的结果
        results = []
        if os.path.exists(self.output_csv):
            try:
                with open(self.output_csv, 'r', encoding='utf-8-sig') as f:
                    reader = csv.DictReader(f)
                    results = list(reader)
                print(f"📄 已加载 {len(results)} 条已有数据\n")
            except:
                pass
        
        # 开始爬取
        for i, movie in enumerate(movies_to_process, start_index + 1):
            title = movie.get('title', '未知')
            detail_url = movie.get('detail_url', '')
            
            # 检查是否已处理
            if detail_url in processed_urls:
                print(f"[{i}/{len(movies)}] ⏭ 跳过（已处理）: 《{title}》")
                self.skip_count += 1
                
                # 如果results中还没有这条记录，添加进去
                if not any(r.get('detail_url') == detail_url for r in results):
                    if 'plot_summary' not in movie:
                        movie['plot_summary'] = "已处理"
                    results.append(movie)
                continue
            
            print(f"\n[{i}/{len(movies)}] 🎯 正在爬取: 《{title}》")
            print(f"  🔗 URL: {detail_url}")
            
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
                    preview = summary[:100] + "..." if len(summary) > 100 else summary
                    print(f"  ✅ 成功获取剧情简介（{len(summary)}字）")
                    print(f"  📝 预览: {preview}")
                    movie['plot_summary'] = summary
                    self.success_count += 1
                else:
                    print(f"  ⚠️  未找到剧情简介")
                    movie['plot_summary'] = "暂无剧情简介"
                    self.fail_count += 1
            else:
                print(f"  ❌ 获取详情页失败")
                movie['plot_summary'] = "获取失败"
                self.fail_count += 1
            
            results.append(movie)
            
            # 每处理10部电影或最后一部时保存一次（防止中断丢失数据）
            if i % 10 == 0 or i == len(movies):
                if self.save_to_csv(results, fieldnames):
                    print(f"\n  💾 已保存 {len(results)} 条数据到 {self.output_csv}")
            
            # 随机延迟（遵守爬虫协议，避免对服务器造成压力）
            if i < len(movies):
                delay = random.uniform(min_delay, max_delay)
                print(f"  ⏳ 等待 {delay:.1f} 秒...\n")
                time.sleep(delay)
        
        # 最终保存
        if self.save_to_csv(results, fieldnames):
            print(f"\n💾 最终数据已保存到: {self.output_csv}")
        
        # 打印统计信息
        self.print_statistics(total)
    
    def print_statistics(self, total):
        """打印统计信息"""
        print("\n" + "="*80)
        print("📊 爬取完成！统计信息：")
        print("="*80)
        print(f"  总处理数: {total} 部")
        print(f"  ✅ 成功: {self.success_count} 部")
        print(f"  ⚠️  失败/无简介: {self.fail_count} 部")
        print(f"  ⏭ 跳过（已处理）: {self.skip_count} 部")
        if total > 0:
            print(f"  成功率: {self.success_count/total*100:.1f}%")
        print("="*80)
        print(f"\n💾 数据已保存到: {self.output_csv}")
        print(f"🕐 完成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)
        
        # 提供后续建议
        if self.success_count == 0:
            print("\n💡 提示：")
            print("  - 豆瓣详情页可能需要登录才能查看完整剧情简介")
            print("  - 建议在headers中添加Cookie信息")
            print("  - 或使用Selenium模拟浏览器访问")
            print("  - 示例: headers['Cookie'] = 'your_cookie_here'")

def main():
    """主函数"""
    # 创建爬虫实例
    crawler = MovieSummaryCrawler(
        input_csv='douban_top250_detailed.csv',
        output_csv='douban_top250_with_summary.csv'
    )
    
    # ==================== 配置参数 ====================
    START_INDEX = 0      # 起始索引（0表示从头开始）
    END_INDEX = None     # 结束索引（None表示全部250部）
    MIN_DELAY = 1.0      # 最小延迟（秒）- 遵守爬虫协议
    MAX_DELAY = 3.0      # 最大延迟（秒）- 避免服务器压力
    # ================================================
    
    # 开始爬取
    crawler.crawl_summaries(
        start_index=START_INDEX,
        end_index=END_INDEX,
        min_delay=MIN_DELAY,
        max_delay=MAX_DELAY
    )

if __name__ == "__main__":
    main()
