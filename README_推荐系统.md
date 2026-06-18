# 基于内容的电影推荐系统

## 📋 项目概述

本项目使用Scikit-learn库实现了基于内容的电影推荐算法，通过分析电影的类型、导演、主演等特征，为用户推荐相似的电影。

## 🎯 核心功能

### 1. 数据预处理
- 从CSV文件读取电影数据
- 提取导演、主演、类型、地区等特征
- 将多个特征拼接成一个特征字符串

### 2. 特征向量化
- 使用`TfidfVectorizer`对特征文本进行向量化
- 支持unigram和bigram（单个词和词组）
- 最大特征数设置为5000

### 3. 相似度计算
- 使用余弦相似度算法计算电影之间的相似度
- 生成250×250的相似度矩阵

### 4. 推荐函数
```python
get_recommendations(title, df_processed, cosine_sim, top_n=5)
```
- **输入**: 电影标题
- **输出**: 相似度最高的前N部电影（排除自身）
- **返回**: 包含排名、标题、年份、地区、类型、评分、导演、主演和相似度分数的DataFrame

## 🚀 使用方法

### 方法1: 运行测试脚本（快速体验）

```bash
python test_recommendation.py
```

会自动测试4部电影的推荐结果：
- 肖申克的救赎
- 霸王别姬
- 千与千寻
- 泰坦尼克号

### 方法2: 运行完整交互式版本

```bash
python content_based_recommendation.py
```

提供交互式界面，可以输入任意电影名称获取推荐。

## 📊 测试结果示例

### 《肖申克的救赎》推荐结果
1. **绿里奇迹** (相似度: 0.2721) - 同导演弗兰克·德拉邦特
2. **记忆碎片** (相似度: 0.1497) - 悬疑剧情类
3. **上帝之城** (相似度: 0.1488) - 犯罪剧情类

### 《霸王别姬》推荐结果
1. **春光乍泄** (相似度: 0.2635) - 同性题材，张国荣主演
2. **断背山** (相似度: 0.1681) - 同性爱情题材
3. **阳光灿烂的日子** (相似度: 0.1613) - 姜文导演

### 《千与千寻》推荐结果
1. **幽灵公主** (相似度: 0.2023) - 宫崎骏作品
2. **风之谷** (相似度: 0.2023) - 宫崎骏作品
3. **龙猫** (相似度: 0.2005) - 宫崎骏作品

### 《泰坦尼克号》推荐结果
1. **禁闭岛** (相似度: 0.2872) - 莱昂纳多主演
2. **猫鼠游戏** (相似度: 0.2061) - 莱昂纳多主演
3. **盗梦空间** (相似度: 0.2026) - 莱昂纳多主演

## 🔧 技术实现细节

### 关键代码片段

#### 1. 特征提取
```python
# 从director_cast字段提取信息
df_processed['Director'] = directors  # 导演
df_processed['Cast'] = casts          # 主演
df_processed['Genre'] = genres        # 类型
df_processed['Region'] = regions      # 地区

# 拼接特征字符串
df_processed['Features'] = df_processed.apply(
    lambda row: f"{row['Genre']} {row['Director']} {row['Cast']} {row['Region']}",
    axis=1
)
```

#### 2. TF-IDF向量化
```python
from sklearn.feature_extraction.text import TfidfVectorizer

tfidf_vectorizer = TfidfVectorizer(
    stop_words=None,          # 不过滤停用词
    max_features=5000,        # 最大特征数
    ngram_range=(1, 2)        # unigram和bigram
)

tfidf_matrix = tfidf_vectorizer.fit_transform(features)
```

#### 3. 余弦相似度计算
```python
from sklearn.metrics.pairwise import cosine_similarity

cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)
```

#### 4. 推荐函数
```python
def get_recommendations(title, df_processed, cosine_sim, top_n=5):
    # 查找电影索引
    idx = df_processed[df_processed['title'] == title].index[0]
    
    # 获取相似度分数
    sim_scores = list(enumerate(cosine_sim[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    
    # 排除自身，取前top_n个
    sim_scores = sim_scores[1:top_n+1]
    
    # 返回推荐电影
    movie_indices = [i[0] for i in sim_scores]
    recommendations = df_processed.iloc[movie_indices]
    
    return recommendations
```

## 📁 文件说明

- `content_based_recommendation.py` - 完整版推荐系统（交互式）
- `test_recommendation.py` - 测试版推荐系统（自动测试）
- `end/douban_top250_with_keywords.csv` - 电影数据源

## 💡 算法优势

1. **基于内容** - 不依赖用户行为数据，适合冷启动场景
2. **可解释性强** - 推荐理由清晰（相同导演、类型、演员等）
3. **计算高效** - TF-IDF + 余弦相似度，适合中小规模数据集
4. **灵活可调** - 可以调整特征权重、相似度阈值等参数

## 🔍 推荐效果分析

### 成功案例
- **同导演推荐**: 宫崎骏作品互相推荐准确度高
- **同演员推荐**: 莱昂纳多主演的电影能相互推荐
- **同类型推荐**: 动画、犯罪、爱情等类型分类准确

### 改进方向
1. 增加剧情简介的权重
2. 引入关键词（Keywords）作为特征
3. 使用更高级的词向量模型（如Word2Vec、BERT）
4. 结合协同过滤算法形成混合推荐

## 📝 依赖库

```bash
pip install pandas numpy scikit-learn
```

## 🎓 学习要点

1. **TF-IDF原理**: 词频-逆文档频率，衡量词语重要性
2. **余弦相似度**: 计算向量夹角余弦值，范围[-1, 1]
3. **特征工程**: 如何从非结构化文本中提取有用特征
4. **推荐系统基础**: 基于内容的推荐 vs 协同过滤

## ⚙️ 参数调优建议

```python
# TfidfVectorizer参数调整
tfidf_vectorizer = TfidfVectorizer(
    max_features=10000,     # 增加特征数量
    min_df=2,              # 最小文档频率
    max_df=0.95,           # 最大文档频率
    ngram_range=(1, 3),    # 使用trigram
    sublinear_tf=True      # 使用对数TF
)
```

---

**开发者**: 基础编程期末作业项目
**日期**: 2026年5月
**版本**: 1.0
