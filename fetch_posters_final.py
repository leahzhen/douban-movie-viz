"""
从豆瓣电影详情页抓取电影海报URL
使用本地HTML文件 + 在线请求结合的方式

策略:
1. 首先尝试从本地HTML文件中提取海报(如果有)
2. 对于没有的电影,尝试访问在线页面(需要Cookie)
3. 如果都失败,保留为空
"""

import pandas as pd
import requests
from bs4 import BeautifulSoup
import time
import random
import os
import glob


def extract_posters_from_local_html():
    """
    从本地HTML文件中提取电影海报URL
    
    Returns:
        dict: {电影标题: 海报URL}
    """
    print("\n正在从本地HTML文件中提取海报...")
    
    poster_dict = {}
    html_files = glob.glob('豆瓣电影 Top 250*.html')
    
    if not html_files:
        print("  未找到本地HTML文件")
        return poster_dict
    
    print(f"  找到 {len(html_files)} 个HTML文件")
    
    for html_file in html_files:
        try:
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            soup = BeautifulSoup(content, 'html.parser')
            
            # 查找所有电影项
            items = soup.find_all('div', class_='item')
            
            for item in items:
                try:
                    # 获取电影标题
                    title_elem = item.find('span', class_='title')
                    if not title_elem:
                        continue
                    title = title_elem.get_text().strip()
                    
                    # 获取海报URL
                    pic_div = item.find('div', class_='pic')
                    if pic_div:
                        img_tag = pic_div.find('img')
                        if img_tag and img_tag.get('src'):
                            poster_url = img_tag['src']
                            poster_dict[title] = poster_url
                except Exception as e:
                    continue
            
            print(f"  ✓ 已处理: {html_file}")
            
        except Exception as e:
            print(f"  ✗ 处理失败 {html_file}: {e}")
    
    print(f"  共提取到 {len(poster_dict)} 部电影的海报")
    return poster_dict


