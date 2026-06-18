"""
导出搜索增强版页面为静态HTML文件
包含所有电影数据，可以离线查看
"""

from flask import Flask
import pandas as pd
import os


def export_static_html():
    """导出静态HTML文件"""
    
    print("正在加载电影数据...")
    
    # 加载数据
    csv_file = 'end/douban_top250_complete.csv'
    if not os.path.exists(csv_file):
        csv_file = 'end/douban_top250_with_keywords.csv'
    
    df = pd.read_csv(csv_file, encoding='utf-8')
    
    # 处理Keywords列
    if 'Keywords' in df.columns:
        df['Keywords'] = df['Keywords'].apply(
            lambda x: x.split(',') if pd.notna(x) and x else []
        )
    
    print(f"✓ 已加载 {len(df)} 部电影数据")
    
    # 创建Flask应用来渲染模板
    app = Flask(__name__, template_folder='templates')
    
    # 添加自定义过滤器
    def average_filter(values):
        if not values:
            return 0
        valid_values = [v for v in values if v is not None and not pd.isna(v)]
        if not valid_values:
            return 0
        return sum(valid_values) / len(valid_values)
    
    app.jinja_env.filters['average'] = average_filter
    
    with app.app_context():
        from flask import render_template
        
        # 渲染模板
        movies = df.to_dict('records')
        html_content = render_template('index_search.html', movies=movies)
    
    # 保存为静态HTML文件
    output_file = '豆瓣电影_搜索增强版.html'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"\n✓ 静态HTML已保存到: {output_file}")
    print(f"✓ 文件大小: {os.path.getsize(output_file) / 1024:.2f} KB")
    print(f"\n你可以直接用浏览器打开这个文件离线查看！")
    
    return output_file


if __name__ == '__main__':
    export_static_html()
