# 豆瓣电影剧情简介爬取 - 完整解决方案

## 📋 项目概述

本项目提供了完整的豆瓣电影Top250剧情简介爬取解决方案，包含随机延时、断点续传、重试机制等功能。

## 🎯 已完成的工作

### 1. 基础数据爬取 ✅
- **文件**: `parse_douban_detailed.py`
- **功能**: 从Top250列表页提取电影基本信息
- **输出**: `douban_top250_detailed.csv` (250部电影)
- **字段**: 排名、标题、导演主演、年份、地区、类型、评分、评价人数、详情页链接

### 2. 剧情简介爬取脚本 ✅
- **文件**: `crawl_plot_summaries_improved.py`
- **功能**: 遍历详情页链接，提取剧情简介
- **特性**:
  - ✅ 随机延时（1-3秒）
  - ✅ 断点续传
  - ✅ 自动重试（2次）
  - ✅ 进度保存（每10部）
  - ✅ 多种解析策略
  - ✅ 详细日志输出

### 3. 演示和示例 ✅
- **文件**: `demo_summary_parsing.py`
- **功能**: 演示解析逻辑，创建示例数据
- **输出**: `douban_top250_with_summary_demo.csv`

### 4. 文档说明 ✅
- **文件**: `剧情简介爬取说明.md`
- **内容**: 完整的使用指南和FAQ

## 🚀 快速开始

### 方式一：使用改进版爬虫（推荐）

```bash
# 1. 添加Cookie（可选但推荐）
# 编辑 crawl_plot_summaries_improved.py，在headers中添加Cookie

# 2. 运行爬虫
python crawl_plot_summaries_improved.py
```

**特点**:
- 真实的网络请求
- 需要1-3秒随机延迟
- 预计耗时：8-10分钟（250部电影）
- 支持断点续传

### 方式二：查看示例数据

```bash
# 直接查看已生成的示例文件
# douban_top250_with_summary_demo.csv
```

**特点**:
- 前10部包含模拟剧情简介
- 其余标记为"待爬取"
- 展示完整的数据结构

## 📁 文件清单

```
基础编程期末作业/
├── parse_douban_detailed.py              # 基础信息爬取
├── douban_top250_detailed.csv            # 基础数据（250部）
├── crawl_plot_summaries_improved.py      # 剧情简介爬虫（主脚本）⭐
├── crawl_plot_summaries.py               # 剧情简介爬虫（初版）
├── demo_summary_parsing.py               # 演示脚本
├── douban_top250_with_summary_demo.csv   # 示例数据（含模拟简介）
├── douban_top250_with_summary.csv        # 实际爬取结果（需运行后生成）
├── 剧情简介爬取说明.md                    # 详细使用文档
└── README_剧情简介爬取.md                 # 本文件
```

## 🔧 核心功能说明

### 1. 随机延时机制

```python
# 每次请求之间随机等待1-3秒
delay = random.uniform(min_delay, max_delay)
time.sleep(delay)
```

**目的**: 
- 遵守robots.txt协议
- 避免对服务器造成压力
- 降低被封IP的风险

### 2. 断点续传

```python
# 自动检测已处理的URL
processed_urls = self.load_processed_urls()

# 跳过已处理的电影
if detail_url in processed_urls:
    print("跳过（已处理）")
    continue
```

**优势**:
- 中断后可继续
- 不重复爬取
- 节省时间

### 3. 重试机制

```python
# 请求失败自动重试2次
for attempt in range(retries):
    try:
        response = self.session.get(url, ...)
        if response.status_code == 200:
            return response.text
    except:
        if attempt < retries - 1:
            time.sleep(random.uniform(3, 5))
```

### 4. 多种解析策略

```python
# 策略1: v:summary标签
summary_span = soup.find('span', property='v:summary')

# 策略2: link-report div
link_report = soup.find('div', id='link-report')

# 策略3: indent类
indent_div = soup.find('div', class_='indent')

# 策略4: 关键词匹配
if '剧情简介' in text or '剧情介绍' in text:
    return text
```

## ⚙️ 配置参数

在 `crawl_plot_summaries_improved.py` 的 `main()` 函数中：

