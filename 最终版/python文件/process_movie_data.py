"""
豆瓣电影数据处理脚本
功能：读取CSV文件，处理缺失值，保存处理后的数据
"""

import pandas as pd
import os


def process_movie_data(input_file, output_file):
    """
    处理电影数据
    
    参数:
        input_file: 输入CSV文件路径
        output_file: 输出CSV文件路径
    """
    print(f"正在读取文件: {input_file}")
    
    # 读取CSV文件，指定UTF-8编码
    try:
        df = pd.read_csv(input_file, encoding='utf-8')
        print(f"成功读取数据，共 {len(df)} 条记录")
    except Exception as e:
        print(f"读取文件失败: {e}")
        return
    
    # 显示原始数据的基本信息
    print("\n=== 原始数据基本信息 ===")
    print(f"数据形状: {df.shape}")
    print(f"\n各列缺失值统计:")
    print(df.isnull().sum())
    
    # 处理缺失值
    print("\n=== 开始处理缺失值 ===")
    
    # 1. 用'未知'填充导演和主演相关的文本字段
    text_columns = ['director_cast', 'region', 'genre', 'quote', 'plot_summary']
    for col in text_columns:
        if col in df.columns:
            missing_count = df[col].isnull().sum()
            if missing_count > 0:
                df[col] = df[col].fillna('未知')
                print(f"列 '{col}': 填充了 {missing_count} 个缺失值为'未知'")
    
    # 2. 用0填充评分（rating）
    if 'rating' in df.columns:
        missing_count = df['rating'].isnull().sum()
        if missing_count > 0:
            df['rating'] = df['rating'].fillna(0)
            print(f"列 'rating': 填充了 {missing_count} 个缺失值为0")
    
    # 3. 用0填充评论数（comment_count）
    if 'comment_count' in df.columns:
        missing_count = df['comment_count'].isnull().sum()
        if missing_count > 0:
            df['comment_count'] = df['comment_count'].fillna(0)
            print(f"列 'comment_count': 填充了 {missing_count} 个缺失值为0")
    
    # 4. 用'未知'填充分类字段（year, title等）
    other_text_columns = ['title', 'year']
    for col in other_text_columns:
        if col in df.columns:
            missing_count = df[col].isnull().sum()
            if missing_count > 0:
                df[col] = df[col].fillna('未知')
                print(f"列 '{col}': 填充了 {missing_count} 个缺失值为'未知'")
    
    # 5. 用空字符串填充URL字段
    if 'detail_url' in df.columns:
        missing_count = df['detail_url'].isnull().sum()
        if missing_count > 0:
            df['detail_url'] = df['detail_url'].fillna('')
            print(f"列 'detail_url': 填充了 {missing_count} 个缺失值为空字符串")
    
    # 验证处理结果
    print("\n=== 处理后的缺失值统计 ===")
    print(df.isnull().sum())
    print(f"\n剩余缺失值总数: {df.isnull().sum().sum()}")
    
    # 保存处理后的数据
    print(f"\n正在保存处理后的数据到: {output_file}")
    try:
        df.to_csv(output_file, index=False, encoding='utf-8-sig')
        print("✓ 数据保存成功！")
    except Exception as e:
        print(f"✗ 保存文件失败: {e}")
        return
    
    # 显示处理后的数据统计
    print("\n=== 处理后的数据统计 ===")
    print(f"总记录数: {len(df)}")
    print(f"总列数: {len(df.columns)}")
    print(f"\n前5条数据预览:")
    print(df.head())
    
    return df


def main():
    """主函数"""
    # 设置文件路径
    input_file = 'end/douban_top250_with_summary_demo.csv'
    output_file = 'end/douban_top250_processed.csv'
    
    # 检查输入文件是否存在
    if not os.path.exists(input_file):
        print(f"错误: 找不到输入文件 '{input_file}'")
        print("请确保文件在当前目录下，或修改脚本中的文件路径")
        return
    
    # 处理数据
    df = process_movie_data(input_file, output_file)
    
    if df is not None:
        print("\n" + "="*50)
        print("数据处理完成！")
        print(f"输入文件: {input_file}")
        print(f"输出文件: {output_file}")
        print("="*50)


if __name__ == '__main__':
    main()
