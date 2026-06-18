# ECharts WordCloud 词云可视化

## 📋 功能概述

本页面使用ECharts的WordCloud组件，从Flask后端API获取豆瓣电影关键词数据，以圆形词云的形式展示高频关键词。

## 🎯 核心特性

### 1. **数据来源**
- API端点: `/api/keywords`
- 统计所有250部电影的TF-IDF关键词
- 展示前100个高频关键词

### 2. **词云形状**
- ✅ **圆形** (shape: 'circle')
- 自动适应容器大小
- 居中对齐

### 3. **颜色方案**
- ✅ **随机颜色** - 每次刷新颜色不同
- 24种预设颜色池
- 包括紫色、蓝色、绿色、粉色等多种色调

### 4. **交互功能**
- 鼠标悬停显示关键词和出现次数
- 点击关键词可在控制台查看详细信息
- 响应式设计，自适应窗口大小

## 🔧 技术实现

### 后端API (`/api/keywords`)

```python
@app.route('/api/keywords')
def api_keywords():
    """关键词统计API"""
    from collections import Counter
    keyword_counter = Counter()
    
    # 统计所有关键词的词频
    for keywords in movies_df['Keywords']:
        if pd.notna(keywords):
            if isinstance(keywords, list):
                keyword_counter.update(keywords)
            elif isinstance(keywords, str):
                kw_list = [kw.strip() for kw in keywords.split(',') if kw.strip()]
                keyword_counter.update(kw_list)
    
    # 获取前100个高频关键词
    top_keywords = keyword_counter.most_common(100)
    
    # 转换为ECharts格式
    wordcloud_data = [
        {'name': keyword, 'value': count}
        for keyword, count in top_keywords
    ]
    
    return jsonify({
        'success': True,
        'total_keywords': len(keyword_counter),
        'top_keywords_count': len(wordcloud_data),
        'data': wordcloud_data
    })
```

### 前端Ajax请求

```javascript
async function loadWordCloud() {
    const response = await fetch('/api/keywords');
    const result = await response.json();
    
    if (result.success) {
        renderWordCloud(result.data);
    }
}
```

### ECharts WordCloud配置

```javascript
const option = {
    series: [{
        type: 'wordCloud',
        shape: 'circle',  // 圆形形状
        left: 'center',
        top: 'center',
        width: '90%',
        height: '90%',
        sizeRange: [12, 80],  // 字体大小范围
        rotationRange: [-45, 45],  // 旋转角度
        rotationStep: 15,
        gridSize: 8,
        
        // 随机颜色
        textStyle: {
            color: function() {
                return getRandomColor();
            }
        },
        
        // 强调效果
        emphasis: {
            focus: 'self',
            textStyle: {
                shadowBlur: 10,
                shadowColor: 'rgba(0, 0, 0, 0.5)'
            }
        },
        
        data: data
    }]
};
```

## 🎨 颜色配置

### 随机颜色函数

```javascript
function getRandomColor() {
    const colors = [
        '#667eea', '#764ba2', '#f093fb', '#f5576c',
        '#4facfe', '#00f2fe', '#43e97b', '#38f9d7',
        '#fa709a', '#fee140', '#30cfd0', '#330867',
        '#a8edea', '#fed6e3', '#ff9a9e', '#fecfef',
        '#ff6b6b', '#feca57', '#48dbfb', '#ff9ff3',
        '#54a0ff', '#5f27cd', '#00d2d3', '#ff9f43'
    ];
    return colors[Math.floor(Math.random() * colors.length)];
}
```

### 自定义颜色方案

如果想使用固定颜色或渐变色，可以修改：

```javascript
// 方案1: 根据词频设置颜色
textStyle: {
    color: function(params) {
        if (params.value > 20) return '#ff6b6b';  // 高频 - 红色
        if (params.value > 10) return '#feca57';  // 中频 - 黄色
        return '#48dbfb';  // 低频 - 蓝色
    }
}

// 方案2: 使用渐变色
textStyle: {
    color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
        { offset: 0, color: '#667eea' },
        { offset: 1, color: '#764ba2' }
    ])
}
```

## 📊 词云参数说明

| 参数 | 值 | 说明 |
|------|-----|------|
| shape | 'circle' | 词云形状（圆形） |
| sizeRange | [12, 80] | 字体大小范围（最小12px，最大80px） |
| rotationRange | [-45, 45] | 文字旋转角度范围 |
| rotationStep | 15 | 旋转角度步长 |
| gridSize | 8 | 网格间距 |
| drawOutOfBound | false | 不绘制边界外的词 |
| layoutAnimation | true | 启用布局动画 |

## 🚀 使用方法

### 1. 启动Flask服务器

```bash
python app.py
```

### 2. 访问词云页面

在浏览器中打开：
```
http://127.0.0.1:5000/wordcloud
```

### 3. 查看效果

- 页面加载时显示loading动画
- Ajax请求获取关键词数据
- 自动生成圆形词云
- 鼠标悬停查看详细信息

## 📝 API响应格式

```json
{
  "success": true,
  "total_keywords": 1447,
  "top_keywords_count": 100,
  "data": [
    {"name": "故事", "value": 27},
    {"name": "爱情", "value": 16},
    {"name": "动画", "value": 16},
    {"name": "展现", "value": 14},
    {"name": "经典", "value": 14},
    ...
  ]
}
```

## 🔍 常见问题

### Q1: 词云没有显示？
**A:** 检查以下几点：
1. Flask服务器是否运行
2. 浏览器控制台是否有错误
3. 网络连接是否正常
4. ECharts WordCloud库是否正确加载

### Q2: 如何改变词云形状？
**A:** 修改`shape`参数：
```javascript
shape: 'circle'     // 圆形
shape: 'cardioid'   // 心形
shape: 'diamond'    // 菱形
shape: 'triangle'   // 三角形
shape: 'pentagon'   // 五边形
shape: 'star'       // 星形
```

### Q3: 如何调整字体大小？
**A:** 修改`sizeRange`参数：
```javascript
sizeRange: [20, 100]  // 最小20px，最大100px
```

### Q4: 如何显示更多关键词？
**A:** 在后端API中修改：
```python
top_keywords = keyword_counter.most_common(200)  # 改为200个
```

## 💡 优化建议

### 1. 性能优化
- 限制最大关键词数量（当前100个）
- 使用防抖处理resize事件
- 考虑使用Web Worker处理大数据

### 2. 用户体验
- 添加加载进度条
- 提供关键词筛选功能
- 支持导出词云图片

### 3. 视觉效果
- 添加背景图案
- 使用主题色系统
- 增加动画效果

## 📦 依赖库

```html
<!-- ECharts -->
<script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>

<!-- ECharts WordCloud -->
<script src="https://cdn.jsdelivr.net/npm/echarts-wordcloud@2.1.0/dist/echarts-wordcloud.min.js"></script>
```

## 🎓 学习要点

1. **Ajax异步请求**: 使用Fetch API获取后端数据
2. **ECharts WordCloud**: 词云图表的配置和使用
3. **随机颜色生成**: JavaScript随机数应用
4. **响应式设计**: 监听窗口resize事件
5. **事件处理**: 点击和悬停事件绑定

---

**版本**: 1.0  
**更新日期**: 2026年5月  
**技术栈**: Flask + ECharts 5.4.3 + ECharts WordCloud 2.1.0 + Bootstrap 5
