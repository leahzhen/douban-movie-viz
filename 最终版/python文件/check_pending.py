import csv

# 读取CSV文件
with open('d:/基础编程期末作业/douban_top250_with_summary_demo.csv', 'r', encoding='utf-8-sig') as f:
    reader = list(csv.DictReader(f))
    
# 找出需要更新的电影
pending = [row for row in reader if '待爬取' in row.get('plot_summary', '')]

print(f'待爬取的电影数量: {len(pending)}\n')
for i, row in enumerate(pending[:20], 1):
    print(f"{i}. 排名{row['rank']}: {row['title']}")
