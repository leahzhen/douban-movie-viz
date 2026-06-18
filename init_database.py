import mysql.connector
from mysql.connector import Error
import csv
import os


# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '123456'
}


def create_database():
    """创建数据库"""
    connection = None
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        # 创建数据库
        cursor.execute("CREATE DATABASE IF NOT EXISTS douban_movies CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print("✓ 数据库 'douban_movies' 创建成功或已存在")
        
        cursor.close()
        return True
    
    except Error as e:
        print(f"✗ 创建数据库失败: {e}")
        return False
    
    finally:
        if connection and connection.is_connected():
            connection.close()


def create_tables():
    """创建数据表"""
    db_config = DB_CONFIG.copy()
    db_config['database'] = 'douban_movies'
    
    connection = None
    try:
        connection = mysql.connector.connect(**db_config)
        cursor = connection.cursor()
        
        # 创建电影表
        create_movies_table = """
            CREATE TABLE IF NOT EXISTS movies (
                id INT PRIMARY KEY AUTO_INCREMENT,
                rank INT NOT NULL COMMENT '排名',
                title VARCHAR(500) NOT NULL COMMENT '电影标题',
                rating DECIMAL(3,1) COMMENT '评分',
                eval_count VARCHAR(50) COMMENT '评价人数',
                quote TEXT COMMENT '短评',
                director VARCHAR(500) COMMENT '导演',
                actors TEXT COMMENT '主演',
                year VARCHAR(20) COMMENT '年份',
                region VARCHAR(100) COMMENT '地区',
                genre VARCHAR(200) COMMENT '类型',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                INDEX idx_rank (rank),
                INDEX idx_rating (rating)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='电影信息表';
        """
        
        # 创建用户表
        create_users_table = """
            CREATE TABLE IF NOT EXISTS users (
                id INT PRIMARY KEY AUTO_INCREMENT,
                username VARCHAR(100) NOT NULL UNIQUE COMMENT '用户名',
                email VARCHAR(200) COMMENT '邮箱',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_username (username)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';
        """
        
        # 创建评论表
        create_comments_table = """
            CREATE TABLE IF NOT EXISTS comments (
                id INT PRIMARY KEY AUTO_INCREMENT,
                movie_id INT NOT NULL COMMENT '电影ID',
                user_id INT COMMENT '用户ID',
                username VARCHAR(100) COMMENT '用户名',
                rating INT COMMENT '评分(1-5)',
                comment_text TEXT COMMENT '评论内容',
                sentiment_score DECIMAL(5,4) COMMENT '情感得分',
                sentiment_type VARCHAR(20) COMMENT '情感类型(positive/neutral/negative)',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (movie_id) REFERENCES movies(id) ON DELETE CASCADE,
                INDEX idx_movie_id (movie_id),
                INDEX idx_user_id (user_id),
                INDEX idx_sentiment (sentiment_type)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='评论表';
        """
        
        cursor.execute(create_movies_table)
        print("✓ 电影表 'movies' 创建成功")
        
        cursor.execute(create_users_table)
        print("✓ 用户表 'users' 创建成功")
        
        cursor.execute(create_comments_table)
        print("✓ 评论表 'comments' 创建成功")
        
        connection.commit()
        cursor.close()
        return True
    
    except Error as e:
        print(f"✗ 创建表失败: {e}")
        return False
    
    finally:
        if connection and connection.is_connected():
            connection.close()


def import_movies_from_csv(csv_file):
    """从CSV文件导入电影数据"""
    if not os.path.exists(csv_file):
        print(f"✗ CSV文件不存在: {csv_file}")
        return False
    
    db_config = DB_CONFIG.copy()
    db_config['database'] = 'douban_movies'
    
    connection = None
    try:
        connection = mysql.connector.connect(**db_config)
        cursor = connection.cursor()
        
        # 清空现有数据
        cursor.execute("DELETE FROM movies")
        print("✓ 已清空电影表数据")
        
        # 读取CSV文件
        with open(csv_file, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            
            insert_query = """
                INSERT INTO movies (rank, title, rating, eval_count, quote, 
                                   director, actors, year, region, genre)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            count = 0
            for row in reader:
                try:
                    # 处理空值
                    rank = int(row['rank']) if row['rank'] else None
                    title = row['title'] if row['title'] else ''
                    rating = float(row['rating']) if row['rating'] else None
                    eval_count = row['eval_count'] if row['eval_count'] else ''
                    quote = row['quote'] if row['quote'] else ''
                    director = row.get('director', '') if row.get('director') else ''
                    actors = row.get('actors', '') if row.get('actors') else ''
                    year = row.get('year', '') if row.get('year') else ''
                    region = row.get('region', '') if row.get('region') else ''
                    genre = row.get('genre', '') if row.get('genre') else ''
                    
                    cursor.execute(insert_query, (
                        rank, title, rating, eval_count, quote,
                        director, actors, year, region, genre
                    ))
                    count += 1
                    
                except Exception as e:
                    print(f"⚠ 导入第{count+1}行数据失败: {e}")
                    continue
        
        connection.commit()
        print(f"✓ 成功导入 {count} 条电影数据")
        cursor.close()
        return True
    
    except Error as e:
        print(f"✗ 导入数据失败: {e}")
        return False
    
    finally:
        if connection and connection.is_connected():
            connection.close()


def generate_sample_comments():
    """生成示例评论数据"""
    db_config = DB_CONFIG.copy()
    db_config['database'] = 'douban_movies'
    
    connection = None
    try:
        connection = mysql.connector.connect(**db_config)
        cursor = connection.cursor()
        
        # 清空现有评论
        cursor.execute("DELETE FROM comments")
        print("✓ 已清空评论表数据")
        
        # 获取所有电影ID
        cursor.execute("SELECT id, title FROM movies LIMIT 10")
        movies = cursor.fetchall()
        
        if not movies:
            print("⚠ 没有电影数据，无法生成评论")
            return False
        
        # 示例用户
        users = [
            (1, '张三'),
            (2, '李四'),
            (3, '王五'),
            (4, '赵六'),
            (5, '钱七')
        ]
        
        # 插入用户
        for user_id, username in users:
            try:
                cursor.execute(
                    "INSERT IGNORE INTO users (id, username) VALUES (%s, %s)",
                    (user_id, username)
                )
            except:
                pass
        
        # 示例评论内容
        sample_comments = [
            ("非常精彩的电影，强烈推荐！", 5, 0.95, 'positive'),
            ("剧情紧凑，演员演技在线", 5, 0.88, 'positive'),
            ("值得一看的好电影", 4, 0.82, 'positive'),
            ("还不错，但有些地方略显拖沓", 3, 0.55, 'neutral'),
            ("一般般吧，没有想象中好", 3, 0.45, 'neutral'),
            ("失望，不推荐观看", 2, 0.25, 'negative'),
            ("太无聊了，浪费时间", 1, 0.15, 'negative'),
            ("经典之作，百看不厌", 5, 0.92, 'positive'),
            ("感人至深，催人泪下", 5, 0.90, 'positive'),
            ("拍摄手法独特，很有艺术感", 4, 0.78, 'positive'),
        ]
        
        import random
        random.seed(42)
        
        insert_query = """
            INSERT INTO comments (movie_id, user_id, username, rating, 
                                 comment_text, sentiment_score, sentiment_type)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        
        count = 0
        for movie_id, movie_title in movies:
            # 为每部电影生成5-10条评论
            num_comments = random.randint(5, 10)
            
            for _ in range(num_comments):
                user = random.choice(users)
                comment_data = random.choice(sample_comments)
                
                cursor.execute(insert_query, (
                    movie_id,
                    user[0],
                    user[1],
                    comment_data[1],  # rating
                    comment_data[0],  # comment_text
                    comment_data[2],  # sentiment_score
                    comment_data[3]   # sentiment_type
                ))
                count += 1
        
        connection.commit()
        print(f"✓ 成功生成 {count} 条示例评论数据")
        cursor.close()
        return True
    
    except Error as e:
        print(f"✗ 生成评论数据失败: {e}")
        return False
    
    finally:
        if connection and connection.is_connected():
            connection.close()


def main():
    """主函数"""
    print("=" * 70)
    print("豆瓣电影数据库初始化")
    print("=" * 70)
    
    # 步骤1: 创建数据库
    print("\n[1/4] 创建数据库...")
    if not create_database():
        print("✗ 数据库创建失败，程序退出")
        return
    
    # 步骤2: 创建数据表
    print("\n[2/4] 创建数据表...")
    if not create_tables():
        print("✗ 数据表创建失败，程序退出")
        return
    
    # 步骤3: 导入电影数据
    print("\n[3/4] 导入电影数据...")
    csv_file = 'douban_top250_with_sentiment.csv'
    if os.path.exists(csv_file):
        if import_movies_from_csv(csv_file):
            print("✓ 电影数据导入成功")
        else:
            print("⚠ 电影数据导入失败")
    else:
        print(f"⚠ 未找到CSV文件: {csv_file}")
        print("  跳过电影数据导入")
    
    # 步骤4: 生成示例评论
    print("\n[4/4] 生成示例评论数据...")
    if generate_sample_comments():
        print("✓ 示例评论生成成功")
    else:
        print("⚠ 示例评论生成失败")
    
    print("\n" + "=" * 70)
    print("数据库初始化完成！")
    print("=" * 70)
    print("\n下一步:")
    print("  1. 修改 app.py 中的数据库密码配置")
    print("  2. 运行: python app.py 启动Flask服务器")
    print("  3. 访问: http://localhost:5000/api/movie/1")
    print("=" * 70)


if __name__ == '__main__':
    main()
