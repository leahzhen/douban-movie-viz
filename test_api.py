import requests
import json


def test_health_check():
    """测试健康检查接口"""
    print("\n" + "=" * 70)
    print("测试1: 健康检查接口")
    print("=" * 70)
    
    try:
        response = requests.get('http://localhost:5000/api/health', timeout=5)
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    except Exception as e:
        print(f"✗ 请求失败: {e}")


def test_get_movie_comments(movie_id=1):
    """测试获取电影评论详情"""
    print("\n" + "=" * 70)
    print(f"测试2: 获取电影 {movie_id} 的评论详情")
    print("=" * 70)
    
    try:
        url = f'http://localhost:5000/api/movie/{movie_id}'
        response = requests.get(url, timeout=10)
        
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            if data['success']:
                movie_data = data['data']
                
                # 显示电影信息
                movie = movie_data['movie']
                print(f"\n电影信息:")
                print(f"  ID: {movie['id']}")
                print(f"  排名: {movie['rank']}")
                print(f"  标题: {movie['title']}")
                print(f"  评分: {movie['rating']}")
                print(f"  导演: {movie['director']}")
                print(f"  主演: {movie['actors'][:50]}..." if len(movie['actors']) > 50 else f"  主演: {movie['actors']}")
                
                # 显示统计信息
                print(f"\n评论统计:")
                print(f"  总评论数: {movie_data['total_comments']}")
                print(f"  平均评分: {movie_data['average_rating']}")
                
                # 显示情感分析
                sentiment = movie_data['sentiment_analysis']
                print(f"\n情感分析:")
                print(f"  平均情感得分: {sentiment['average_sentiment_score']}")
                print(f"  积极: {sentiment['positive']} ({sentiment['positive_ratio']}%)")
                print(f"  中性: {sentiment['neutral']} ({sentiment['neutral_ratio']}%)")
                print(f"  消极: {sentiment['negative']} ({sentiment['negative_ratio']}%)")
                
                # 显示前3条评论
                comments = movie_data['comments'][:3]
                print(f"\n前3条评论:")
                for i, comment in enumerate(comments, 1):
                    print(f"\n  评论 {i}:")
                    print(f"    用户: {comment['username']}")
                    print(f"    评分: {comment['rating']}")
                    print(f"    内容: {comment['comment_text'][:50]}...")
                    print(f"    情感得分: {comment['sentiment']['score']}")
                    print(f"    情感类型: {comment['sentiment']['sentiment']}")
                
                print(f"\n✓ 共返回 {len(movie_data['comments'])} 条评论")
            else:
                print(f"✗ API返回错误: {data.get('error', '未知错误')}")
        else:
            print(f"✗ HTTP错误: {response.status_code}")
            print(f"响应: {response.text}")
    
    except Exception as e:
        print(f"✗ 请求失败: {e}")


def test_get_movie_summary(movie_id=1):
    """测试获取电影评论摘要"""
    print("\n" + "=" * 70)
    print(f"测试3: 获取电影 {movie_id} 的评论摘要")
    print("=" * 70)
    
    try:
        url = f'http://localhost:5000/api/movie/{movie_id}/summary'
        response = requests.get(url, timeout=10)
        
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            if data['success']:
                movie_data = data['data']
                
                # 显示电影信息
                movie = movie_data['movie']
                print(f"\n电影: {movie['title']}")
                
                # 显示统计信息
                stats = movie_data['statistics']
                print(f"\n评分统计:")
                print(f"  总评论数: {stats['total_comments']}")
                print(f"  平均评分: {stats['average_rating']}")
                print(f"  最高评分: {stats['max_rating']}")
                print(f"  最低评分: {stats['min_rating']}")
                
                # 显示情感分析
                sentiment = movie_data['sentiment_analysis']
                print(f"\n情感分析:")
                print(f"  平均情感得分: {sentiment['average_sentiment_score']}")
                print(f"  积极: {sentiment['positive']} 条 ({sentiment['positive_ratio']}%)")
                print(f"  中性: {sentiment['neutral']} 条 ({sentiment['neutral_ratio']}%)")
                print(f"  消极: {sentiment['negative']} 条 ({sentiment['negative_ratio']}%)")
                
                print("\n✓ 摘要信息获取成功")
            else:
                print(f"✗ API返回错误: {data.get('error', '未知错误')}")
        else:
            print(f"✗ HTTP错误: {response.status_code}")
            print(f"响应: {response.text}")
    
    except Exception as e:
        print(f"✗ 请求失败: {e}")


def test_nonexistent_movie():
    """测试不存在的电影ID"""
    print("\n" + "=" * 70)
    print("测试4: 查询不存在的电影 (ID=99999)")
    print("=" * 70)
    
    try:
        response = requests.get('http://localhost:5000/api/movie/99999', timeout=5)
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 404:
            data = response.json()
            print(f"✓ 正确返回404错误")
            print(f"错误信息: {data.get('error', '未知错误')}")
        else:
            print(f"⚠ 预期404，实际返回: {response.status_code}")
    
    except Exception as e:
        print(f"✗ 请求失败: {e}")


def main():
    """主函数"""
    print("=" * 70)
    print("Flask API 测试脚本")
    print("=" * 70)
    print("\n请确保Flask服务器已启动 (python app.py)")
    print("=" * 70)
    
    # 运行测试
    test_health_check()
    test_get_movie_comments(movie_id=1)
    test_get_movie_summary(movie_id=1)
    test_nonexistent_movie()
    
    print("\n" + "=" * 70)
    print("测试完成！")
    print("=" * 70)


if __name__ == '__main__':
    main()
