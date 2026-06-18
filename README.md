# 豆瓣电影Top250爬虫

这是一个Python爬虫程序，用于爬取豆瓣电影Top250的标题、评分和短评信息。

## 功能特点

- 伪装浏览器请求头，避免被识别为爬虫
- 随机延时机制，防止IP被封禁
- 自动分页爬取全部250部电影
- 数据保存为CSV格式，方便后续分析

## 安装依赖

在运行爬虫之前，请确保安装了所需的Python库：

```bash
pip install -r requirements.txt
```

或者手动安装：

```bash
pip install requests beautifulsoup4 lxml
```

## 使用方法

直接运行主程序：

```bash
python douban_spider.py
```

程序会自动：
1. 爬取豆瓣电影Top250的所有电影信息
2. 提取每部电影的标题、评分和短评
3. 将数据保存到 `douban_top250.csv` 文件中

## 输出文件

爬取完成后，会在当前目录生成 `douban_top250.csv` 文件，包含以下字段：
- title: 电影标题
- rating: 豆瓣评分
- quote: 经典短评

## 注意事项

1. 请遵守网站的robots.txt协议
2. 不要频繁运行爬虫，以免对服务器造成压力
3. 本程序仅供学习交流使用，请勿用于商业用途
4. 如果遇到问题，可能是由于豆瓣的反爬虫机制，请适当调整延时参数

## 代码结构

- `douban_spider.py`: 主爬虫程序
- `requirements.txt`: 依赖库列表
- `ER_Diagram.md`: 数据库ER图设计文档
- `movie_review_schema.sql`: MySQL建表语句