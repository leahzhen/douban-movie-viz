# Flask 电影评论API

基于Flask的电影评论查询和情感分析API服务。

## 📋 功能特性

- ✅ 查询指定电影的所有评论
- ✅ 计算平均评分
- ✅ 情感分析（正面/中性/负面）
- ✅ 计算情感正负面比例
- ✅ JSON格式返回数据

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install flask mysql-connector-python snownlp requests -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 2. 配置数据库

修改 `app.py` 和 `init_database.py` 中的数据库配置：

```python
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'your_password',  # 修改为您的MySQL密码
    'database': 'douban_movies'
}
```

### 3. 初始化数据库

```bash
python init_database.py
```

这将：
- 创建 `douban_movies` 数据库
- 创建 movies、users、comments 表
- 从CSV文件导入电影数据
- 生成示例评论数据

### 4. 启动Flask服务器

```bash
python app.py
```

服务器将在 `http://localhost:5000` 启动。

### 5. 测试API

```bash
python test_api.py
```

## 📡 API接口

### 1. 健康检查

**请求:**
```
GET /api/health
```

**响应:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01 12:00:00"
}
```

### 2. 获取电影评论详情

**请求:**
```
GET /api/movie/{movie_id}
```

**参数:**
- `movie_id`: 电影ID（路径参数）

**响应示例:**
```json
{
  "success": true,
  "data": {
    "movie": {
      "id": 1,
      "rank": 1,
      "title": "肖申克的救赎",
      "rating": 9.7,
      "director": "弗兰克·德拉邦特",
      "actors": "蒂姆·罗宾斯...",
      "year": "1994",
      "region": "美国",
      "genre": "犯罪 剧情"
    },
    "total_comments": 10,
    "average_rating": 4.5,
    "sentiment_analysis": {
      "positive": 7,
      "neutral": 2,
      "negative": 1,
      "positive_ratio": 70.0,
      "neutral_ratio": 20.0,
      "negative_ratio": 10.0,
      "average_sentiment_score": 0.7823
    },
    "comments": [
      {
        "id": 1,
        "user_id": 1,
        "username": "张三",
        "rating": 5,
        "comment_text": "非常精彩的电影，强烈推荐！",
        "created_at": "2024-01-01 12:00:00",
        "sentiment": {
          "score": 0.95,
          "sentiment": "positive"
        }
      }
    ]
  }
}
```

### 3. 获取电影评论摘要

**请求:**
```
GET /api/movie/{movie_id}/summary
```

**参数:**
- `movie_id`: 电影ID（路径参数）

**响应示例:**
```json
{
  "success": true,
  "data": {
    "movie": {
      "id": 1,
      "title": "肖申克的救赎",
      "rating": 9.7
    },
    "statistics": {
      "total_comments": 10,
      "average_rating": 4.5,
      "max_rating": 5.0,
      "min_rating": 3.0
    },
    "sentiment_analysis": {
      "positive": 7,
      "neutral": 2,
      "negative": 1,
      "positive_ratio": 70.0,
      "neutral_ratio": 20.0,
      "negative_ratio": 10.0,
      "average_sentiment_score": 0.7823
    }
  }
}
```

## 🔧 使用示例

### Python requests

```python
import requests

# 获取电影评论详情
response = requests.get('http://localhost:5000/api/movie/1')
data = response.json()

if data['success']:
    movie = data['data']['movie']
    sentiment = data['data']['sentiment_analysis']
    
    print(f"电影: {movie['title']}")
    print(f"平均评分: {data['data']['average_rating']}")
    print(f"积极评价: {sentiment['positive_ratio']}%")
    print(f"消极评价: {sentiment['negative_ratio']}%")
```

### cURL

```bash
# 获取电影评论详情
curl http://localhost:5000/api/movie/1

# 获取电影评论摘要
curl http://localhost:5000/api/movie/1/summary
```

### JavaScript Fetch

```javascript
fetch('http://localhost:5000/api/movie/1')
  .then(response => response.json())
  .then(data => {
    if (data.success) {
      console.log('电影:', data.data.movie.title);
      console.log('平均评分:', data.data.average_rating);
      console.log('情感分析:', data.data.sentiment_analysis);
    }
  });
```

## 📊 数据库结构

### movies 表
- id: 电影ID（主键）
- rank: 排名
- title: 标题
- rating: 评分
- director: 导演
- actors: 主演
- year: 年份
- region: 地区
- genre: 类型

### users 表
- id: 用户ID（主键）
- username: 用户名
- email: 邮箱

### comments 表
- id: 评论ID（主键）
- movie_id: 电影ID（外键）
- user_id: 用户ID
- username: 用户名
- rating: 评分（1-5）
- comment_text: 评论内容
- sentiment_score: 情感得分
- sentiment_type: 情感类型（positive/neutral/negative）

## 🎯 情感分析说明

使用 SnowNLP 进行中文情感分析：

- **情感得分范围**: 0-1
- **分类标准**:
  - 积极 (positive): score >= 0.6
  - 中性 (neutral): 0.4 < score < 0.6
  - 消极 (negative): score <= 0.4

## ⚠️ 注意事项

1. **数据库配置**: 确保修改正确的MySQL密码
2. **依赖安装**: 首次运行需要安装所有依赖包
3. **端口占用**: 默认使用5000端口，如有冲突请修改
4. **数据准备**: 运行前需要先执行 `init_database.py` 初始化数据

## 🐛 常见问题

### Q: 数据库连接失败
A: 检查MySQL是否启动，确认用户名和密码正确

### Q: 找不到模块
A: 运行 `pip install -r requirements.txt` 安装依赖

### Q: 端口被占用
A: 修改 `app.py` 中的端口号，或关闭占用5000端口的程序

## 📝 项目文件

- `app.py` - Flask主应用
- `init_database.py` - 数据库初始化脚本
- `test_api.py` - API测试脚本
- `requirements.txt` - 依赖列表
- `README_API.md` - 本说明文档

## 📄 License

MIT License