def fetch_poster_from_online(detail_url, session=None):
    """
    从在线详情页提取海报URL
    
    Args:
        detail_url: 电影详情页URL
        session: requests Session对象
        
    Returns:
        str: 海报URL，如果提取失败返回None
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'Accept-Language': 'zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7',
        'Connection': 'keep-alive',
    }
    
    try:
        if session:
            response = session.get(detail_url, headers=headers, timeout=15)
        else:
            response = requests.get(detail_url, headers=headers, timeout=15)
        
        response.raise_for_status()
        response.encoding = 'utf-8'
        
        # 检查响应内容是否正常
        if len(response.text) < 5000:
            return None
        
        # 检查是否被重定向到安全验证页
        if 'sec.douban.com' in response.url or 'accounts.douban.com' in response.url:
            return None
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 查找海报图片
        mainpic = soup.find('div', id='mainpic')
        if mainpic:
            img_tag = mainpic.find('img')
            if img_tag and img_tag.get('src'):
                return img_tag['src']
        
        # 备用方案
        all_images = soup.find_all('img')
        for img in all_images:
            src = img.get('src', '')
            if 'poster' in src or 'ratio_poster' in src:
                return src
        
        return None
        
    except Exception as e:
        return None


def crawl_movie_posters(input_csv='douban_top250_with_summary.csv', 
                        output_csv='end/douban_top250_with_posters.csv'):
    """
    抓取所有电影的海报URL
    """
    print("=" * 70)
    print("开始抓取豆瓣电影海报...")
    print("=" * 70)
    
    # 读取CSV文件
    print(f"\n[步骤1] 正在读取文件: {input_csv}")
    df = pd.read_csv(input_csv, encoding='utf-8')
    print(f"✓ 已加载 {len(df)} 部电影的数据")
    
    # 初始化poster_url列
    df['poster_url'] = None
    
    # 步骤1: 从本地HTML提取海报
    print("\n[步骤2] 从本地HTML文件提取海报...")
    local_posters = extract_posters_from_local_html()
    
    # 应用本地提取的海报
    matched_count = 0
    for idx, row in df.iterrows():
        title = row['title']
        if title in local_posters:
            df.at[idx, 'poster_url'] = local_posters[title]
            matched_count += 1
    
    print(f"✓ 从本地HTML匹配到 {matched_count} 部电影的海报")
    
    # 统计还需要抓取的電影
    remaining = df[df['poster_url'].isna()]
    remaining_count = len(remaining)
    
    print(f"\n[步骤3] 还有 {remaining_count} 部电影需要在线抓取")
    
    if remaining_count > 0:
        print("\n注意: 在线抓取需要豆瓣Cookie才能成功")
        print("如果没有Cookie,这些电影的海报将为空")
        print("你可以稍后手动添加Cookie并重新运行脚本\n")
        
        # 询问用户是否继续在线抓取
        choice = input("是否尝试在线抓取? (y/n, 默认n): ").strip().lower()
        
        if choice == 'y':
            # 创建session（如果用户提供Cookie）
            cookie_input = input("请输入豆瓣Cookie (可选,直接回车跳过): ").strip()
            
            session = None
            if cookie_input:
                session = requests.Session()
                session.headers.update({
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                })
                # 解析Cookie
                cookie_dict = {}
                for item in cookie_input.split(';'):
                    if '=' in item:
                        key, value = item.strip().split('=', 1)
                        cookie_dict[key] = value
                session.cookies.update(cookie_dict)
                print("✓ 已配置Cookie")
            
            success_count = 0
            fail_count = 0
            
            print(f"\n开始在线抓取 ({remaining_count} 部电影)...")
            print("-" * 70)
            
            for idx, row in remaining.iterrows():
                rank = int(row['rank'])
                title = row['title']
                detail_url = row['detail_url']
                
                print(f"[{success_count + fail_count + 1}/{remaining_count}] #{rank} {title}", end="")
                
                poster_url = fetch_poster_from_online(detail_url, session)
                
                if poster_url:
                    df.at[idx, 'poster_url'] = poster_url
                    print(f" - ✓ 成功")
                    success_count += 1
                else:
                    print(f" - ✗ 失败")
                    fail_count += 1
                
                # 随机延时
                delay = random.uniform(2.0, 4.0)
                time.sleep(delay)
                
                # 每10部显示进度
                if (success_count + fail_count) % 10 == 0:
                    print(f"\n--- 进度: {success_count + fail_count}/{remaining_count}, "
                          f"成功: {success_count}, 失败: {fail_count} ---\n")
            
            print(f"\n在线抓取完成: 成功 {success_count}, 失败 {fail_count}")
    
    # 保存结果
    print("\n" + "=" * 70)
    print("正在保存结果...")
    print("=" * 70)
    
    print(f"\n保存到: {output_csv}")
    df.to_csv(output_csv, index=False, encoding='utf-8-sig')
    print("✓ 保存成功!")
    
    # 统计结果
    total = len(df)
    has_poster = df['poster_url'].notna().sum()
    no_poster = total - has_poster
    
    print(f"\n{'=' * 70}")
    print("最终统计:")
    print(f"{'=' * 70}")
    print(f"总计电影数: {total}")
    print(f"有海报: {has_poster} ({has_poster/total*100:.1f}%)")
    print(f"无海报: {no_poster} ({no_poster/total*100:.1f}%)")
    
    # 显示示例
    print(f"\n海报URL示例 (前5部):")
    print("-" * 70)
    for _, row in df.head(5).iterrows():
        status = "✓" if pd.notna(row.get('poster_url')) and row['poster_url'] != '' else "✗"
        poster = row.get('poster_url', 'N/A')
        if poster and len(str(poster)) > 60:
            poster = str(poster)[:60] + "..."
        print(f"  {status} #{int(row['rank'])} {row['title']}")
        print(f"     {poster}")
    
    return output_csv


if __name__ == '__main__':
    try:
        output_file = crawl_movie_posters()
        print(f"\n🎉 任务完成！海报数据已保存到: {output_file}")
    except KeyboardInterrupt:
        print("\n\n⚠️  用户中断操作")
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
