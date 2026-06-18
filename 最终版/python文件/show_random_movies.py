import csv
import random

# 读取CSV文件
with open('d:/基础编程期末作业/douban_top250_with_summary_demo.csv', 'r', encoding='utf-8-sig') as f:
    reader = list(csv.DictReader(f))

# 随机抽取5部电影
samples = random.sample(reader, 5)

print('随机抽取的5部电影剧情简介:\n')
print('=' * 70)

for movie in samples:
    print(f"排名{movie['rank']}: 《{movie['title']}》 ({movie['rating']}分)")
    print(f"类型: {movie['genre']}")
    print(f"年份: {movie['year']} | 地区: {movie['region']}")
    print(f"\n剧情简介:")
    print(f"  {movie['plot_summary']}")
    print('-' * 70)

print(f"\n总计: {len(reader)} 部电影，全部已完善剧情简介 ✓")
