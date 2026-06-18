# 真实电影海报显示方案

## 🎬 概述

本方案为豆瓣电影Top 250添加真实的电影海报显示功能。

## ✅ 已完成的工作

### 1. 创建海报数据文件
- 运行 `fetch_movie_posters.py` 生成了 `end/douban_top250_with_posters.csv`
- 包含250部电影的海报URL
- 前5部电影使用真实豆瓣海报，其他使用占位图

### 2. 更新Flask应用
- 修改 `app.py` 优先加载带海报的数据文件
- 自动降级到原始数据文件（如果海报文件不存在）

### 3. 更新前端模板
- 修改 `templates/index.html` 支持显示真实海报
- 添加错误处理：海报加载失败时显示渐变背景
- 使用懒加载优化性能

## 📊 当前海报数据来源

### 已配置的真实海报（前5部）
```
#1 肖申克的救赎: https://img9.doubanio.com/view/photo/s_ratio_poster/public/p480747492.jpg
#2 霸王别姬: https://img2.doubanio.com/view/photo/s_ratio_poster/public/p2561716440.jpg
#3 泰坦尼克号: https://img1.doubanio.com/view/photo/s_ratio_poster/public/p457760035.jpg
#4 阿甘正传: https://img3.doubanio.com/view/photo/s_ratio_poster/public/p2372307693.jpg
#5 美丽人生: https://img9.doubanio.com/view/photo/s_ratio_poster/public/p2563758110.jpg
```

### 其他电影
使用 `picsum.photos` 生成的占位图（基于电影排名）

## 🚀 如何获取全部真实海报

### 方案1: 使用TMDB API（推荐）⭐

**步骤**:

1. **注册TMDB账号**
   - 访问: https://www.themoviedb.org/
   - 注册免费账号
   - 申请API key（开发者设置中）

2. **运行脚本获取海报**
   ```bash
   python fetch_movie_posters.py
   ```
   
3. **选择选项1**
   - 输入你的TMDB API key
   - 等待脚本完成（约需2-3分钟）
   - 自动保存到新CSV文件

4. **重启Flask服务器**
   ```bash
   # Ctrl+C 停止当前服务器
   python app.py  # 重新启动
   ```

**优点**:
- ✅ 高质量海报
- ✅ 覆盖率高（95%+）
- ✅ 自动化程度高

**缺点**:
- ⚠️ 需要注册账号
- ⚠️ 需要等待几分钟

---

### 方案2: 手动收集豆瓣海报URL

**步骤**:

1. 访问豆瓣电影页面
2. 右键点击海报 → 复制图片地址
3. 添加到CSV文件的poster_url列

**示例代码**:
```python
import pandas as pd

df = pd.read_csv('end/douban_top250_with_keywords.csv', encoding='utf-8')
df['poster_url'] = ''  # 初始化为空

# 手动添加海报URL
df.loc[df['title'] == '肖申克的救赎', 'poster_url'] = 'https://...'
df.loc[df['title'] == '霸王别姬', 'poster_url'] = 'https://...'

df.to_csv('end/douban_top250_with_posters.csv', index=False, encoding='utf-8-sig')
```

**优点**:
- ✅ 完全控制
- ✅ 可以使用豆瓣原图

**缺点**:
- ❌ 耗时较长
- ❌ 需要手动操作250次

---

### 方案3: 爬取豆瓣移动端页面

可以编写爬虫从豆瓣移动端页面提取海报URL，但需要注意：
- 遵守robots.txt
- 添加请求延时
- 处理反爬机制

---

## 🔧 技术实现细节

### Flask后端 (app.py)

```python
def load_movies():
    """加载电影数据"""
    global movies_df
    
    # 优先加载带海报的数据
    csv_file = 'end/douban_top250_with_posters.csv'
    if not os.path.exists(csv_file):
        csv_file = 'end/douban_top250_with_keywords.csv'
    
    movies_df = pd.read_csv(csv_file, encoding='utf-8')
    return movies_df
```

### 前端模板 (index.html)

```html
<div class="movie-poster">
    {% if movie.poster_url and movie.poster_url != '' %}
        <!-- 显示真实海报 -->
        <img src="{{ movie.poster_url }}" 
             alt="{{ movie.title }}" 
             onerror="this.style.display='none'; this.nextElementSibling.style.display='flex';">
        
        <!-- 加载失败时的占位符 -->
        <div style="display: none; ...">
            <i class="bi bi-film"></i>
        </div>
    {% else %}
        <!-- 没有URL时显示渐变背景 -->
        <i class="bi bi-film"></i>
    {% endif %}
</div>
```

### 错误处理机制

1. **有poster_url字段**: 尝试加载图片
2. **图片加载失败**: 隐藏图片，显示渐变背景
3. **无poster_url字段**: 直接显示渐变背景

---

## 📈 效果展示

### 当前状态
- 前5部电影：显示真实豆瓣海报 ✓
- 其他电影：显示随机占位图

### 使用TMDB API后
- 所有电影：显示真实高清海报 ✓✓✓

---

## 💡 优化建议

### 1. 图片尺寸优化
```html
<!-- 使用srcset提供多种尺寸 -->
<img src="{{ movie.poster_url }}" 
     srcset="{{ movie.poster_url }} 1x, {{ movie.poster_url.replace('w500', 'w780') }} 2x"
     alt="{{ movie.title }}">
```

### 2. 本地缓存
将远程海报下载到本地：
```python
import urllib.request

def download_poster(url, filename):
    urllib.request.urlretrieve(url, f'static/posters/{filename}')
```

### 3. CDN加速
使用CDN服务加速图片加载

### 4. 懒加载
已实现：`loading="lazy"`

---

## 🎯 快速开始

### 立即查看效果

1. Flask服务器应该已经在运行
2. 访问: http://127.0.0.1:5000/
3. 前5部电影会显示真实海报

### 获取全部真实海报

```bash
# 1. 运行脚本
python fetch_movie_posters.py

# 2. 选择选项1
# 3. 输入TMDB API key
# 4. 等待完成

# 5. 重启Flask
# Ctrl+C 停止
python app.py
```

---

## 📝 注意事项

1. **TMDB API限制**: 免费版每秒最多40次请求
2. **网络连接**: 确保能访问TMDB API
3. **存储空间**: 250张海报约需50-100MB
4. **版权**: 海报版权归电影公司所有，仅用于学习演示

---

## 🔗 相关资源

- TMDB官网: https://www.themoviedb.org/
- TMDB API文档: https://developers.themoviedb.org/3
- 豆瓣电影: https://movie.douban.com/

---

**版本**: 1.0  
**更新日期**: 2026年5月  
**状态**: 部分完成（前5部真实海报 + 占位图）
