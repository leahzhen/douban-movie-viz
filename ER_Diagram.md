# 电影评论系统数据库ER图

## 实体关系图 (ER Diagram)

```
+------------------+       +---------------------+       +------------------+
|     users        |       |      reviews        |       |     movies       |
+------------------+       +---------------------+       +------------------+
| *user_id (PK)    |<------| user_id (FK)        |       | *movie_id (PK)   |
|  username        |       | *review_id (PK)     |------>| movie_id (FK)    |
|  email           |       |  rating             |       |  title           |
|  password_hash   |       |  comment_text       |       |  director        |
|  avatar_url      |       |  created_at         |       |  release_date    |
|  created_at      |       |  updated_at         |       |  genre           |
|  updated_at      |       +---------------------+       |  duration_minutes|
+------------------+                                     |  description     |
                                                         |  poster_url      |
                                                         |  average_rating  |
                                                         |  created_at      |
                                                         |  updated_at      |
                                                         +------------------+
```

## 表结构说明

### 1. 用户表 (users)
- `user_id`: 主键，自增整数
- `username`: 用户名，唯一
- `email`: 邮箱地址，唯一
- `password_hash`: 密码哈希值
- `avatar_url`: 头像URL
- `created_at`: 创建时间
- `updated_at`: 更新时间

### 2. 电影表 (movies)
- `movie_id`: 主键，自增整数
- `title`: 电影标题
- `director`: 导演
- `release_date`: 上映日期
- `genre`: 类型
- `duration_minutes`: 时长（分钟）
- `description`: 描述
- `poster_url`: 海报URL
- `average_rating`: 平均评分
- `created_at`: 创建时间
- `updated_at`: 更新时间

### 3. 评论表 (reviews)
- `review_id`: 主键，自增整数
- `user_id`: 外键，关联用户表
- `movie_id`: 外键，关联电影表
- `rating`: 评分（1-5分）
- `comment_text`: 评论内容
- `created_at`: 创建时间
- `updated_at`: 更新时间

## 关系说明

1. **用户与评论的关系**: 一对多关系
   - 一个用户可以发表多个评论
   - 每个评论只能由一个用户发表

2. **电影与评论的关系**: 一对多关系
   - 一部电影可以有多个评论
   - 每个评论只针对一部电影

## SQL建表语句

完整的SQL建表语句请参考 [movie_review_schema.sql](file:///d:/基础编程期末作业/movie_review_schema.sql) 文件。