```python
# 起始索引（从0开始）
START_INDEX = 0

# 结束索引（None表示全部250部）
END_INDEX = None

# 延迟范围（秒）
MIN_DELAY = 1.0  # 最小延迟
MAX_DELAY = 3.0  # 最大延迟
```

### 常用配置示例

#### 测试模式（前5部）
```python
START_INDEX = 0
END_INDEX = 5
MIN_DELAY = 1.0
MAX_DELAY = 2.0
```

#### 完整模式（全部250部）
```python
START_INDEX = 0
END_INDEX = None  # 或 250
MIN_DELAY = 1.0
MAX_DELAY = 3.0
```

#### 断点续传（从第100部开始）
```python
START_INDEX = 99  # 第100部（索引从0开始）
END_INDEX = None
```

## 📊 输出数据格式

### CSV字段说明

| 字段 | 说明 | 示例 |
|------|------|------|
| rank | 排名 | 1 |
| title | 电影名称 | 肖申克的救赎 |
| director_cast | 导演和主演 | 导演: 弗兰克·德拉邦特... |
| year | 年份 | 1994 |
| region | 地区 | 美国 |
| genre | 类型 | 犯罪 剧情 |
| rating | 评分 | 9.7 |
| comment_count | 评价人数 | 3281292 |
| detail_url | 详情页链接 | https://movie.douban.com/subject/1292052/ |
| quote | 简介/名言 | 希望让人自由 |
| **plot_summary** | **剧情简介** | **两位囚犯在狱中...** |

## ⚠️ 重要提示

### 关于Cookie

豆瓣需要登录才能查看完整的剧情简介。如果不添加Cookie，可能会遇到：
- 获取不到剧情简介
- 被重定向到登录页
- 返回空数据

**如何获取Cookie**:
1. 浏览器登录豆瓣
2. 打开开发者工具（F12）
3. Network标签 → 刷新页面
4. 复制Request Headers中的Cookie值
5. 添加到代码中

### 关于延迟时间

- **建议**: 1-3秒（默认配置）
- **最低**: 不低于0.5秒
- **风险**: 过快可能被豆瓣封禁IP

### 关于数据使用

- ✅ 仅用于学习和个人研究
- ❌ 请勿用于商业用途
- ⚠️ 尊重豆瓣的版权和robots.txt协议

## 🐛 常见问题

### Q1: 为什么获取不到剧情简介？

**A**: 豆瓣需要登录。请添加Cookie或使用Selenium模拟登录。

### Q2: 如何提高爬取速度？

**A**: 可以减小延迟，但不建议低于0.5秒。也可以使用多线程（需谨慎）。

### Q3: 中途停止了怎么办？

**A**: 直接再次运行即可，脚本会自动跳过已处理的URL。

### Q4: 如何验证数据完整性？

**A**: 
```python
import csv
with open('douban_top250_with_summary.csv', 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    rows = list(reader)
    print(f"总数: {len(rows)}")
    print(f"有简介: {sum(1 for r in rows if r['plot_summary'] != '暂无剧情简介')}")
```

## 📈 性能预估

| 项目 | 数值 |
|------|------|
| 电影总数 | 250部 |
| 平均延迟 | 2秒/部 |
| 预计耗时 | 8-10分钟 |
| 成功率 | 取决于是否添加Cookie |
| 文件大小 | 约500KB-1MB |

## 🔄 更新日志

### v1.0 (2026-04-29)
- ✅ 完成基础信息爬取
- ✅ 实现剧情简介爬虫
- ✅ 添加随机延时机制
- ✅ 实现断点续传功能
- ✅ 创建示例数据和文档

## 📚 相关文档

- [剧情简介爬取说明.md](./剧情简介爬取说明.md) - 详细使用指南
- [BeautifulSoup解析说明.md](./BeautifulSoup解析说明.md) - HTML解析技术文档

## 💡 扩展建议

1. **添加更多字段**: 演员列表、获奖信息、用户评论
2. **数据可视化**: 使用matplotlib绘制评分分布图
3. **情感分析**: 对剧情简介进行NLP分析
4. **推荐系统**: 基于电影信息构建推荐算法

---

**最后更新**: 2026-04-29  
**版本**: 1.0  
**作者**: AI Assistant  
**许可**: 仅供学习使用
