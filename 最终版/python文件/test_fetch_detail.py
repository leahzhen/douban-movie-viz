import requests
from bs4 import BeautifulSoup

# 设置请求头和Cookie
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3',
}

cookie_string = 'bid=_C6JgsYmG6E; dbcl2="293143350:o+kOr3wNQew"; ck=CA2j; ll="118284"; push_doumail_num=0; push_noty_num=0; _pk_id.100001.4cf6=3359c81c2c727114.1776433730.; _pk_ses.100001.4cf6=1; __utma=223695111.1836171554.1776433730.1776433730.1776433730.1; __utmb=223695111.0.10.1776433730; __utmc=223695111; __utmz=223695111.1776433730.1.1.utmcsr=(direct)|utmccn=(direct)|utmcmd=(none); tma=30149280.1859856037.1776433730.1776433730.1776433730.1; __utmb=30149280.0.10.1776433730; __utmc=30149280; __utmz=30149280.1776433730.1.1.utmcsr=(direct)|utmccn=(direct)|utmcmd=(none); __yadk_uid=W770Ds9DJXCbdQg76NK2hOzqKMaMa0YI; _vwo_uuid_v2=D183A7580D116B0D3C1DE9CBF644A44D5|bdfacac04b2a2968519ce6ce0bd09971; ap_v=0,6.0'
headers['Cookie'] = cookie_string

# 访问电影详情页
url = 'https://movie.douban.com/subject/1295124/'
response = requests.get(url, headers=headers, timeout=15)

print(f"状态码: {response.status_code}")
print(f"响应长度: {len(response.text)}")
print(f"\n页面标题: ", end='')

# 解析HTML
soup = BeautifulSoup(response.text, 'html.parser')
title = soup.find('title')
if title:
    print(title.get_text())

# 查找剧情简介
summary_span = soup.find('span', property='v:summary')
print(f"\nv:summary找到: {summary_span is not None}")
if summary_span:
    print(f"简介内容: {summary_span.get_text()[:200]}")

link_report = soup.find('div', id='link-report')
print(f"\nlink-report找到: {link_report is not None}")
if link_report:
    print(f"link-report内容长度: {len(link_report.get_text())}")

# 保存HTML以便调试
with open('test_movie_page.html', 'w', encoding='utf-8') as f:
    f.write(response.text)
print(f"\n已保存HTML到 test_movie_page.html")
