"""
剧情简介爬取演示 - 使用本地HTML文件

由于豆瓣需要登录才能查看剧情简介，本脚本演示如何使用本地保存的HTML文件
来测试解析逻辑。实际使用时，请添加Cookie或使用crawl_plot_summaries_improved.py
"""

from bs4 import BeautifulSoup
import csv
import os

def parse_summary_from_local_html(html_file):
    """
    从本地HTML文件解析剧情简介
    :param html_file: HTML文件路径
    :return: 剧情简介文本
    """
    if not os.path.exists(html_file):
        print(f"文件不存在: {html_file}")
        return ""
    
    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # 策略1: 查找 v:summary 标签
    summary_span = soup.find('span', property='v:summary')
    if summary_span:
        summary = summary_span.get_text().strip()
        summary = ' '.join(summary.split())
        if summary and len(summary) > 20:
            return summary
    
    # 策略2: 查找 id="link-report"
    link_report = soup.find('div', id='link-report')
    if link_report:
        spans = link_report.find_all('span')
        longest_text = ""
        for span in spans:
            text = span.get_text().strip()
            text = ' '.join(text.split())
            if len(text) > len(longest_text) and len(text) > 30:
                longest_text = text
        
        if longest_text:
            return longest_text
    
    return "未找到剧情简介"

def demo_parse_logic():
    """演示解析逻辑"""
    print("="*80)
    print("剧情简介解析逻辑演示")
    print("="*80)
    
    # 检查是否有本地HTML文件
    html_files = [
        'debug_page_0.html',
        '豆瓣电影 Top 250.html'
    ]
    
    for html_file in html_files:
        if os.path.exists(html_file):
            print(f"\n📄 测试文件: {html_file}")
            summary = parse_summary_from_local_html(html_file)
            print(f"📝 解析结果: {summary[:200]}..." if len(summary) > 200 else f"📝 解析结果: {summary}")
            break
    else:
        print("\n⚠️  未找到本地HTML文件")
        print("💡 提示: 可以先运行 douban_spider_basic.py 保存一些HTML文件用于测试")

def create_sample_with_mock_data():
    """
    创建包含模拟剧情简介的示例CSV
    用于演示完整的数据结构
    """
    print("\n" + "="*80)
    print("创建示例数据（含模拟剧情简介）")
    print("="*80)
    
    # 读取已有的详细数据
    input_csv = 'douban_top250_detailed.csv'
    output_csv = 'douban_top250_with_summary_demo.csv'
    
    if not os.path.exists(input_csv):
        print(f"❌ 文件不存在: {input_csv}")
        return
    
    movies = []
    with open(input_csv, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            movies.append(row)
    
    # 为前10部电影添加模拟的剧情简介（实际使用时会被真实数据替换）
    mock_summaries = [
        "两位囚犯在狱中建立了深厚的友谊，通过希望和坚持最终获得自由。",
        "一位京剧演员在动荡年代中的悲欢离合，展现了艺术与人生的交织。",
        "一艘豪华邮轮撞上冰山沉没，一段跨越阶级的爱情故事随之展开。",
        "一个智商不高但心地善良的人，经历了美国历史上的多个重要时刻。",
        "一个小女孩在神秘的灵界冒险，学会了勇气和成长的真谛。",
        "一位父亲在集中营中用游戏的方式保护儿子纯真的心灵。",
        "一群宇航员穿越虫洞寻找人类新家园，探索时间与爱的奥秘。",
        "一个孤独的杀手与一个小女孩之间建立了特殊的父女般的情感。",
        "一名盗贼通过进入他人梦境来窃取秘密，执行一项看似不可能的任务。",
        "一个人的生活被全球直播，他开始质疑自己世界的真实性。",
    ]
    
    # 添加plot_summary字段
    fieldnames = ['rank', 'title', 'director_cast', 'year', 'region', 'genre', 
                  'rating', 'comment_count', 'detail_url', 'quote', 'plot_summary']
    
    for i, movie in enumerate(movies):
        if i < len(mock_summaries):
            movie['plot_summary'] = mock_summaries[i]
        else:
            movie['plot_summary'] = "待爬取"
    
    # 保存到新的CSV
    with open(output_csv, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(movies)
    
    print(f"✅ 示例数据已保存到: {output_csv}")
    print(f"📊 共 {len(movies)} 部电影")
    print(f"📝 前10部包含模拟剧情简介")
    print(f"🔄 其余标记为'待爬取'")

if __name__ == "__main__":
    # 演示解析逻辑
    demo_parse_logic()
    
    # 创建示例数据
    create_sample_with_mock_data()
    
    print("\n" + "="*80)
    print("使用说明")
    print("="*80)
    print("1. 实际爬取请使用: crawl_plot_summaries_improved.py")
    print("2. 需要添加Cookie才能获取真实的剧情简介")
    print("3. 参考文档: 剧情简介爬取说明.md")
    print("="*80)
