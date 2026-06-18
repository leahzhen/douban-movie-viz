# 豆瓣电影Top250 HTML解析器

## 功能说明

这个脚本可以解析本地保存的豆瓣电影Top250 HTML文件，提取电影信息并保存为CSV格式。

## 使用方法

### 1. 准备工作

确保您已经：
- 安装了Python
- 安装了BeautifulSoup和lxml库

```bash
pip install beautifulsoup4 lxml
```

### 2. 保存HTML文件

在浏览器中访问 https://movie.douban.com/top250，然后：
- 右键点击页面
- 选择"另存为"或"保存页面"
- 保存为HTML文件（例如：`豆瓣电影 Top 250.html`）

### 3. 运行解析脚本

```bash
python parse_local_html.py
```

### 4. 查看结果

脚本会生成 `douban_top250_parsed.csv` 文件，包含以下字段：
- **rank**: 排名
- **title**: 电影标题（包含中英文）
- **rating**: 评分
- **eval_count**: 评价人数
- **quote**: 经典短评
- **info**: 导演、主演、年份等详细信息
- **year_country**: 年份和国家/地区

## 输出示例

```
============================================================
开始解析豆瓣电影Top250 HTML文件...
============================================================

找到 25 部电影

1. 肖申克的救赎 / The Shawshank Redemption
   评分: 9.7 |
   短评: 希望让人自由。

2. 霸王别姬
   评分: 9.6 |
   短评: 风华绝代。

...

============================================================
解析完成！共获取到 25 部电影
============================================================

✓ 数据已保存到 douban_top250_parsed.csv
✓ 共保存 25 条记录

统计信息:
  最高评分: 9.7
  最低评分: 9.1
  平均评分: 9.38
```

## CSV文件格式

```csv
rank,title,rating,eval_count,quote,info,year_country
1,肖申克的救赎 / The Shawshank Redemption,9.7,,希望让人自由。,导演: 弗兰克·德拉邦特...,
2,霸王别姬,9.6,,风华绝代。,导演: 陈凯歌...,
...
```

## 技术要点

### BeautifulSoup使用方法

1. **读取HTML文件**
```python
with open(html_file, 'r', encoding='utf-8') as f:
    html_content = f.read()
```

2. **创建BeautifulSoup对象**
```python
soup = BeautifulSoup(html_content, 'lxml')
```

3. **查找元素**
```python
# 查找单个元素
movie_list = soup.find('ol', class_='grid_view')

# 查找多个元素
items = movie_list.find_all('div', class_='item')
```

4. **提取文本**
```python
title = element.get_text().strip()
```

5. **查找子元素**
```python
quote_p = item.find('p', class_='quote')
if quote_p:
    quote_span = quote_p.find('span')
    quote = quote_span.get_text().strip()
```

## 注意事项

1. **编码问题**：使用 `utf-8-sig` 编码保存CSV，确保Excel能正确显示中文
2. **HTML结构**：如果豆瓣更新了页面结构，可能需要调整选择器
3. **数据完整性**：某些字段可能为空（如评价人数），这是正常的

## 扩展功能

您可以轻松扩展此脚本来提取更多信息：
- 电影海报链接
- 电影详情页链接
- 更多评价信息
- 类型标签等

只需添加相应的BeautifulSoup选择器即可。

## 相关文件

- `parse_local_html.py` - 主解析脚本
- `豆瓣电影 Top 250.html` - 源HTML文件
- `douban_top250_parsed.csv` - 输出的CSV文件
