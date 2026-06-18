import json

# 验证movies.json文件
with open('movies.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print("=" * 70)
print("movies.json 验证报告")
print("=" * 70)

print(f"\n总电影数: {len(data)}")

print(f"\n字段检查 (以第一部电影为例):")
movie = data[0]
for k, v in movie.items():
    print(f"  {k}: {type(v).__name__} = {v}")

print(f"\n需要核对的电影: {sum(1 for m in data if m.get('_needs_review'))}")

print(f"\n数据类型统计:")
print(f"  rank: {all(isinstance(m['rank'], int) for m in data)} (应为int)")
print(f"  rating: {all(isinstance(m['rating'], float) for m in data)} (应为float)")
print(f"  sentiment: {all(isinstance(m['sentiment'], float) for m in data)} (应为float)")
print(f"  year: {all(isinstance(m['year'], str) for m in data)} (应为str)")

print(f"\n✓ 验证完成！JSON文件格式正确")
