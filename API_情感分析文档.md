# 情感分析API使用文档

## 📋 API概述

本API提供豆瓣电影情感分析的统计数据，返回JSON格式数据，可直接用于前端ECharts图表展示。

## 🔗 API端点

### 基础URL
```
http://127.0.0.1:5000/api/sentiment
```

### 请求方式
- **Method**: GET
- **Content-Type**: application/json

## 📊 响应数据结构

### 成功响应示例

```json
{
  "success": true,
  "total_movies": 250,
  "statistics": {
    "average": 0.9597,
    "max": 1.0,
    "min": 0.0055,
    "median": 0.9997
  },
  "classification": {
    "positive": {
      "count": 240,
      "percentage": 96.0,
      "label": "积极情感",
      "threshold": ">= 0.6"
    },
    "neutral": {
      "count": 2,
      "percentage": 0.8,
      "label": "中性情感",
      "threshold": "0.4 - 0.6"
    },
    "negative": {
      "count": 8,
      "percentage": 3.2,
      "label": "消极情感",
      "threshold": "< 0.4"
    }
  },
  "pie_chart_data": [
    {"value": 240, "name": "积极 (96.0%)"},
    {"value": 2, "name": "中性 (0.8%)"},
    {"value": 8, "name": "消极 (3.2%)"}
  ],
  "bar_chart_data": {
    "categories": ["积极情感", "中性情感", "消极情感"],
    "values": [240, 2, 8],
    "percentages": [96.0, 0.8, 3.2]
  },
  "top_positive_movies": [...],
  "top_neutral_movies": [...],
  "top_negative_movies": [...]
}
```

## 🔑 字段说明

### 顶层字段

| 字段 | 类型 | 说明 |
|------|------|------|
| success | boolean | 请求是否成功 |
| total_movies | integer | 总电影数量 |
| statistics | object | 统计数据 |
| classification | object | 分类统计 |
| pie_chart_data | array | ECharts饼图数据 |
| bar_chart_data | object | ECharts柱状图数据 |
| top_positive_movies | array | 积极情感电影列表（前10） |
| top_neutral_movies | array | 中性情感电影列表 |
| top_negative_movies | array | 消极情感电影列表 |

### statistics 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| average | float | 平均情感得分 |
| max | float | 最高情感得分 |
| min | float | 最低情感得分 |
| median | float | 中位数 |

### classification 字段

每个分类包含：
- **count**: 电影数量
- **percentage**: 百分比
- **label**: 中文标签
- **threshold**: 阈值范围

### 情感分类标准

| 分类 | 阈值 | 说明 |
|------|------|------|
| 积极情感 | >= 0.6 | 正面情绪较强 |
| 中性情感 | 0.4 - 0.6 | 情绪较为平和 |
| 消极情感 | < 0.4 | 负面情绪较强 |

## 💻 前端调用示例

### 1. JavaScript Fetch API

```javascript
async function getSentimentData() {
    try {
        const response = await fetch('http://127.0.0.1:5000/api/sentiment');
        const data = await response.json();
        
        if (data.success) {
            console.log('总电影数:', data.total_movies);
            console.log('积极情感:', data.classification.positive.count);
            console.log('中性情感:', data.classification.neutral.count);
            console.log('消极情感:', data.classification.negative.count);
        }
    } catch (error) {
        console.error('Error:', error);
    }
}
```

### 2. ECharts 饼图配置

```javascript
// 获取数据后初始化饼图
const pieChart = echarts.init(document.getElementById('pie-chart'));

const option = {
    tooltip: {
        trigger: 'item',
        formatter: '{b}: {c} ({d}%)'
    },
    series: [{
        name: '情感分布',
        type: 'pie',
        radius: '60%',
        data: data.pie_chart_data  // 直接使用API返回的数据
    }]
};

pieChart.setOption(option);
```

### 3. ECharts 柱状图配置

```javascript
// 获取数据后初始化柱状图
const barChart = echarts.init(document.getElementById('bar-chart'));

const option = {
    xAxis: {
        type: 'category',
        data: data.bar_chart_data.categories
    },
    yAxis: {
        type: 'value'
    },
    series: [{
        name: '电影数量',
        type: 'bar',
        data: data.bar_chart_data.values
    }]
};

barChart.setOption(option);
```

## 🌐 访问方式

### 方法1: 直接访问API
在浏览器中打开：
```
http://127.0.0.1:5000/api/sentiment
```

### 方法2: 使用可视化仪表板
在浏览器中打开：
```
http://127.0.0.1:5000/sentiment-dashboard
```

这将显示完整的ECharts可视化界面，包括：
- 统计卡片（总数、平均分、最高分、最低分）
- 情感分布饼图
- 情感分布柱状图
- 各分类电影列表

### 方法3: 使用测试脚本

```bash
python test_sentiment_api.py
```

这会发送API请求并在控制台显示结果，同时保存完整JSON到文件。

## 📝 Python调用示例

```python
import requests
import json

# 发送请求
response = requests.get('http://127.0.0.1:5000/api/sentiment')

# 解析JSON
data = response.json()

# 使用数据
if data['success']:
    print(f"总电影数: {data['total_movies']}")
    print(f"积极情感: {data['classification']['positive']['count']}部")
    print(f"中性情感: {data['classification']['neutral']['count']}部")
    print(f"消极情感: {data['classification']['negative']['count']}部")
```

## ⚙️ 错误处理

### 错误响应示例

```json
{
  "error": "无法加载电影数据"
}
```

### 常见错误码

| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 数据格式错误（缺少情感得分字段） |
| 500 | 服务器错误（无法加载数据） |

## 🎨 ECharts集成完整示例

参考文件：`templates/sentiment_dashboard.html`

该文件包含完整的ECharts集成示例，展示了：
1. 如何从API获取数据
2. 如何配置饼图和柱状图
3. 如何动态渲染电影列表
4. 响应式布局设计

## 📊 数据统计结果（当前）

基于250部豆瓣Top250电影的情感分析：

- **积极情感**: 240部 (96.0%)
- **中性情感**: 2部 (0.8%)
- **消极情感**: 8部 (3.2%)
- **平均情感分**: 0.9597

这说明豆瓣Top250电影的剧情简介整体偏向正面情感。

## 🔧 自定义配置

如需调整情感分类阈值，可修改 `app.py` 中的以下代码：

```python
# 当前阈值
positive_count = int((sentiment_scores >= 0.6).sum())
neutral_count = int(((sentiment_scores >= 0.4) & (sentiment_scores < 0.6)).sum())
negative_count = int((sentiment_scores < 0.4).sum())

# 可调整为其他阈值，例如：
# positive: >= 0.7
# neutral: 0.3 - 0.7
# negative: < 0.3
```

## 📞 技术支持

如有问题，请检查：
1. Flask服务器是否正在运行
2. CSV文件是否存在且包含Sentiment-score列
3. 网络连接是否正常

---

**版本**: 1.0  
**更新日期**: 2026年5月  
**作者**: 基础编程期末作业项目
