import requests
from bs4 import BeautifulSoup

# 模拟爬虫的get_page方法
base_url = "https://movie.douban.com/top250"

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'Accept-Language': 'zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7',
}

cookie_string = 'bid=_C6JgsYmG6E; dbcl2="293143350:o+kOr3wNQew"; ck=CA2j; ll="118284"; push_doumail_num=0; push_noty_num=0; _pk_id.100001.4cf6=3359c81c2c727114.1776433730.; _pk_ses.100001.4cf6=1; __utma=223695111.1836171554.1776433730.1776433730.1776433730.1; __utmb=223695111.0.10.1776433730; __utmc=223695111; __utmz=223695111.1776433730.1.1.utmcsr=(direct)|utmccn=(direct)|utmcmd=(none); tma=30149280.1859856037.1776433730.1776433730.1776433730.1; __utmb=30149280.0.10.1776433730; __utmc=30149280; __utmz=30149280.1776433730.1.1.utmcsr=(direct)|utmccn=(direct)|utmcmd=(none); __yadk_uid=W770Ds9DJXCbdQg76NK2hOzqKMaMa0YI; _vwo_uuid_v2=D183A7580D116B0D3C1DE9CBF644A44D5|bdfacac04b2a2968519ce6ce0bd09971; ap_v=0,6.0'

session = requests.Session()
session.headers.update(headers)
session.headers['Cookie'] = cookie_string

# 测试第一页
params = {'start': 0, 'filter': ''}
response = session.get(base_url, params=params, timeout=15)
response.encoding = 'utf-8'

print(f"状态码: {response.status_code}")
print(f"响应长度: {len(response.text)}")
print(f"URL: {response.url}")

soup = BeautifulSoup(response.text, 'html.parser')
movie_list = soup.find('ol', class_='grid_view')

if movie_list:
    items = movie_list.find_all('div', class_='item')
    print(f"✓ 找到 {len(items)} 部电影")
else:
    print("✗ 未找到电影列表")
    # 保存HTML以便检查
    with open('debug_page.html', 'w', encoding='utf-8') as f:
        f.write(response.text)
    print("已保存HTML到 debug_page.html")
