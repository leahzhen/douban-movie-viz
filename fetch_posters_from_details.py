"""
从豆瓣电影详情页抓取电影海报URL
读取 douban_top250_with_summary.csv，访问每部电影的详情页，提取海报URL
"""

import pandas as pd
import requests
from bs4 import BeautifulSoup
import time
import random


def fetch_poster_from_detail(detail_url, debug=False):
    """
    从电影详情页提取海报URL
    
    Args:
        detail_url: 电影详情页URL
        debug: 是否显示调试信息
        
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
        'sec-ch-ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Sec-Fetch-User': '?1',
    }
    
    try:
        if debug:
            print(f"    正在请求: {detail_url}")
        
        response = requests.get(detail_url, headers=headers, timeout=15)
        
        if debug:
            print(f"    状态码: {response.status_code}")
            print(f"    响应长度: {len(response.text)} 字节")
        
        response.raise_for_status()
        response.encoding = 'utf-8'
        
        # 检查响应内容是否正常
        if len(response.text) < 1000:
            if debug:
                print(f"    [警告] 响应内容过短 ({len(response.text)} 字节)")
                print(f"    响应预览: {response.text[:500]}")
            return None
        
        # 检查是否被重定向到登录页或错误页
        if 'accounts.douban.com' in response.url or 'seajs' not in response.text:
            if debug:
                print(f"    [警告] 可能被重定向或反爬")
                print(f"    最终URL: {response.url}")
            return None
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 查找海报图片
        # 豆瓣电影详情页的海报通常在 id="mainpic" 的div中
        mainpic = soup.find('div', id='mainpic')
        if mainpic:
            if debug:
                print(f"    找到 mainpic div")
            img_tag = mainpic.find('img')
            if img_tag and img_tag.get('src'):
                poster_url = img_tag['src']
                if debug:
                    print(f"    找到海报: {poster_url}")
                return poster_url
        
        # 备用方案：查找所有包含poster的图片
        all_images = soup.find_all('img')
        for img in all_images:
            src = img.get('src', '')
            if 'poster' in src or 'ratio_poster' in src:
                if debug:
                    print(f"    找到备用海报: {src}")
                return src
        
        if debug:
            print(f"    [警告] 未找到海报图片")
        return None
        
    except requests.exceptions.HTTPError as e:
        if debug:
            print(f"    [HTTP错误] {e.response.status_code}")
        return None
    except requests.exceptions.ConnectionError as e:
        if debug:
            print(f"    [连接错误] {str(e)[:50]}")
        return None
    except requests.exceptions.Timeout as e:
        if debug:
            print(f"    [超时错误] 请求超时")
        return None
    except Exception as e:
        if debug:
            print(f"    [异常] {type(e).__name__}: {str(e)[:80]}")
        return None


def crawl_movie_posters(input_csv='douban_top250_with_summary.csv', 
                        output_csv='end/douban_top250_with_posters.csv'):
    """
    抓取所有电影的海报URL
    
    Args:
        input_csv: 输入CSV文件路径
        output_csv: 输出CSV文件路径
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
        poster_url = fetch_poster_from_detail(detail_url)
        
        if poster_url:
            df.at[idx, 'poster_url'] = poster_url
            print(f" - ✓ 成功")
            success_count += 1
        else:
            print(f" - ✗ 失败")
            fail_count += 1
        
        # 随机延时，避免被封
        delay = random.uniform(1.5, 3.0)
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


def test_single_movie():
    """测试单部电影的海报抓取"""
    test_url = "https://movie.douban.com/subject/1292052/"
    print("测试URL:", test_url)
    poster = fetch_poster_from_detail(test_url, debug=True)
    if poster:
        print(f"\n✓ 成功获取海报: {poster}")
    else:
        print(f"\n✗ 未能获取海报")


if __name__ == '__main__':
    import sys
    
    # 如果命令行参数有 --test，则运行测试模式
    if len(sys.argv) > 1 and sys.argv[1] == '--test':
        test_single_movie()
    else:
        try:
            output_file = crawl_movie_posters()
            print(f"\n🎉 任务完成！海报数据已保存到: {output_file}")
        except KeyboardInterrupt:
            print("\n\n⚠️  用户中断操作")
        except Exception as e:
            print(f"\n❌ 发生错误: {e}")
            import traceback
            traceback.print_exc()
