import requests
from bs4 import BeautifulSoup

# 测试豆瓣访问和解析
url = "https://movie.douban.com/top250"

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'Accept-Language': 'zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7',
    'Cookie': 'bid=_C6JgsYmG6E; dbcl2="293143350:o+kOr3wNQew"; ck=CA2j; ll="118284"; push_doumail_num=0; push_noty_num=0; _pk_id.100001.4cf6=3359c81c2c727114.1776433730.; _pk_ses.100001.4cf6=1; __utma=223695111.1836171554.1776433730.1776433730.1776433730.1; __utmb=223695111.0.10.1776433730; __utmc=223695111; __utmz=223695111.1776433730.1.1.utmcsr=(direct)|utmccn=(direct)|utmcmd=(none); tma=30149280.1859856037.1776433730.1776433730.1776433730.1; __utmb=30149280.0.10.1776433730; __utmc=30149280; __utmz=30149280.1776433730.1.1.utmcsr=(direct)|utmccn=(direct)|utmcmd=(none); __yadk_uid=W770Ds9DJXCbdQg76NK2hOzqKMaMa0YI; _vwo_uuid_v2=D183A7580D116B0D3C1DE9CBF644A44D5|bdfacac04b2a2968519ce6ce0bd09971; ap_v=0,6.0'
}

print("正在请求豆瓣电影Top250...")
response = requests.get(url, headers=headers, timeout=15)
response.encoding = 'utf-8'

soup = BeautifulSoup(response.text, 'html.parser')

# 查找电影列表
movie_list = soup.find('ol', class_='grid_view')
if movie_list:
    print(f"✓ 找到电影列表")
    items = movie_list.find_all('div', class_='item')
    print(f"✓ 找到 {len(items)} 部电影")
    
    # 测试解析第一部电影
    if items:
        first_item = items[0]
        
        # 提取标题
        title_elem = first_item.find('span', class_='title')
        title = title_elem.get_text().strip() if title_elem else ''
        print(f"\n第一部电影标题: {title}")
        
        # 提取评分
        rating_elem = first_item.find('span', class_='rating_num')
        rating = rating_elem.get_text().strip() if rating_elem else ''
        print(f"评分: {rating}")
        
        # 提取短评
        quote_elem = first_item.find('span', class_='inq')
        quote = quote_elem.get_text().strip() if quote_elem else ''
        print(f"短评: {quote}")
else:
    print("✗ 未找到电影列表")
    # 尝试查找其他可能的元素
    print("\n尝试查找其他元素...")
    ol_tags = soup.find_all('ol')
    print(f"找到 {len(ol_tags)} 个ol标签")
    for i, ol in enumerate(ol_tags):
        print(f"ol[{i}] class: {ol.get('class')}")
