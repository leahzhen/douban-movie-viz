"""
为电影数据添加海报URL
使用方法：运行此脚本后，重启Flask服务器即可显示海报
"""

import pandas as pd
import os


def add_poster_urls(csv_file='end/douban_top250_with_keywords.csv'):
    """
    为电影数据添加海报URL
    
    豆瓣电影海报URL格式：
    https://img3.doubanio.com/view/photo/s_ratio_poster/public/p{poster_id}.jpg
    
    由于我们没有真实的poster_id，这里提供几种替代方案
    """
    
    print("正在读取电影数据...")
    df = pd.read_csv(csv_file, encoding='utf-8')
    
    # 方案1: 使用占位图服务（推荐用于演示）
    # 使用picsum.photos生成随机但一致的图片
    df['poster_url'] = df['rank'].apply(
        lambda rank: f"https://picsum.photos/seed/{rank}/300/450"
    )
    
    # 方案2: 使用纯色渐变背景（当前方案）
    # 不需要额外字段，CSS中已实现
    
    # 方案3: 如果有真实的海报ID，可以这样：
    # df['poster_url'] = df['poster_id'].apply(
    #     lambda pid: f"https://img3.doubanio.com/view/photo/s_ratio_poster/public/p{pid}.jpg" if pd.notna(pid) else None
    # )
    
    # 保存更新后的数据
    output_file = 'end/douban_top250_with_posters.csv'
    df.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    print(f"✓ 已为 {len(df)} 部电影添加海报URL")
    print(f"✓ 数据已保存到: {output_file}")
    print("\n示例海报URL:")
    for _, row in df.head(3).iterrows():
        print(f"  #{int(row['rank'])} {row['title']}: {row['poster_url']}")
    
    return output_file


if __name__ == '__main__':
    add_poster_urls()
