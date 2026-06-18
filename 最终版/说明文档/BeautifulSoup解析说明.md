# 豆瓣电影Top250数据提取说明

## 项目概述

本项目使用 Python 的 BeautifulSoup 库解析豆瓣电影Top250页面，提取电影的详细信息。

## 已实现的脚本

### 1. parse_douban_detailed.py（主脚本）

**功能**: 从豆瓣电影Top250列表页提取完整的电影信息

**提取字段**:
- ✅ **电影名称 (Title)**: 中文标题
- ✅ **导演和主演 (Director & Cast)**: 包含导演和主要演员信息
- ✅ **类型 (Genre)**: 电影类型（如：剧情、爱情、科幻等）
- ✅ **评分 (Rating)**: 豆瓣评分（0-10分）
- ✅ **电影详情页链接 (Detail URL)**: 用于后续爬取剧情简介的URL
- ✅ **年份 (Year)**: 电影上映年份
- ✅ **地区 (Region)**: 电影制作地区/国家
- ✅ **评价人数 (Comment Count)**: 参与评分的人数
- ✅ **简介/名言 (Quote)**: 简短的电影介绍或经典台词

**输出文件**: `douban_top250_detailed.csv`

**运行方式**:
```bash
python parse_douban_detailed.py
```

### 2. fetch_movie_summaries.py（示例脚本）

**功能**: 演示如何使用详情页链接爬取剧情简介

**说明**: 
- 从 `douban_top250_detailed.csv` 读取详情页URL
- 访问每个电影的详情页面
- 尝试提取剧情简介（需要登录或特殊处理）

**运行方式**:
```bash
python fetch_movie_summaries.py
```

## 技术实现

### 使用的库
- **requests**: 发送HTTP请求
- **beautifulsoup4**: HTML解析
- **csv**: CSV文件读写
- **re**: 正则表达式（文本清理）

### 反爬虫策略
1. **User-Agent设置**: 模拟Chrome浏览器访问
2. **请求延迟**: 每页之间间隔2秒
3. **异常处理**: 完善的错误捕获机制
4. **超时设置**: 10秒请求超时

### HTML解析策略

#### 电影名称
```python
title_span = item.find('span', class_='title')
title = title_span.get_text().strip()
```

#### 导演和主演
```python
bd_div = item.find('div', class_='bd')
p_tags = bd_div.find_all('p')
director_cast = p_tags[0].get_text().strip()
```

#### 类型、年份、地区
```python
# 从第一个p标签的br后面提取
br_tag = p_tags[0].find('br')
info_text = str(br_tag.next_sibling).strip()
parts = info_text.split('/')
year = parts[0]      # 年份
region = parts[1]    # 地区
genre = parts[2]     # 类型
```

#### 评分
```python
rating_span = item.find('span', class_='rating_num')
rating = rating_span.get_text().strip()
```

#### 详情页链接
```python
hd_div = item.find('div', class_='hd')
link = hd_div.find('a')
detail_url = link['href']
```

## 数据示例

### CSV文件格式
```csv
rank,title,director_cast,year,region,genre,rating,comment_count,detail_url,quote
1,肖申克的救赎,导演: 弗兰克·德拉邦特 Frank Darabont 主演: 蒂姆·罗宾斯...,1994,美国,犯罪 剧情,9.7,3281292,https://movie.douban.com/subject/1292052/,暂无简介
2,霸王别姬,导演: 陈凯歌 Kaige Chen 主演: 张国荣 Leslie Cheung...,1993,中国大陆 中国香港,剧情 爱情 同性,9.6,2420777,https://movie.douban.com/subject/1291546/,暂无简介
```

### 统计信息
- **总电影数**: 250部
- **平均评分**: 8.95分
- **有详情页链接**: 250部（100%）
- **评分范围**: 8.7 - 9.7分

## 后续扩展

### 爬取剧情简介
由于豆瓣详情页可能需要登录才能查看完整剧情简介，可以考虑：

1. **添加Cookie认证**:
```python
headers = {
    'User-Agent': '...',
    'Cookie': 'your_login_cookie_here'
}
```

2. **使用Selenium模拟浏览器**:
```python
from selenium import webdriver
driver = webdriver.Chrome()
driver.get(detail_url)
```

3. **使用豆瓣API**（如果可用）

### 其他可提取的信息
- 电影海报图片URL
- 更多演员列表
- 用户评论
- 相关推荐
- 获奖信息

## 注意事项

1. **遵守robots.txt**: 请尊重网站的爬虫协议
2. **控制请求频率**: 避免过快请求导致IP被封
3. **数据用途**: 仅用于学习和个人研究，请勿用于商业用途
4. **版权声明**: 数据版权归豆瓣所有

## 常见问题

### Q: 为什么有些字段显示为空？
A: 可能是HTML结构变化或数据本身缺失，可以检查HTML源码调整选择器。

### Q: 如何提高爬取速度？
A: 可以减少time.sleep的时间，但会增加被封IP的风险。建议使用代理IP池。

### Q: 如何保存为其他格式？
A: 可以修改save_to_csv函数，支持JSON、Excel等格式。

## 更新日志

- **2026-04-29**: 初始版本，完成基本信息提取
  - 提取9个字段
  - 支持全部250部电影
  - 生成CSV文件
