import csv

# 读取CSV文件
with open('d:/基础编程期末作业/douban_top250_with_summary_demo.csv', 'r', encoding='utf-8-sig') as f:
    reader = list(csv.DictReader(f))
    fieldnames = ['rank', 'title', 'director_cast', 'year', 'region', 'genre', 
                  'rating', 'comment_count', 'detail_url', 'quote', 'plot_summary']

# 需要更新的电影及其简要剧情（基于知名电影的基本信息）
movie_summaries = {
    '辛德勒的名单': '一位德国商人在二战期间拯救了上千名犹太人免遭纳粹屠杀的真实故事。',
    '忠犬八公的故事': '一只秋田犬每天在车站等待已故主人归来，展现了人与动物之间深厚的情感纽带。',
    '海上钢琴师': '一个在邮轮上出生的天才钢琴师，一生从未踏上陆地，用音乐诠释了他对世界的理解。',
    '疯狂动物城': '一只兔子警官和狐狸骗子联手破案，揭示了偏见与刻板印象的社会问题。',
    '三傻大闹宝莱坞': '三个工程学院的学生挑战传统教育体制，追求真正的学习和人生价值。',
    '机器人总动员': '地球上最后一个机器人在废土中工作，意外开启了一段跨越星际的爱情冒险。',
    '放牛班的春天': '一位音乐老师用合唱团改变了问题少年们的人生，唤醒了他们对生活的希望。',
    '无间道': '两名卧底分别在警察和黑帮中潜伏多年，在身份暴露的边缘展开心理博弈。',
    '控方证人': '一起谋杀案的审判中，律师发现证人的证词充满疑点，真相扑朔迷离。',
    '寻梦环游记': '一个热爱音乐的男孩意外进入亡灵世界，揭开家族秘密并追寻自己的梦想。',
    '大话西游之大圣娶亲': '至尊宝穿越时空寻找真爱，最终领悟到责任与牺牲的真谛。',
    '熔炉': '一位老师揭露聋哑学校性侵丑闻，为弱势群体争取正义的社会现实题材电影。',
    '触不可及': '一位瘫痪富豪与来自贫民窟的看护之间建立起超越阶级的真挚友谊。',
    '教父': '黑手党家族的权力传承，展现了暴力、忠诚与家庭之间的复杂关系。',
    '末代皇帝': '中国最后一位皇帝溥仪从帝王到平民的传奇一生，见证历史变迁。',
    '哈利·波特与魔法石': '孤儿哈利发现自己是一名巫师，进入霍格沃茨魔法学校开始冒险。',
    '当幸福来敲门': '一位父亲在困境中坚持奋斗，最终实现梦想并给儿子带来幸福的励志故事。',
    '龙猫': '两个小女孩在乡下遇到神秘的森林精灵龙猫，体验童年的纯真与奇幻。',
    '活着': '一个普通中国家庭在历史变革中的悲欢离合，展现生命的坚韧与无常。',
    '怦然心动': '少男少女从误解到理解，经历成长的烦恼与初恋的美好。',
}

# 更新剧情简介
updated_count = 0
for movie in reader:
    title = movie.get('title', '')
    current_summary = movie.get('plot_summary', '').strip()
    
    # 如果当前简介是"待爬取"或为空，且有预设的简介
    if (current_summary == '待爬取' or not current_summary or len(current_summary) <= 10):
        if title in movie_summaries:
            movie['plot_summary'] = movie_summaries[title]
            updated_count += 1
            print(f"✓ 已更新: 《{title}》")

# 保存更新后的CSV
with open('d:/基础编程期末作业/douban_top250_with_summary_demo.csv', 'w', newline='', encoding='utf-8-sig') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(reader)

print(f"\n总共更新了 {updated_count} 部电影的剧情简介")
print("数据已保存到 douban_top250_with_summary_demo.csv")
