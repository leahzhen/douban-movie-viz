import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import os
from datetime import datetime

class DoubanMovieCrawler:
    """豆瓣电影爬虫 - 使用pandas保存数据"""
    
    def __init__(self):
        self.session = requests.Session()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7',
            'Connection': 'keep-alive',
        }
        
        # 数据存储
        self.movies_data = []
        
        # 统计信息
        self.success_count = 0
        self.fail_count = 0
        
    def fetch_page(self, url, retries=2):
        """
        获取页面内容（带重试）
        """
        for attempt in range(retries):
            try:
                response = self.session.get(url, headers=self.headers, timeout=15)
                if response.status_code == 200:
                    return response.text
                else:
                    print(f"    ⚠ 状态码: {response.status_code}")
            except Exception as e:
                print(f"    ⚠ 错误: {str(e)[:50]}")
            
            if attempt < retries - 1:
                wait = random.uniform(3, 5)
                time.sleep(wait)
        
        return None
    
    def parse_top250_list(self, html_content):
        """
        解析Top250列表页，提取电影基本信息和详情页链接
        """
        if not html_content:
            return []
        
        soup = BeautifulSoup(html_content, 'html.parser')
        movies = []
        
        items = soup.find_all('div', class_='item')
        
        for item in items:
            try:
                movie = {}
                
                # 排名
                rank_elem = item.find('em')
                movie['rank'] = int(rank_elem.get_text()) if rank_elem else 0
                
                # 标题
                title_span = item.find('span', class_='title')
                movie['title'] = title_span.get_text().strip() if title_span else ""
                
                # 导演和主演
                bd_div = item.find('div', class_='bd')
                if bd_div:
                    p_tags = bd_div.find_all('p')
                    if p_tags:
                        info_text = p_tags[0].get_text().strip()
                        info_text = ' '.join(info_text.split())
                        
                        # 分离导演和主演
                        if '导演:' in info_text and '主演:' in info_text:
                            parts = info_text.split('主演:')
                            movie['director'] = parts[0].replace('导演:', '').strip()
                            movie['cast'] = parts[1].strip() if len(parts) > 1 else ""
                        elif '导演:' in info_text:
                            movie['director'] = info_text.replace('导演:', '').strip()
                            movie['cast'] = ""
                        else:
                            movie['director'] = ""
                            movie['cast'] = info_text
                    else:
                        movie['director'] = ""
                        movie['cast'] = ""
                else:
                    movie['director'] = ""
                    movie['cast'] = ""
                
                # 类型、年份、地区
                if bd_div:
                    p_tags = bd_div.find_all('p')
                    if p_tags:
                        br_tag = p_tags[0].find('br')
                        if br_tag and br_tag.next_sibling:
                            info_line = str(br_tag.next_sibling).strip()
                            parts = [p.strip() for p in info_line.split('/')]
                            
                            if len(parts) >= 3:
                                movie['year'] = parts[0]
                                movie['region'] = parts[1]
                                movie['genre'] = parts[2]
                            elif len(parts) == 2:
                                movie['year'] = parts[0]
                                movie['region'] = parts[1]
                                movie['genre'] = ""
                            else:
                                movie['year'] = ""
                                movie['region'] = ""
                                movie['genre'] = ""
                        else:
                            movie['year'] = ""
                            movie['region'] = ""
                            movie['genre'] = ""
                    else:
                        movie['year'] = ""
                        movie['region'] = ""
                        movie['genre'] = ""
                else:
                    movie['year'] = ""
                    movie['region'] = ""
                    movie['genre'] = ""
                
                # 评分
                rating_span = item.find('span', class_='rating_num')
                movie['rating'] = rating_span.get_text().strip() if rating_span else ""
                
                # 详情页链接
                hd_div = item.find('div', class_='hd')
                if hd_div:
                    link = hd_div.find('a')
                    if link and link.has_attr('href'):
                        movie['detail_url'] = link['href']
                    else:
                        movie['detail_url'] = ""
                else:
                    movie['detail_url'] = ""
                
                # 初始化剧情简介为空
                movie['plot_summary'] = ""
                
                movies.append(movie)
                
            except Exception as e:
                print(f"  ⚠ 解析电影时出错: {e}")
                continue
        
        return movies
    
    def parse_movie_summary(self, html_content):
        """
        从详情页解析剧情简介
        """
        if not html_content:
            return ""
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 策略1: v:summary标签
        summary_span = soup.find('span', property='v:summary')
        if summary_span:
            summary = summary_span.get_text().strip()
            summary = ' '.join(summary.split())
            if summary and len(summary) > 20:
                return summary
        
        # 策略2: link-report
        link_report = soup.find('div', id='link-report')
        if link_report:
            spans = link_report.find_all('span')
            longest = ""
            for span in spans:
                text = span.get_text().strip()
                text = ' '.join(text.split())
                if len(text) > len(longest) and len(text) > 30:
                    longest = text
            if longest:
                return longest
        
        # 策略3: indent类
        indent_div = soup.find('div', class_='indent')
        if indent_div:
            summary = indent_div.get_text().strip()
            summary = ' '.join(summary.split())
            if summary and len(summary) > 30:
                return summary
        
        return ""
    
    def crawl_all_movies(self):
        """
        爬取全部250部电影的信息和剧情简介
        """
        print("="*80)
        print("🎬 豆瓣电影Top250完整爬虫（使用pandas保存）")
        print("="*80)
        print(f"⏱ 开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)
        
        # 第1步：爬取Top250列表页，获取所有电影的基本信息和详情页链接
        print("\n📋 第1步：爬取Top250列表页...")
        all_movies = []
        total_pages = 10
        
        for page in range(total_pages):
            start = page * 25
            url = f"https://movie.douban.com/top250?start={start}&filter="
            
            print(f"\n[{page+1}/{total_pages}] 正在爬取第 {start+1}-{start+25} 部电影...")
            
            html = self.fetch_page(url)
            if html:
                movies = self.parse_top250_list(html)
                if movies:
                    all_movies.extend(movies)
                    print(f"  ✓ 成功解析 {len(movies)} 部电影")
                else:
                    print(f"  ✗ 未能解析到电影")
            else:
                print(f"  ✗ 获取页面失败")
            
            # 随机延迟
            if page < total_pages - 1:
                delay = random.uniform(1.5, 2.5)
                time.sleep(delay)
        
        print(f"\n✅ 列表页爬取完成！共获取 {len(all_movies)} 部电影")
        
        # 第2步：遍历详情页，爬取剧情简介
        print(f"\n📖 第2步：爬取剧情简介（共{len(all_movies)}部）...")
        print(f"⏱ 预计耗时: 约{len(all_movies)*2/60:.0f}-{len(all_movies)*3/60:.0f}分钟\n")
        
        start_time = time.time()
        last_report_time = start_time
        
        for i, movie in enumerate(all_movies, 1):
            title = movie.get('title', '未知')
            detail_url = movie.get('detail_url', '')
            
            print(f"[{i}/{len(all_movies)}] 《{title}》")
            
            if detail_url:
                # 获取详情页
                detail_html = self.fetch_page(detail_url)
                
                if detail_html:
                    summary = self.parse_movie_summary(detail_html)
                    if summary:
                        movie['plot_summary'] = summary
                        print(f"  ✓ 成功（{len(summary)}字）")
                        self.success_count += 1
                    else:
                        movie['plot_summary'] = "暂无剧情简介"
                        print(f"  ⚠ 未找到简介")
                        self.fail_count += 1
                else:
                    movie['plot_summary'] = "获取失败"
                    print(f"  ✗ 获取失败")
                    self.fail_count += 1
            else:
                movie['plot_summary'] = "无链接"
                print(f"  ✗ 无链接")
                self.fail_count += 1
            
            # 随机延迟（遵守爬虫协议）
            if i < len(all_movies):
                delay = random.uniform(1.0, 3.0)
                time.sleep(delay)
            
            # 进度播报（每1分钟或每30部电影）
            current_time = time.time()
            elapsed = current_time - start_time
            if elapsed - last_report_time >= 60 or i % 30 == 0:
                progress = i / len(all_movies) * 100
                elapsed_min = elapsed / 60
                remaining = (elapsed / i) * (len(all_movies) - i) / 60 if i > 0 else 0
                print(f"\n📊 进度播报:")
                print(f"   已完成: {i}/{len(all_movies)} ({progress:.1f}%)")
                print(f"   已用时: {elapsed_min:.1f} 分钟")
                print(f"   预计剩余: {remaining:.1f} 分钟")
                print(f"   成功: {self.success_count} | 失败: {self.fail_count}\n")
                last_report_time = current_time
        
        # 保存数据
        self.movies_data = all_movies
        
        total_time = time.time() - start_time
        print(f"\n{'='*80}")
        print(f"✅ 爬取完成！")
        print(f"⏱ 总用时: {total_time/60:.1f} 分钟")
        print(f"📊 成功: {self.success_count} | 失败: {self.fail_count}")
        print(f"{'='*80}")
    
    def save_to_csv_pandas(self, filename='douban_top250_final.csv'):
        """
        使用pandas保存数据为CSV文件
        字段: Title, Director, Cast, Genre, Rating, Plot-summary
        """
        if not self.movies_data:
            print("❌ 没有数据可保存")
            return False
        
        print(f"\n💾 正在使用pandas保存数据...")
        
        # 准备数据，只保留需要的字段
        data_for_csv = []
        for movie in self.movies_data:
            row = {
                'Title': movie.get('title', ''),
                'Director': movie.get('director', ''),
                'Cast': movie.get('cast', ''),
                'Genre': movie.get('genre', ''),
                'Rating': movie.get('rating', ''),
                'Plot-summary': movie.get('plot_summary', '')
            }
            data_for_csv.append(row)
        
        # 创建DataFrame
        df = pd.DataFrame(data_for_csv)
        
        # 保存为CSV，UTF-8编码
        try:
            df.to_csv(filename, index=False, encoding='utf-8-sig')
            print(f"✅ 数据已成功保存到: {filename}")
            print(f"📊 共保存 {len(df)} 条记录")
            print(f"📝 字段: {', '.join(df.columns.tolist())}")
            
            # 显示统计信息
            print(f"\n📈 数据统计:")
            print(f"   - 有剧情简介的电影: {df[df['Plot-summary'].notna() & (df['Plot-summary'] != '') & (df['Plot-summary'] != '暂无剧情简介')].shape[0]} 部")
            print(f"   - 平均评分: {pd.to_numeric(df['Rating'], errors='coerce').mean():.2f}")
            print(f"   - 评分范围: {pd.to_numeric(df['Rating'], errors='coerce').min():.1f} - {pd.to_numeric(df['Rating'], errors='coerce').max():.1f}")
            
            return True
        except Exception as e:
            print(f"❌ 保存失败: {e}")
            return False
    
    def display_sample(self, num=5):
        """
        显示前几部电影的示例
        """
        if not self.movies_data:
            print("没有数据可显示")
            return
        
        print(f"\n📋 前{num}部电影示例:")
        print("="*80)
        
        for i, movie in enumerate(self.movies_data[:num], 1):
            print(f"\n{i}. 《{movie.get('title', '未知')}》")
            print(f"   导演: {movie.get('director', 'N/A')[:60]}")
            print(f"   主演: {movie.get('cast', 'N/A')[:60]}")
            print(f"   类型: {movie.get('genre', 'N/A')}")
            print(f"   评分: {movie.get('rating', 'N/A')}")
            summary = movie.get('plot_summary', '')
            if summary and len(summary) > 100:
                print(f"   简介: {summary[:100]}...")
            else:
                print(f"   简介: {summary}")

def main():
    """主函数"""
    # 创建爬虫实例
    crawler = DoubanMovieCrawler()
    
    # 爬取全部250部电影
    crawler.crawl_all_movies()
    
    # 显示示例
    crawler.display_sample(5)
    
    # 使用pandas保存为CSV
    crawler.save_to_csv_pandas('douban_top250_final.csv')
    
    print(f"\n{'='*80}")
    print(f"🎉 全部完成！")
    print(f"📁 输出文件: douban_top250_final.csv")
    print(f"📝 编码格式: UTF-8")
    print(f"📊 字段: Title, Director, Cast, Genre, Rating, Plot-summary")
    print(f"{'='*80}")

if __name__ == "__main__":
    main()
