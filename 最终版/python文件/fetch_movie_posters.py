"""
从豆瓣API获取电影海报URL
注意：豆瓣API已关闭公开访问，这里提供几种替代方案
"""

import pandas as pd
import requests
import time


def get_douban_poster_by_search(movie_title):
    """
    通过搜索获取豆瓣电影海报
    
    由于豆瓣API v2已关闭，我们使用其他方法
    """
    # 方案1: 使用TMDB API（需要API key）
    # 方案2: 使用豆瓣移动端页面解析
    # 方案3: 使用第三方数据源
    
    # 这里演示使用豆瓣移动端页面的方式
    try:
        # 豆瓣搜索页面
        search_url = f"https://m.douban.com/search/?query={movie_title}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15'
        }
        
        response = requests.get(search_url, headers=headers, timeout=5)
        if response.status_code == 200:
            # 这里需要解析HTML获取海报URL
            # 由于实现复杂，建议使用方案2
            pass
    except Exception as e:
        print(f"搜索失败: {e}")
    
    return None


def get_poster_from_tmdb(movie_title, api_key='your_api_key'):
    """
    从TMDB获取海报（推荐）
    需要先注册 https://www.themoviedb.org/ 获取API key
    """
    try:
        # TMDB搜索API
        search_url = f"https://api.themoviedb.org/3/search/movie"
        params = {
            'api_key': api_key,
            'query': movie_title,
            'language': 'zh-CN'
        }
        
        response = requests.get(search_url, params=params, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data['results']:
                poster_path = data['results'][0].get('poster_path')
                if poster_path:
                    return f"https://image.tmdb.org/t/p/w500{poster_path}"
    except Exception as e:
        print(f"TMDB查询失败: {e}")
    
    return None


def add_real_posters(csv_file='end/douban_top250_with_keywords.csv'):
    """
    为电影添加真实海报URL
    
    推荐使用以下方案之一：
    1. TMDB API（最可靠）
    2. 手动收集海报URL
    3. 使用豆瓣移动端页面爬取
    """
    
    print("正在读取电影数据...")
    df = pd.read_csv(csv_file, encoding='utf-8')
    
    # 检查是否已有poster_url列
    if 'poster_url' in df.columns:
        print("⚠️  检测到已有poster_url列，将覆盖现有数据")
    
    print("\n选择海报获取方案:")
    print("1. 使用TMDB API（推荐，需要API key）")
    print("2. 跳过，稍后手动添加")
    print("3. 使用示例数据演示")
    
    choice = input("\n请选择 (1/2/3): ").strip()
    
    if choice == '1':
        api_key = input("请输入TMDB API key: ").strip()
        if not api_key:
            print("❌ 未提供API key，取消操作")
            return
        
        print("\n开始获取海报URL...")
        poster_urls = []
        
        for idx, row in df.iterrows():
            title = row['title']
            poster_url = get_poster_from_tmdb(title, api_key)
            poster_urls.append(poster_url)
            
            # 避免请求过快
            time.sleep(0.2)
            
            # 显示进度
            if (idx + 1) % 10 == 0:
                success_count = sum(1 for url in poster_urls if url)
                print(f"  进度: {idx + 1}/{len(df)}, 成功: {success_count}")
        
        df['poster_url'] = poster_urls
        
    elif choice == '3':
        # 使用示例数据演示
        print("\n使用示例海报URL进行演示...")
        
        # 这里使用一些已知电影的豆瓣海报URL作为示例
        sample_posters = {
            '肖申克的救赎': 'https://img9.doubanio.com/view/photo/s_ratio_poster/public/p480747492.jpg',
            '霸王别姬': 'https://img2.doubanio.com/view/photo/s_ratio_poster/public/p2561716440.jpg',
            '泰坦尼克号': 'https://img1.doubanio.com/view/photo/s_ratio_poster/public/p457760035.jpg',
            '阿甘正传': 'https://img3.doubanio.com/view/photo/s_ratio_poster/public/p2372307693.jpg',
            '美丽人生': 'https://img9.doubanio.com/view/photo/s_ratio_poster/public/p2563758110.jpg',
        }
        
        poster_urls = []
        for _, row in df.iterrows():
            title = row['title']
            # 如果在示例中，使用示例URL，否则使用占位图
            if title in sample_posters:
                poster_urls.append(sample_posters[title])
            else:
                # 其他电影使用picsum占位图
                poster_urls.append(f"https://picsum.photos/seed/{int(row['rank'])}/300/450")
        
        df['poster_url'] = poster_urls
        
    else:
        print("\n跳过海报获取，你可以稍后手动添加poster_url列")
        return
    
    # 保存更新后的数据
    output_file = 'end/douban_top250_with_posters.csv'
    df.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    # 统计结果
    valid_posters = df['poster_url'].notna().sum()
    print(f"\n✓ 已为 {valid_posters}/{len(df)} 部电影添加海报URL")
    print(f"✓ 数据已保存到: {output_file}")
    
    # 显示示例
    print("\n海报URL示例:")
    for _, row in df.head(5).iterrows():
        status = "✓" if pd.notna(row.get('poster_url')) else "✗"
        print(f"  {status} #{int(row['rank'])} {row['title']}: {row.get('poster_url', 'N/A')[:80]}")
    
    return output_file


if __name__ == '__main__':
    add_real_posters()
