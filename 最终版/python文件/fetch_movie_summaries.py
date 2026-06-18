import requests
from bs4 import BeautifulSoup
import csv
import time

def fetch_movie_detail(detail_url):
    """
    获取电影详情页内容
    :param detail_url: 电影详情页URL
    :return: HTML内容或None
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3',
    }
    
    try:
        response = requests.get(detail_url, headers=headers, timeout=10)
        if response.status_code == 200:
            return response.text
        else:
            print(f"请求失败，状态码: {response.status_code}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"请求发生错误: {e}")
        return None

def parse_movie_summary(html_content):
    """
    从电影详情页解析剧情简介
    :param html_content: HTML内容
    :return: 剧情简介文本
    """
    if not html_content:
        return ""
    
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # 查找剧情简介（通常在div#link-report span[property="v:summary"]中）
    summary_div = soup.find('div', id='link-report')
    if summary_div:
        summary_span = summary_div.find('span', property='v:summary')
        if summary_span:
            # 清理空白字符
            summary = summary_span.get_text().strip()
            summary = ' '.join(summary.split())
            return summary
    
    return "暂无剧情简介"

def read_detail_urls(csv_file='douban_top250_detailed.csv'):
    """
    从CSV文件中读取电影详情页URL
    :param csv_file: CSV文件路径
    :return: 电影信息列表
    """
    movies = []
    with open(csv_file, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            movies.append(row)
    return movies

if __name__ == "__main__":
    print("="*80)
    print("示例：使用详情页链接爬取剧情简介")
    print("="*80)
    
    # 读取已保存的电影详情URL
    print("\n正在读取电影详情页URL...")
    movies = read_detail_urls()
    print(f"共读取到 {len(movies)} 部电影的URL")
    
    # 示例：只爬取前3部电影的剧情简介作为演示
    sample_size = 3
    print(f"\n开始爬取前 {sample_size} 部电影的剧情简介...\n")
    
    for i, movie in enumerate(movies[:sample_size], 1):
        title = movie['title']
        detail_url = movie['detail_url']
        
        print(f"[{i}/{sample_size}] 正在爬取: 《{title}》")
        print(f"  URL: {detail_url}")
        
        # 获取详情页内容
        html_content = fetch_movie_detail(detail_url)
        
        if html_content:
            # 解析剧情简介
            summary = parse_movie_summary(html_content)
            
            print(f"  ✓ 成功获取剧情简介")
            print(f"  简介: {summary[:200]}..." if len(summary) > 200 else f"  简介: {summary}")
        else:
            print(f"  ✗ 获取失败")
        
        print()
        
        # 礼貌性延迟
        if i < sample_size:
            time.sleep(2)
    
    print("="*80)
    print("示例完成！")
    print("="*80)
    print("\n提示：")
    print("  - 如需爬取全部250部电影的剧情简介，请修改 sample_size = 250")
    print("  - 建议设置较长的延迟时间（time.sleep）以避免被封IP")
    print("  - 可以将结果保存到新的CSV文件中")
