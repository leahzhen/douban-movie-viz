"""
使用 Playwright 浏览器自动化爬取豆瓣电影剧情简介

Playwright 可以模拟真实浏览器行为，更好地处理：
- JavaScript 动态加载
- Cookie 和 Session
- 反爬虫机制
"""

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
import pandas as pd
import time
import random
from datetime import datetime

class DoubanPlaywrightCrawler:
    """使用 Playwright 的豆瓣电影爬虫"""
    
    def __init__(self, headless=True):
        """
        初始化爬虫
        :param headless: 是否无头模式（True=后台运行，False=显示浏览器窗口）
        """
        self.headless = headless
        self.movies_data = []
        self.success_count = 0
        self.fail_count = 0
        
    def crawl_with_playwright(self, urls_file='douban_top250_detailed.csv', 
                              output_file='douban_top250_with_playwright.csv',
                              start_index=0, end_index=None):
        """
        使用 Playwright 爬取剧情简介
        :param urls_file: 包含详情页URL的CSV文件
        :param output_file: 输出文件
        :param start_index: 起始索引
        :param end_index: 结束索引（None表示全部）
        """
        print("="*80)
        print("🎭 使用 Playwright 爬取豆瓣电影剧情简介")
        print("="*80)
        print(f"⏱ 开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🌐 浏览器模式: {'无头模式' if self.headless else '可见模式'}")
        print("="*80)
        
        # 读取电影数据
        print(f"\n📂 读取文件: {urls_file}")
        df = pd.read_csv(urls_file, encoding='utf-8-sig')
        
        # 设置处理范围
        if end_index is None:
            end_index = len(df)
        
        movies_to_process = df.iloc[start_index:end_index].to_dict('records')
        total = len(movies_to_process)
        
        print(f"✅ 共 {total} 部电影待处理")
        print(f"📊 处理范围: 第 {start_index+1} - {end_index} 部\n")
        
        # 启动 Playwright
        with sync_playwright() as p:
            # 启动浏览器
            print("🚀 正在启动浏览器...")
            browser = p.chromium.launch(
                headless=self.headless,
                args=[
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-dev-shm-usage',
                ]
            )
            
            # 创建浏览器上下文（模拟真实用户）
            context = browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                locale='zh-CN',
                timezone_id='Asia/Shanghai',
            )
            
            # 创建页面
            page = context.new_page()
            
            # 设置默认超时
            page.set_default_timeout(30000)  # 30秒
            
            print("✅ 浏览器启动成功！\n")
            
            start_time = time.time()
            last_report_time = start_time
            
            # 遍历每部电影
            for i, movie in enumerate(movies_to_process, start_index + 1):
                title = movie.get('title', '未知')
                detail_url = movie.get('detail_url', '')
                
                print(f"[{i}/{len(df)}] 《{title}》")
                
                if not detail_url:
                    print(f"  ❌ 无详情页链接")
                    movie['plot_summary'] = "无链接"
                    self.fail_count += 1
                    self.movies_data.append(movie)
                    continue
                
                try:
                    # 访问详情页
                    print(f"  🌐 正在访问...")
                    response = page.goto(detail_url, wait_until='domcontentloaded', timeout=30000)
                    
                    if response and response.status == 200:
                        # 等待页面加载完成
                        page.wait_for_load_state('networkidle', timeout=10000)
                        
                        # 额外等待以确保动态内容加载
                        time.sleep(random.uniform(1, 2))
                        
                        # 尝试多种方法提取剧情简介
                        summary = self.extract_summary(page)
                        
                        if summary and len(summary) > 20:
                            preview = summary[:80] + "..." if len(summary) > 80 else summary
                            print(f"  ✅ 成功（{len(summary)}字）")
                            print(f"  📝 {preview}")
                            movie['plot_summary'] = summary
                            self.success_count += 1
                        else:
                            print(f"  ⚠️  未找到剧情简介")
                            movie['plot_summary'] = "暂无剧情简介"
                            self.fail_count += 1
                    else:
                        print(f"  ❌ 页面访问失败")
                        movie['plot_summary'] = "访问失败"
                        self.fail_count += 1
                        
                except PlaywrightTimeout:
                    print(f"  ⏱️  超时")
                    movie['plot_summary'] = "超时"
                    self.fail_count += 1
                    
                except Exception as e:
                    print(f"  ❌ 错误: {str(e)[:50]}")
                    movie['plot_summary'] = f"错误: {str(e)[:30]}"
                    self.fail_count += 1
                
                self.movies_data.append(movie)
                
                # 随机延迟（遵守爬虫协议）
                if i < len(df):
                    delay = random.uniform(2.0, 4.0)  # Playwright可以稍微快一点
                    print(f"  ⏳ 等待 {delay:.1f} 秒...\n")
                    time.sleep(delay)
                
                # 进度播报（每1分钟或每20部电影）
                current_time = time.time()
                elapsed = current_time - start_time
                if elapsed - last_report_time >= 60 or i % 20 == 0:
                    progress = i / len(df) * 100
                    elapsed_min = elapsed / 60
                    remaining = (elapsed / i) * (len(df) - i) / 60 if i > 0 else 0
                    print(f"\n📊 进度播报:")
                    print(f"   已完成: {i}/{len(df)} ({progress:.1f}%)")
                    print(f"   已用时: {elapsed_min:.1f} 分钟")
                    print(f"   预计剩余: {remaining:.1f} 分钟")
                    print(f"   成功: {self.success_count} | 失败: {self.fail_count}\n")
                    last_report_time = current_time
            
            # 关闭浏览器
            print("\n🔒 正在关闭浏览器...")
            browser.close()
            print("✅ 浏览器已关闭\n")
        
        # 保存结果
        total_time = time.time() - start_time
        self.save_results(output_file, df)
        
        print(f"\n{'='*80}")
        print(f"✅ 爬取完成！")
        print(f"⏱ 总用时: {total_time/60:.1f} 分钟")
        print(f"📊 成功: {self.success_count} | 失败: {self.fail_count}")
        print(f"💾 结果已保存到: {output_file}")
        print(f"{'='*80}")
    
    def extract_summary(self, page):
        """
        从页面中提取剧情简介（多种策略）
        :param page: Playwright页面对象
        :return: 剧情简介文本
        """
        try:
            # 策略1: 查找 v:summary 标签
            summary = page.evaluate('''() => {
                const span = document.querySelector('span[property="v:summary"]');
                return span ? span.textContent.trim() : '';
            }''')
            
            if summary and len(summary) > 20:
                # 清理空白
                summary = ' '.join(summary.split())
                return summary
            
            # 策略2: 查找 id="link-report"
            summary = page.evaluate('''() => {
                const div = document.querySelector('#link-report');
                if (!div) return '';
                const spans = div.querySelectorAll('span');
                let longest = '';
                spans.forEach(span => {
                    const text = span.textContent.trim();
                    if (text.length > longest.length && text.length > 30) {
                        longest = text;
                    }
                });
                return longest;
            }''')
            
            if summary and len(summary) > 20:
                summary = ' '.join(summary.split())
                return summary
            
            # 策略3: 查找 class="indent"
            summary = page.evaluate('''() => {
                const div = document.querySelector('.indent');
                return div ? div.textContent.trim() : '';
            }''')
            
            if summary and len(summary) > 30:
                summary = ' '.join(summary.split())
                return summary
            
            return ""
            
        except Exception as e:
            print(f"    ⚠ 提取失败: {str(e)[:50]}")
            return ""
    
    def save_results(self, output_file, original_df):
        """
        保存结果为CSV文件（使用pandas）
        """
        print(f"\n💾 正在保存结果...")
        
        # 创建DataFrame
        df_result = pd.DataFrame(self.movies_data)
        
        # 确保字段顺序
        column_order = ['Title', 'Director', 'Cast', 'Genre', 'Rating', 'Plot-summary']
        
        # 映射字段名
        field_mapping = {
            'title': 'Title',
            'director_cast': 'Director',  # 需要进一步处理
            'genre': 'Genre',
            'rating': 'Rating',
            'plot_summary': 'Plot-summary'
        }
        
        # 重命名列
        df_result = df_result.rename(columns={k: v for k, v in field_mapping.items() if k in df_result.columns})
        
        # 处理 Director 和 Cast
        if 'director_cast' in df_result.columns:
            directors = []
            casts = []
            for dc in df_result['director_cast']:
                if pd.notna(dc) and '导演:' in str(dc):
                    parts = str(dc).split('主演:')
                    director = parts[0].replace('导演:', '').strip() if len(parts) > 0 else ''
                    cast = parts[1].strip() if len(parts) > 1 else ''
                    directors.append(director)
                    casts.append(cast)
                else:
                    directors.append('')
                    casts.append('')
            
            df_result['Director'] = directors
            df_result['Cast'] = casts
        
        # 选择需要的列
        available_columns = [col for col in column_order if col in df_result.columns]
        df_final = df_result[available_columns]
        
        # 保存为CSV
        df_final.to_csv(output_file, index=False, encoding='utf-8-sig')
        
        print(f"✅ 文件已保存: {output_file}")
        print(f"📊 共 {len(df_final)} 条记录")
        print(f"📋 字段: {', '.join(df_final.columns.tolist())}")
        
        # 统计信息
        has_summary = df_final['Plot-summary'].notna().sum() & (df_final['Plot-summary'] != '') & (df_final['Plot-summary'] != '暂无剧情简介')
        print(f"\n📈 统计:")
        print(f"   - 有剧情简介: {has_summary.sum()} 部")
        print(f"   - 成功率: {has_summary.sum()/len(df_final)*100:.1f}%")

def main():
    """主函数"""
    # 创建爬虫实例
    crawler = DoubanPlaywrightCrawler(headless=True)  # True=后台运行，False=显示浏览器
    
    # 配置参数
    START_INDEX = 0
    END_INDEX = 3  # 先测试3部
    
    # 开始爬取
    crawler.crawl_with_playwright(
        urls_file='douban_top250_detailed.csv',
        output_file='douban_top250_playwright_result.csv',
        start_index=START_INDEX,
        end_index=END_INDEX
    )

if __name__ == "__main__":
    main()
