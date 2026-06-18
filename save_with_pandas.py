"""
使用pandas将豆瓣电影数据保存为指定格式的CSV文件

字段要求：Title, Director, Cast, Genre, Rating, Plot-summary
编码格式：UTF-8
"""

import pandas as pd
import re

def process_douban_data():
    """处理豆瓣电影数据并保存为指定格式"""
    
    print("="*80)
    print("📊 使用pandas处理豆瓣电影数据")
    print("="*80)
    
    # 读取已有的详细数据
    input_file = 'douban_top250_detailed.csv'
    output_file = 'douban_top250_final.csv'
    
    print(f"\n📂 读取文件: {input_file}")
    df = pd.read_csv(input_file, encoding='utf-8-sig')
    
    print(f"✅ 成功读取 {len(df)} 条记录")
    print(f"📋 原始字段: {', '.join(df.columns.tolist())}")
    
    # 提取和整理需要的字段
    print(f"\n🔄 正在处理数据...")
    
    processed_data = []
    
    for _, row in df.iterrows():
        # 提取导演
        director_cast = str(row.get('director_cast', ''))
        director = ""
        cast = ""
        
        if '导演:' in director_cast and '主演:' in director_cast:
            parts = director_cast.split('主演:')
            director = parts[0].replace('导演:', '').strip()
            cast = parts[1].strip() if len(parts) > 1 else ""
        elif '导演:' in director_cast:
            director = director_cast.replace('导演:', '').strip()
            cast = ""
        else:
            director = ""
            cast = director_cast
        
        # 清理导演和主演信息（去除年份、地区、类型等）
        # 通常格式是："导演名 主演名... 年份 / 地区 / 类型"
        if director:
            # 移除后面的年份等信息
            match = re.search(r'(.+?)(?:\s+\d{4}\s*/|\s*$)', director)
            if match:
                director = match.group(1).strip()
        
        if cast:
            # 移除后面的年份等信息  
            match = re.search(r'(.+?)(?:\s+\d{4}\s*/|\s*$)', cast)
            if match:
                cast = match.group(1).strip()
        
        # 获取类型
        genre = str(row.get('genre', '')).strip()
        
        # 获取评分
        rating = str(row.get('rating', '')).strip()
        
        # 获取剧情简介（如果有）
        plot_summary = str(row.get('plot_summary', '暂无剧情简介')).strip()
        if not plot_summary or plot_summary == 'nan':
            plot_summary = '暂无剧情简介'
        
        # 构建新记录
        record = {
            'Title': str(row.get('title', '')).strip(),
            'Director': director,
            'Cast': cast,
            'Genre': genre,
            'Rating': rating,
            'Plot-summary': plot_summary
        }
        
        processed_data.append(record)
    
    # 创建新的DataFrame
    df_final = pd.DataFrame(processed_data)
    
    # 确保字段顺序
    column_order = ['Title', 'Director', 'Cast', 'Genre', 'Rating', 'Plot-summary']
    df_final = df_final[column_order]
    
    print(f"✅ 数据处理完成")
    print(f"📊 共 {len(df_final)} 条记录")
    
    # 显示统计信息
    print(f"\n📈 数据统计:")
    print(f"   - 有导演信息: {df_final['Director'].notna().sum() & (df_final['Director'] != '').sum()} 部")
    print(f"   - 有主演信息: {df_final['Cast'].notna().sum() & (df_final['Cast'] != '').sum()} 部")
    print(f"   - 有类型信息: {df_final['Genre'].notna().sum() & (df_final['Genre'] != '').sum()} 部")
    print(f"   - 平均评分: {pd.to_numeric(df_final['Rating'], errors='coerce').mean():.2f}")
    print(f"   - 评分范围: {pd.to_numeric(df_final['Rating'], errors='coerce').min():.1f} - {pd.to_numeric(df_final['Rating'], errors='coerce').max():.1f}")
    
    # 保存为CSV文件（UTF-8编码）
    print(f"\n💾 正在保存文件...")
    df_final.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    print(f"✅ 文件已保存: {output_file}")
    print(f"📝 编码格式: UTF-8 with BOM (utf-8-sig)")
    print(f"📋 字段列表: {', '.join(df_final.columns.tolist())}")
    
    # 显示前5条记录作为示例
    print(f"\n📋 前5条记录示例:")
    print("="*80)
    for i in range(min(5, len(df_final))):
        row = df_final.iloc[i]
        print(f"\n{i+1}. 《{row['Title']}》")
        print(f"   导演: {row['Director'][:60]}")
        print(f"   主演: {row['Cast'][:60]}")
        print(f"   类型: {row['Genre']}")
        print(f"   评分: {row['Rating']}")
        summary = row['Plot-summary']
        if len(summary) > 100:
            print(f"   简介: {summary[:100]}...")
        else:
            print(f"   简介: {summary}")
    
    print(f"\n{'='*80}")
    print(f"🎉 完成！")
    print(f"📁 输出文件: {output_file}")
    print(f"📊 总记录数: {len(df_final)}")
    print(f"📝 编码: UTF-8")
    print(f"{'='*80}")

if __name__ == "__main__":
    process_douban_data()
