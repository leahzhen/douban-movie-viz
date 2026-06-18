# Playwright 爬虫使用指南

## 📋 概述

本脚本使用 **Playwright** 浏览器自动化工具爬取豆瓣电影Top250的剧情简介。相比传统的 requests 库，Playwright 具有以下优势：

✅ **模拟真实浏览器** - 更难被识别为爬虫  
✅ **支持JavaScript** - 可以处理动态加载的内容  
✅ **自动管理Cookie** - 保持登录状态  
✅ **更好的反爬对抗** - 模拟真实用户行为  

## 🚀 快速开始

### 1. 安装依赖

```bash
# 安装 Playwright
pip install playwright

# 安装浏览器（Chromium）
python -m playwright install chromium
```

### 2. 运行脚本

```bash
# 测试模式（前10部电影）
python crawl_with_playwright.py

# 完整模式（全部250部）- 需要修改代码中的 END_INDEX
```

## ⚙️ 配置说明

### 修改爬取范围

在 `crawl_with_playwright.py` 的 `main()` 函数中：

```python
# 测试模式：只爬取前10部
START_INDEX = 0
END_INDEX = 10

# 完整模式：爬取全部250部
START_INDEX = 0
END_INDEX = None  # 或 250
```

### 浏览器显示模式

```python
# 无头模式（后台运行，速度快）
crawler = DoubanPlaywrightCrawler(headless=True)

# 可见模式（显示浏览器窗口，便于调试）
crawler = DoubanPlaywrightCrawler(headless=False)
```

## 📊 输出文件

### douban_top250_playwright_result.csv

**字段**:
- Title - 电影名称
- Director - 导演
- Cast - 主演
- Genre - 类型
- Rating - 评分
- Plot-summary - 剧情简介 ⭐

**编码**: UTF-8 with BOM

## 💡 高级用法

### 1. 添加Cookie（推荐）

如果豆瓣要求登录，可以在浏览器上下文中添加Cookie：

```python
context = browser.new_context(
    viewport={'width': 1920, 'height': 1080},
    user_agent='...',
    # 添加Cookie
    storage_state={
        'cookies': [
            {
                'name': 'cookie_name',
                'value': 'cookie_value',
                'domain': '.douban.com',
                'path': '/'
            }
        ]
    }
)
```

### 2. 截图调试

```python
# 保存页面截图
page.screenshot(path=f'screenshot_{i}.png')
```

### 3. 等待特定元素

```python
# 等待剧情简介元素出现
page.wait_for_selector('span[property="v:summary"]', timeout=10000)
```

## 🔧 故障排除

### Q1: 浏览器下载失败

**解决方案**:
```bash
# 手动下载浏览器
python -m playwright install chromium

# 或使用国内镜像
export PLAYWRIGHT_DOWNLOAD_HOST=https://npmmirror.com/mirrors/playwright
python -m playwright install chromium
```

### Q2: 超时错误

**原因**: 网络慢或豆瓣响应慢

**解决方案**:
- 增加超时时间：`page.set_default_timeout(60000)`
- 增加延迟时间：`delay = random.uniform(3.0, 5.0)`

### Q3: 找不到剧情简介

**原因**: 
- 页面结构变化
- 需要登录
- JavaScript未完全加载

**解决方案**:
1. 使用可见模式查看实际页面：`headless=False`
2. 检查页面源代码
3. 添加Cookie模拟登录
4. 增加等待时间

### Q4: 被豆瓣封禁

**症状**: 频繁出现429错误或验证码

**解决方案**:
1. 增加延迟时间
2. 使用代理IP
3. 降低并发（本脚本是串行的，已经很安全）
4. 添加真实的User-Agent和Cookie

## 📈 性能对比

| 特性 | requests | Playwright |
|------|----------|------------|
| 速度 | 快 | 较慢 |
| 资源占用 | 低 | 高 |
| 反爬能力 | 弱 | 强 |
| JS支持 | 无 | 有 |
| 成功率 | 低（需Cookie） | 高 |
| 适用场景 | 静态页面 | 动态页面 |

## 🎯 最佳实践

1. **先测试小批量**: 先爬取5-10部测试
2. **使用无头模式**: 生产环境用 `headless=True`
3. **合理设置延迟**: 2-4秒比较合适
4. **定期保存进度**: 每20部保存一次
5. **监控成功率**: 如果成功率低于50%，需要调整策略

## 📝 示例输出

```
[1/250] 《肖申克的救赎》
  🌐 正在访问...
  ✅ 成功（356字）
  📝 一场谋杀案使银行家安迪蒙冤入狱...
  ⏳ 等待 3.2 秒...

[2/250] 《霸王别姬》
  🌐 正在访问...
  ✅ 成功（428字）
  📝 段小楼与程蝶衣是一对打小一起长大的师兄弟...
  ⏳ 等待 2.8 秒...
```

## 🔗 相关资源

- [Playwright 官方文档](https://playwright.dev/)
- [Playwright Python API](https://playwright.dev/python/docs/intro)
- [豆瓣电影Top250](https://movie.douban.com/top250)

---

**最后更新**: 2026-04-29  
**版本**: 1.0  
**作者**: AI Assistant
