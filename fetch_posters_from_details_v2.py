"""
从豆瓣电影详情页抓取电影海报URL (使用Session和Cookie)
读取 douban_top250_with_summary.csv，访问每部电影的详情页，提取海报URL
"""

import pandas as pd
import requests
from bs4 import BeautifulSoup
import time
import random


# 豆瓣Cookie - 需要从浏览器中获取并替换
# 在浏览器中登录豆瓣后,F12打开开发者工具,从Network标签页复制Cookie
DOUBAN_COOKIE = ''  # 在这里填入你的Cookie


def fetch_poster_from_detail(detail_url, session=None):
    """
    从电影详情页提取海报URL
    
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
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Cache-Control': 'max-age=0',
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
        # 豆瓣电影详情页的海报通常在 id="mainpic" 的div中
        mainpic = soup.find('div', id='mainpic')
        if mainpic:
            img_tag = mainpic.find('img')
            if img_tag and img_tag.get('src'):
                poster_url = img_tag['src']
                return poster_url
        
        # 备用方案：查找所有包含poster的图片
        all_images = soup.find_all('img')
        for img in all_images:
            src = img.get('src', '')
            if 'poster' in src or 'ratio_poster' in src:
                return src
        
        return None
        
    except Exception as e:
        return None


def crawl_movie_posters(input_csv='douban_top250_with_summary.csv', 
                        output_csv='end/douban_top250_with_posters.csv',
                        use_cookie=False):
    """
    抓取所有电影的海报URL
    
    Args:
        input_csv: 输入CSV文件路径
        output_csv: 输出CSV文件路径
        use_cookie: 是否使用Cookie
    """
    print("=" * 60)
    print("开始抓取豆瓣电影海报...")
    print("=" * 60)
    
    # 读取CSV文件
    print(f"\n正在读取文件: {input_csv}")
    df = pd.read_csv(input_csv, encoding='utf-8')
    print(f"✓ 已加载 {len(df)} 部电影的数据")
    
    # 检查是否已有poster_url列
    if 'poster_url' in df.columns:
        print("⚠️  检测到已有poster_url列，将更新现有数据")
    else:
        df['poster_url'] = None
    
    # 创建session（如果使用Cookie）
    session = None
    if use_cookie and DOUBAN_COOKIE:
        session = requests.Session()
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        })
        # 设置Cookie
        cookie_dict = {}
        for item in DOUBAN_COOKIE.split(';'):
            if '=' in item:
                key, value = item.strip().split('=', 1)
                cookie_dict[key] = value
        session.cookies.update(cookie_dict)
        print("✓ 已配置Cookie")
    else:
        print("⚠️  未配置Cookie，可能会遇到反爬虫限制")
        print("   建议在代码中填入DOUBAN_COOKIE变量")
    
    # 统计需要抓取的電影数量
    total_movies = len(df)
    success_count = 0
    fail_count = 0
    
    print(f"\n开始抓取海报 (共 {total_movies} 部电影)...")
    print("-" * 60)
    
    for idx, row in df.iterrows():
        rank = int(row['rank'])
        title = row['title']
        detail_url = row['detail_url']
        
        print(f"[{idx + 1}/{total_movies}] #{rank} {title}", end="")
        
        # 如果已经有海报URL且不为空，跳过
        if pd.notna(row.get('poster_url')) and row['poster_url'] != '':
            print(" - 已有海报，跳过")
            success_count += 1
            continue
        
        # 抓取海报
        poster_url = fetch_poster_from_detail(detail_url, session)
        
        if poster_url:
            df.at[idx, 'poster_url'] = poster_url
            print(f" - ✓ 成功")
            success_count += 1
        else:
            print(f" - ✗ 失败")
            fail_count += 1
        
        # 随机延时，避免被封
        delay = random.uniform(2.0, 4.0)
        time.sleep(delay)
        
        # 每10部电影显示一次进度统计
        if (idx + 1) % 10 == 0:
            print(f"\n--- 进度: {idx + 1}/{total_movies}, 成功: {success_count}, 失败: {fail_count} ---\n")
    
    print("\n" + "=" * 60)
    print("抓取完成!")
    print("=" * 60)
    print(f"总计: {total_movies} 部电影")
    print(f"成功: {success_count} 部")
    print(f"失败: {fail_count} 部")
    print(f"成功率: {success_count / total_movies * 100:.1f}%")
    
    # 保存结果
    print(f"\n正在保存到: {output_csv}")
    df.to_csv(output_csv, index=False, encoding='utf-8-sig')
    print("✓ 保存成功!")
    
    # 显示示例
    print("\n海报URL示例 (前5部):")
    print("-" * 60)
    for _, row in df.head(5).iterrows():
        status = "✓" if pd.notna(row.get('poster_url')) and row['poster_url'] != '' else "✗"
        poster = row.get('poster_url', 'N/A')
        if poster and len(str(poster)) > 60:
            poster = str(poster)[:60] + "..."
        print(f"  {status} #{int(row['rank'])} {row['title']}")
        print(f"     {poster}")
    
    return output_csv


if __name__ == '__main__':
    import sys
    
    # 检查是否使用Cookie
    use_cookie = '--cookie' in sys.argv
    
    try:
        output_file = crawl_movie_posters(use_cookie=use_cookie)
        print(f"\n🎉 任务完成！海报数据已保存到: {output_file}")
    except KeyboardInterrupt:
        print("\n\n⚠️  用户中断操作")
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
