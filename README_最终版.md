# 豆瓣电影Top250爬虫 - 最终版

## 重要说明

由于豆瓣的反爬虫机制非常严格，即使添加了Cookie也可能无法成功爬取。以下是几种解决方案：

### 方案一：更新Cookie（推荐）

您提供的Cookie可能已经过期。请按以下步骤获取最新的Cookie：

1. 打开浏览器（Chrome/Edge）
2. 访问 https://movie.douban.com/top250 并登录
3. 按F12打开开发者工具
4. 切换到 Network 标签
5. 刷新页面
6. 点击第一个请求（top250）
7. 在 Request Headers 中找到 Cookie
8. 复制整个Cookie字符串
9. 替换代码中的 cookie_string 变量

### 方案二：使用示例数据

我已经提供了示例数据文件 `douban_top250_sample.csv`，包含前10部电影的数据。

### 方案三：手动保存HTML后解析

如果自动爬取失败，可以：
1. 在浏览器中访问 https://movie.douban.com/top250
2. 右键保存页面为HTML
3. 使用BeautifulSoup解析本地HTML文件

## 代码说明

### 主要文件

- `douban_spider.py` - 原始版本
- `douban_spider_improved.py` - 改进版本（带Cookie支持）
- `test_douban.py` - 测试脚本
- `test_parse.py` - 解析测试
- `test_session.py` - Session测试

### 依赖库

```bash
pip install requests beautifulsoup4 lxml
```

### 运行方法

```bash
python douban_spider_improved.py
```

## 常见问题

### 1. 为什么爬取不到数据？

可能原因：
- Cookie已过期
- IP被限制
- 豆瓣更新了反爬虫机制

解决方法：
- 更新Cookie
- 增加延时时间
- 使用代理IP

### 2. 如何验证Cookie是否有效？

运行测试脚本：
```bash
python test_session.py
```

如果显示"✓ 找到 25 部电影"，说明Cookie有效。

### 3. CSV文件格式

```csv
rank,title,rating,quote
1,肖申克的救赎,9.7,希望让人自由
2,霸王别姬,9.6,风华绝代
...
```

## 注意事项

1. 请遵守robots.txt协议
2. 不要频繁请求
3. 仅供学习交流使用
4. 如需大量数据，建议使用官方API

## 技术要点

1. **请求头伪装**：模拟真实浏览器
2. **Cookie管理**：使用持久Session保持登录状态
3. **随机延时**：3-6秒随机等待
4. **错误处理**：完善的异常捕获
5. **数据保存**：UTF-8编码的CSV文件
