# Playwright 安装和运行指南

## ⚠️ 当前状态

Playwright 浏览器正在下载中（约180MB），下载完成后即可使用。

## 📦 安装步骤

### 已完成
✅ Playwright Python 包已安装  
🔄 Chromium 浏览器正在下载...

### 待完成
⏳ 等待浏览器下载完成
⏳ 运行测试脚本

## 🚀 使用方法

### 方式一：等待自动下载完成

浏览器下载完成后，直接运行：

```bash
python crawl_with_playwright.py
```

### 方式二：手动检查安装状态

```bash
# 检查是否安装完成
python -c "from playwright.sync_api import sync_playwright; print('Ready')"

# 如果报错，重新安装
python -m playwright install chromium
```

### 方式三：使用国内镜像加速

如果下载很慢，可以使用国内镜像：

```bash
# 设置镜像环境变量
set PLAYWRIGHT_DOWNLOAD_HOST=https://npmmirror.com/mirrors/playwright

# 重新安装
python -m playwright install chromium
```

## 📝 配置说明

### 修改爬取数量

编辑 `crawl_with_playwright.py` 文件：

```python
# 测试模式（推荐先测试）
END_INDEX = 3  # 只爬取前3部

# 完整模式
END_INDEX = None  # 爬取全部250部
```

### 浏览器显示模式

```python
# 无头模式（后台运行，速度快）
crawler = DoubanPlaywrightCrawler(headless=True)

# 可见模式（显示浏览器，便于调试）
crawler = DoubanPlaywrightCrawler(headless=False)
```

## 🎯 预期效果

成功运行后，您将看到：

```
[1/250] 《肖申克的救赎》
  🌐 正在访问...
  ✅ 成功（356字）
  📝 一场谋杀案使银行家安迪蒙冤入狱...
  
[2/250] 《霸王别姬》
  🌐 正在访问...
  ✅ 成功（428字）
  📝 段小楼与程蝶衣是一对打小一起长大的师兄弟...
```

输出文件：`douban_top250_playwright_result.csv`

## ⚡ 性能提示

- **速度**: 比 requests 慢（因为要启动浏览器）
- **成功率**: 更高（能处理JavaScript和动态内容）
- **资源**: 占用更多内存和CPU
- **建议**: 先用小批量测试，成功后再爬取全部

## 🔧 故障排除

### 问题1: 下载很慢

**解决**: 使用国内镜像（见上方"方式三"）

### 问题2: 安装失败

**解决**: 
```bash
# 清除缓存后重新安装
pip uninstall playwright
pip install playwright
python -m playwright install chromium
```

### 问题3: 运行时错误

**解决**:
```bash
# 检查安装
python -m playwright install

# 验证
python -c "from playwright.sync_api import sync_playwright; print('OK')"
```

## 📊 与其他方法对比

| 方法 | 优点 | 缺点 | 适用场景 |
|------|------|------|----------|
| requests | 快速、轻量 | 需要Cookie，无法处理JS | 静态页面 |
| Playwright | 强大、智能 | 较慢、资源占用大 | 动态页面、需要登录 |
| Selenium | 成熟、稳定 | 配置复杂 | 传统项目 |

## 💡 建议

1. **先测试**: 用3-5部电影测试
2. **观察成功率**: 如果成功率高，再扩大范围
3. **合理延迟**: 2-4秒比较合适
4. **监控资源**: 注意内存和CPU使用

---

**状态**: 等待浏览器下载完成  
**预计时间**: 5-15分钟（取决于网速）  
**下一步**: 运行 `python crawl_with_playwright.py`
