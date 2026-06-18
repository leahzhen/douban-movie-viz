"""
修正movies.json中数据错乱的电影
"""

import json


def fix_problematic_movies(json_file='movies.json'):
    """
    修正已知数据错乱的电影
    
    Args:
        json_file: JSON文件路径
    """
    print("=" * 70)
    print("修正数据错乱的电影...")
    print("=" * 70)
    
    # 读取JSON文件
    print(f"\n正在读取文件: {json_file}")
    with open(json_file, 'r', encoding='utf-8') as f:
        movies = json.load(f)
    
    print(f"✓ 已加载 {len(movies)} 部电影")
    
    # 定义需要修正的电影及其正确数据
    corrections = {
        "大闹天宫": {
            "year": "1961",
            "region": "中国大陆",
            "genre": "剧情 动画 奇幻 古装",
            "note": "1961年上映，中国经典动画电影"
        },
        "天书奇谭": {
            "year": "1983",
            "region": "中国大陆",
            "genre": "动画 奇幻",
            "note": "1983年上映，2021年有4K修复版"
        },
        "高山下的花环": {
            "year": "1984",
            "region": "中国大陆",
            "genre": "剧情 战争",
            "note": "1984年上映，谢晋导演作品"
        }
    }
    
    # 修正数据
    fixed_count = 0
    for movie in movies:
        title = movie.get('title', '')
        if title in corrections:
            correction = corrections[title]
            
            print(f"\n修正 #{movie['rank']} {title}:")
            print(f"  修正前:")
            print(f"    year: {movie.get('year')}")
            print(f"    region: {movie.get('region')}")
            print(f"    genre: {movie.get('genre')}")
            
            # 应用修正
            movie['year'] = correction['year']
            movie['region'] = correction['region']
            movie['genre'] = correction['genre']
            
            # 移除内部标记（因为已经修正）
            if '_needs_review' in movie:
                del movie['_needs_review']
            if '_review_reasons' in movie:
                del movie['_review_reasons']
            
            print(f"  修正后:")
            print(f"    year: {movie['year']}")
            print(f"    region: {movie['region']}")
            print(f"    genre: {movie['genre']}")
            print(f"  备注: {correction['note']}")
            
            fixed_count += 1
    
    print(f"\n{'=' * 70}")
    print(f"修正完成！共修正 {fixed_count} 部电影")
    print("=" * 70)
    
    # 保存修正后的数据
    output_file = 'movies.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(movies, f, ensure_ascii=False, indent=2)
    
    print(f"\n✓ 已保存到: {output_file}")
    
    # 验证是否还有其他需要核对的电影
    remaining_reviews = [m for m in movies if m.get('_needs_review')]
    if remaining_reviews:
        print(f"\n检查剩余需要核对的电影...")
        for movie in remaining_reviews:
            reasons = movie.get('_review_reasons', [])
            # 如果只是年份格式问题且数据已正确清理，可以移除标记
            if len(reasons) == 1 and '年份原始值' in reasons[0] and '-> 清理后' in reasons[0]:
                print(f"  ✓ #{movie['rank']} {movie['title']}: 年份已正确清理，移除标记")
                del movie['_needs_review']
                del movie['_review_reasons']
            else:
                print(f"  ⚠️  #{movie['rank']} {movie['title']}: {reasons}")
        
        # 重新检查
        remaining_reviews = [m for m in movies if m.get('_needs_review')]
        if not remaining_reviews:
            print("\n✓ 所有需要核对的电影都已处理完成！")
        else:
            print(f"\n⚠️  还有 {len(remaining_reviews)} 部电影需要人工核对:")
            for movie in remaining_reviews:
                print(f"  #{movie['rank']} {movie['title']}: {movie.get('_review_reasons', [])}")
    else:
        print("\n✓ 所有需要核对的电影都已修正完成！")
    
    return movies


if __name__ == '__main__':
    try:
        fixed_movies = fix_problematic_movies()
        print(f"\n🎉 任务完成！")
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
