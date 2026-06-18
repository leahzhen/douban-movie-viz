# ECharts水平柱状图 - 电影详情页情感分析可视化

## 📊 功能说明

在电影详情页面（movie_detail.html）中添加了一个ECharts水平柱状图，用于可视化展示：
- **X轴**: 电影评分（0-10分）
- **Y轴**: 电影名称
- **颜色**: 根据情感得分（Sentiment-score）动态变化

## 🎨 颜色规则

| 情感分类 | 情感得分范围 | 颜色 | 说明 |
|---------|------------|------|------|
| 积极情感 | >= 0.6 | 🟢 绿色 (#52c41a) | 正面情绪较强 |
| 中性情感 | 0.4 - 0.6 | 🟡 黄色 (#faad14) | 情绪较为平和 |
| 消极情感 | < 0.4 | 🔴 红色 (#ff4d4f) | 负面情绪较强 |

## 💻 JavaScript代码实现

### 1. 引入ECharts库

```html
<!-- 在</body>标签前添加 -->
<script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
```

### 2. 创建图表容器

```html
<div class="info-section">
    <h2>📊 情感分析可视化</h2>
    <div id="sentiment-chart" style="width: 100%; height: 400px;"></div>
</div>
```

### 3. 核心JavaScript代码

```javascript
// 获取电影数据（从Jinja2模板变量）
const movieData = {
    title: '{{ movie.title }}',
    rating: {{ movie.rating }},
    sentimentScore: {{ movie['Sentiment-score'] }},
    rank: {{ movie.rank }}
};

// 初始化ECharts实例
const chartDom = document.getElementById('sentiment-chart');
const myChart = echarts.init(chartDom);

// 根据情感得分确定颜色
function getSentimentColor(score) {
    if (score >= 0.6) {
        return '#52c41a'; // 绿色 - 积极
    } else if (score >= 0.4) {
        return '#faad14'; // 黄色 - 中性
    } else {
        return '#ff4d4f'; // 红色 - 消极
    }
}

// 获取情感分类标签
function getSentimentLabel(score) {
    if (score >= 0.6) {
        return '积极情感';
    } else if (score >= 0.4) {
        return '中性情感';
    } else {
        return '消极情感';
    }
}

const sentimentColor = getSentimentColor(movieData.sentimentScore);
const sentimentLabel = getSentimentLabel(movieData.sentimentScore);

// 配置选项 - 水平柱状图
const option = {
    title: {
        text: `${movieData.title} - 评分与情感分析`,
        left: 'center',
        textStyle: {
            fontSize: 16,
            fontWeight: 'bold'
        }
    },
    tooltip: {
        trigger: 'axis',
        axisPointer: {
            type: 'shadow'
        },
        formatter: function(params) {
            const data = params[0];
            return `
                <div style="padding: 10px;">
                    <strong>${data.name}</strong><br/>
                    评分: ${data.value}<br/>
                    情感得分: ${movieData.sentimentScore}<br/>
                    情感分类: <span style="color: ${sentimentColor}; font-weight: bold;">${sentimentLabel}</span>
                </div>
            `;
        }
    },
    grid: {
        left: '3%',
        right: '15%',
        bottom: '3%',
        top: '15%',
        containLabel: true
    },
    xAxis: {
        type: 'value',
        name: '评分',
        min: 0,
        max: 10,
        axisLabel: {
            formatter: '{value} 分'
        },
        splitLine: {
            lineStyle: {
                type: 'dashed'
            }
        }
    },
    yAxis: {
        type: 'category',
        data: [movieData.title],
        axisLabel: {
            fontSize: 14,
            fontWeight: 'bold',
            interval: 0,
            rotate: 0
        }
    },
    series: [
        {
            name: '电影评分',
            type: 'bar',
            data: [
                {
                    value: movieData.rating,
                    itemStyle: {
                        color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
                            { offset: 0, color: sentimentColor },
                            { offset: 1, color: adjustColor(sentimentColor, -20) }
                        ])
                    }
                }
            ],
            barWidth: '50%',
            label: {
                show: true,
                position: 'right',
                formatter: function(params) {
                    return `${params.value} 分\n情感: ${movieData.sentimentScore}`;
                },
                fontSize: 13,
                fontWeight: 'bold',
                color: '#333'
            },
            markLine: {
                symbol: 'none',
                data: [
                    {
                        xAxis: 6,
                        lineStyle: {
                            color: '#52c41a',
                            type: 'dashed',
                            width: 2
                        },
                        label: {
                            formatter: '积极阈值',
                            position: 'insideStartTop'
                        }
                    },
                    {
                        xAxis: 4,
                        lineStyle: {
                            color: '#ff4d4f',
                            type: 'dashed',
                            width: 2
                        },
                        label: {
                            formatter: '消极阈值',
                            position: 'insideEndTop'
                        }
                    }
                ]
            }
        }
    ]
};

// 辅助函数：调整颜色亮度
function adjustColor(color, amount) {
    const num = parseInt(color.replace('#', ''), 16);
    const r = Math.min(255, Math.max(0, (num >> 16) + amount));
    const g = Math.min(255, Math.max(0, ((num >> 8) & 0x00FF) + amount));
    const b = Math.min(255, Math.max(0, (num & 0x0000FF) + amount));
    return `#${((r << 16) | (g << 8) | b).toString(16).padStart(6, '0')}`;
}

// 设置配置项
myChart.setOption(option);

// 响应式：窗口大小改变时重新渲染
window.addEventListener('resize', function() {
    myChart.resize();
});
```

## ✨ 图表特性

### 1. **水平柱状图**
- X轴显示评分（0-10分）
- Y轴显示电影名称
- 柱子宽度为50%

### 2. **渐变色效果**
- 使用LinearGradient创建从左到右的渐变
- 起始颜色：情感分类颜色
- 结束颜色：暗20度的同色系颜色

### 3. **参考线（MarkLine）**
- **绿色虚线**（x=6）：积极情感阈值
- **红色虚线**（x=4）：消极情感阈值
- 帮助用户快速判断评分区间

### 4. **交互提示（Tooltip）**
- 鼠标悬停显示详细信息
- 包含：电影名、评分、情感得分、情感分类
- 情感分类用对应颜色高亮显示

### 5. **数据标签**
- 柱子右侧显示评分和情感得分
- 字体加粗，清晰易读

### 6. **响应式设计**
- 监听窗口resize事件
- 自动调整图表大小

## 🎯 使用示例

### 示例1: 积极情感电影
```
电影: 肖申克的救赎
评分: 9.7
情感得分: 0.9999
颜色: 🟢 绿色
```

### 示例2: 中性情感电影
```
电影: 杀人回忆
评分: 8.9
情感得分: 0.4728
颜色: 🟡 黄色
```

### 示例3: 消极情感电影
```
电影: 惊魂记
评分: 9.0
情感得分: 0.0055
颜色: 🔴 红色
```

## 🔧 自定义配置

### 修改颜色阈值
```javascript
function getSentimentColor(score) {
    if (score >= 0.7) {  // 调整为0.7
        return '#52c41a';
    } else if (score >= 0.3) {  // 调整为0.3
        return '#faad14';
    } else {
        return '#ff4d4f';
    }
}
```

### 修改图表尺寸
```html
<div id="sentiment-chart" style="width: 100%; height: 500px;"></div>
```

### 修改参考线位置
```javascript
markLine: {
    data: [
        { xAxis: 7, ... },  // 调整阈值
        { xAxis: 3, ... }
    ]
}
```

## 📝 注意事项

1. **Jinja2语法**: 代码中的`{{ movie.xxx }}`是Jinja2模板语法，会在服务器端渲染成实际数据
2. **Linter警告**: IDE可能会显示语法错误，这是因为linter无法识别Jinja2语法，但实际运行是正常的
3. **CDN加载**: 确保网络连接正常，能够访问jsdelivr CDN
4. **浏览器兼容**: ECharts 5.x支持现代浏览器（Chrome、Firefox、Safari、Edge等）

## 🚀 查看效果

1. 启动Flask服务器：
   ```bash
   python app.py
   ```

2. 访问任意电影详情页，例如：
   ```
   http://127.0.0.1:5000/movie/1
   ```

3. 滚动到页面底部，即可看到"📊 情感分析可视化"图表

---

**版本**: 1.0  
**更新日期**: 2026年5月  
**技术栈**: Flask + Jinja2 + ECharts 5.4.3
