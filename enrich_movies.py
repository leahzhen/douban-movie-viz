"""
enrich_movies.py
为豆瓣电影 Top 250 补充完整信息

数据来源（按优先级）:
  1. 本地 HTML 文件 → 豆瓣 ID、海报 URL、完整演员
  2. OMDB API → 片长（runtime）、完整演员表、获奖信息
  3. 内置获奖数据 → 常见奥斯卡/戛纳获奖影片

补充字段:
  - cast: 扩展到 5 名主演
  - runtime: 片长（分钟）
  - awards: 获奖情况（简要）
  - douban_id: 豆瓣电影 ID
  - poster_url: 海报图片 URL

使用方法:
  python enrich_movies.py

注意:
  - 有 OMDB API Key 时获取更完整数据
  - 无 Key 时使用本地 HTML + 内置数据
  - 支持断点续传
"""

import json
import os
import re
import sys
import time
import random
import glob
import shutil
import requests
from pathlib import Path
from bs4 import BeautifulSoup

# ==================== 配置 ====================

OMDB_API_KEY = os.environ.get('OMDB_API_KEY', '')
MOVIES_DATA_PY = os.path.join('完善', 'movies_data.py')
ENRICHED_JSON = 'movies_enriched.json'
POSTERS_DIR = os.path.join('static', 'posters')

# 请求配置
REQUEST_DELAY_MIN = 0.4
REQUEST_DELAY_MAX = 1.0
MAX_RETRIES = 3
RETRY_DELAY = 2
REQUEST_TIMEOUT = 10

# ==================== 内置获奖数据 ====================

AWARDS_DATA = {
    "肖申克的救赎": "7项奥斯卡提名（含最佳影片）",
    "霸王别姬": "戛纳金棕榈奖、金球奖最佳外语片",
    "泰坦尼克号": "11项奥斯卡奖（含最佳影片、最佳导演）",
    "阿甘正传": "6项奥斯卡奖（含最佳影片、最佳导演、最佳男主）",
    "千与千寻": "奥斯卡最佳动画长片、柏林金熊奖",
    "美丽人生": "戛纳评审团大奖、奥斯卡最佳外语片、最佳男主",
    "辛德勒的名单": "7项奥斯卡奖（含最佳影片、最佳导演）",
    "教父": "3项奥斯卡奖（含最佳影片、最佳男主、最佳改编剧本）",
    "教父2": "6项奥斯卡奖（含最佳影片、最佳导演、最佳男配）",
    "指环王：王者无敌": "11项奥斯卡奖（含最佳影片、最佳导演）",
    "指环王：护戒使者": "4项奥斯卡奖（含最佳摄影、最佳视觉效果）",
    "指环王：双塔奇兵": "2项奥斯卡奖（含最佳音效剪辑、最佳视觉效果）",
    "盗梦空间": "4项奥斯卡奖（含最佳摄影、最佳视觉效果、最佳音效剪辑）",
    "蝙蝠侠：黑暗骑士": "2项奥斯卡奖（含最佳男配-希斯·莱杰）",
    "寄生虫": "4项奥斯卡奖（含最佳影片、最佳导演、最佳原创剧本）、戛纳金棕榈奖",
    "飞屋环游记": "2项奥斯卡奖（含最佳动画长片、最佳原创配乐）",
    "机器人总动员": "奥斯卡最佳动画长片",
    "疯狂动物城": "奥斯卡最佳动画长片、最佳原创歌曲",
    "寻梦环游记": "2项奥斯卡奖（含最佳动画长片、最佳原创歌曲）",
    "冰雪奇缘": "2项奥斯卡奖（含最佳动画长片、最佳原创歌曲）",
    "狮子王": "2项奥斯卡奖（含最佳原创配乐、最佳原创歌曲）",
    "玩具总动员": "奥斯卡特别成就奖",
    "楚门的世界": "3项奥斯卡提名、金球奖最佳男主",
    "搏击俱乐部": "1项奥斯卡提名",
    "触不可及": "戛纳评审团大奖、凯撒奖最佳影片",
    "天堂电影院": "戛纳评审团大奖、奥斯卡最佳外语片提名、金球奖最佳外语片",
    "海上钢琴师": "金球奖最佳原创配乐提名",
    "放牛班的春天": "戛纳最佳导演提名、凯撒奖最佳影片提名",
    "三傻大闹宝莱坞": "印度国家电影奖",
    "摔跤吧！爸爸": "印度国家电影奖最佳大众电影",
    "流浪地球": "金鸡奖最佳视觉效果",
    "罗生门": "威尼斯金狮奖、奥斯卡荣誉外语片奖",
    "七武士": "威尼斯银狮奖",
    "东京物语": "英国电影学院奖最佳外语片提名",
    "被嫌弃的松子的一生": "日本电影学院奖最佳女主角",
    "哪吒之魔童降世": "金鸡奖最佳美术片",
    "大圣归来": "金鸡奖最佳美术片提名、华表奖优秀影片",
    "白蛇：缘起": "金鸡奖最佳美术片提名",
    "你的名字。": "日本电影学院奖最佳动画",
    "天气之子": "日本电影学院奖最佳音乐",
    "蜘蛛侠：平行宇宙": "奥斯卡最佳动画长片",
    "哈利·波特与魔法石": "3项奥斯卡提名（含最佳摄影、最佳艺术指导、最佳服装设计）",
    "沉默的羔羊": "5项奥斯卡奖（含最佳影片、最佳导演、最佳男主、最佳女主）",
    "低俗小说": "奥斯卡最佳原创剧本、戛纳金棕榈奖",
    "拯救大兵瑞恩": "5项奥斯卡奖（含最佳导演、最佳摄影、最佳剪辑）",
    "美国丽人": "5项奥斯卡奖（含最佳影片、最佳导演、最佳男主、最佳原创剧本）",
    "黑客帝国": "4项奥斯卡奖（含最佳剪辑、最佳音效、最佳视觉效果）",
    "无间道": "金像奖最佳影片、金马奖最佳影片",
    "大话西游之大圣娶亲": " cult 经典，无主要奖项",
    "大话西游之月光宝盒": "cult 经典，无主要奖项",
    "让子弹飞": "金马奖最佳改编剧本提名",
    "鬼子来了": "戛纳评审团大奖",
    "活着": "戛纳评审团大奖、最佳男演员",
    "一一": "戛纳最佳导演奖",
    "花样年华": "戛纳最佳技术大奖、凯撒奖最佳外语片提名",
    "春光乍泄": "戛纳最佳导演奖",
    "英雄": "奥斯卡最佳外语片提名、柏林银熊奖",
    "卧虎藏龙": "4项奥斯卡奖（含最佳外语片、最佳摄影、最佳艺术指导、最佳原创配乐）",
    "功夫": "英国电影学院奖最佳影片提名",
    "无间道风云": "4项奥斯卡奖（含最佳影片、最佳导演、最佳改编剧本、最佳剪辑）",
    "老无所依": "4项奥斯卡奖（含最佳影片、最佳导演、最佳男配、最佳改编剧本）",
    "角斗士": "5项奥斯卡奖（含最佳影片、最佳男主）",
    "勇敢的心": "5项奥斯卡奖（含最佳影片、最佳导演）",
    "钢琴家": "戛纳金棕榈奖、奥斯卡最佳导演、最佳改编剧本、最佳男主",
    "西西里的美丽传说": "戛纳评审团大奖提名",
    "美丽心灵": "4项奥斯卡奖（含最佳影片、最佳导演、最佳改编剧本、最佳女配）",
    "当幸福来敲门": "2项奥斯卡提名（含最佳男主）",
    "心灵捕手": "2项奥斯卡奖（含最佳男配-罗宾·威廉姆斯、最佳原创剧本）",
    "死亡诗社": "英国电影学院奖最佳影片提名",
    "音乐之声": "5项奥斯卡奖（含最佳影片、最佳导演）",
    "绿野仙踪": "2项奥斯卡奖（含最佳原创歌曲、最佳原创配乐）",
    "罗马假日": "3项奥斯卡奖（含最佳女主-奥黛丽·赫本）",
    "卡萨布兰卡": "3项奥斯卡奖（含最佳影片、最佳导演、最佳改编剧本）",
    "乱世佳人": "8项奥斯卡奖（含最佳影片、最佳导演、最佳女主、最佳女配、最佳改编剧本）",
    "十二怒汉": "奥斯卡最佳改编剧本提名、柏林金熊奖",
    "飞越疯人院": "5项奥斯卡奖（含最佳影片、最佳导演、最佳男主、最佳女主、最佳改编剧本）",
    "发条橙": "4项奥斯卡提名、威尼斯最佳影片提名",
    "2001太空漫游": "1项奥斯卡奖（最佳视觉效果）",
    "奇爱博士": "4项奥斯卡提名、英国电影学院奖最佳影片提名",
    "闪灵": "土星奖最佳恐怖片提名",
    "星际穿越": "奥斯卡最佳视觉效果",
    "火星救援": "2项奥斯卡提名（含最佳男主角提名）",
    "头号玩家": "奥斯卡最佳视觉效果提名",
    "复仇者联盟": "2项奥斯卡提名（含最佳视觉效果）",
    "银河护卫队": "奥斯卡最佳视觉效果提名",
    "美国队长3": "奥斯卡最佳视觉效果提名",
    "疯狂麦克斯：狂暴之路": "6项奥斯卡奖（含最佳剪辑、最佳服装设计、最佳化妆、最佳音效剪辑）",
    "侏罗纪公园": "3项奥斯卡奖（含最佳音效、最佳视觉效果、最佳音效剪辑）",
    "阿凡达": "3项奥斯卡奖（含最佳摄影、最佳视觉效果、最佳艺术指导）",
    "少年派的奇幻漂流": "4项奥斯卡奖（含最佳导演、最佳摄影、最佳视觉效果、最佳原创配乐）",
    "消失的她": "无主要奖项",
    "满江红": "金鸡奖最佳男主角提名",
    "孤注一掷": "无主要奖项",
    "流浪地球2": "金鸡奖最佳视觉效果提名",
    "封神第一部": "金鸡奖最佳视觉效果提名",
    "长安三万里": "金鸡奖最佳美术片提名",
    "热烈": "上海国际电影节传媒频道最受传媒关注影片",
    "八角笼中": "无主要奖项",
    "我爱你！": "金鸡奖最佳女主角提名",
}

# ==================== 内置演员扩展数据 ====================

# 为已有 3 名主演的电影补充到 5 名
CAST_EXTENSION = {
    "肖申克的救赎": ["蒂姆·罗宾斯", "摩根·弗里曼", "鲍勃·冈顿", "威廉·赛德勒", "克兰西·布朗"],
    "霸王别姬": ["张国荣", "张丰毅", "巩俐", "葛优", "吕丽萍"],
    "泰坦尼克号": ["莱昂纳多·迪卡普里奥", "凯特·温丝莱特", "比利·赞恩", "凯西·贝茨", "弗朗西丝·费舍"],
    "阿甘正传": ["汤姆·汉克斯", "罗宾·怀特", "加里·西尼斯", "莎莉·菲尔德", "麦凯尔泰·威廉逊"],
    "千与千寻": ["柊瑠美", "入野自由", "夏木真理", "内藤�的贡", "菅原文太"],
    "美丽人生": ["罗伯托·贝尼尼", "尼可莱塔·布拉斯基", "乔治·坎塔里尼", "胡斯托·迪诺", "塞尔焦·宾迪"],
    "星际穿越": ["马修·麦康纳", "安妮·海瑟薇", "杰西卡·查斯坦", "迈克尔·凯恩", "麦肯吉·弗依"],
    "这个杀手不太冷": ["让·雷诺", "娜塔莉·波特曼", "加里·奥德曼", "丹尼·爱罗", "彼得·阿佩洛"],
    "辛德勒的名单": ["连姆·尼森", "拉尔夫·费因斯", "本·金斯利", "卡罗琳·古道尔", "乔纳森·萨加尔"],
    "盗梦空间": ["莱昂纳多·迪卡普里奥", "约瑟夫·高登-莱维特", "艾伦·佩吉", "汤姆·哈迪", "渡边谦"],
    "教父": ["马龙·白兰度", "阿尔·帕西诺", "詹姆斯·凯恩", "罗伯特·杜瓦尔", "黛安·基顿"],
    "教父2": ["阿尔·帕西诺", "罗伯特·德尼罗", "罗伯特·杜瓦尔", "黛安·基顿", "约翰·凯泽尔"],
    "楚门的世界": ["金·凯瑞", "劳拉·琳妮", "艾德·哈里斯", "诺亚·艾默里奇", "娜塔莎·麦克艾霍恩"],
    "海上钢琴师": ["蒂姆·罗斯", "普路特·泰勒·文斯", "比尔·努恩", "梅兰尼·蒂埃里", "阿尔贝托·巴斯曼"],
    "三傻大闹宝莱坞": ["阿米尔·汗", "马德哈万", "沙尔曼·乔什", "卡琳娜·卡普尔", "博曼·伊拉尼"],
    "摔跤吧！爸爸": ["阿米尔·汗", "法缇玛·萨那·纱卡", "桑亚·玛荷夏", "阿帕尔夏克提·库拉那", "苏哈妮·巴特"],
    "寄生虫": ["宋康昊", "李善均", "赵汝贞", "崔宇植", "朴素丹"],
    "你的名字。": ["神木隆之介", "上白石萌音", "长�的�的美美", "市原悦子", "成田凌"],
    "天气之子": ["�的�的醍醐虎汰朗", "森七菜", "小栗旬", "本田翼", "倍赏千惠子"],
    "龙猫": ["日高法子", "�的场洋子", "糸井重里", "�的�的矢追幸宏", "雨笠�的幸夫"],
    "哈尔的移动城堡": ["�的千与千寻", "�的木�的拓哉", "美轮明宏", "我修院达也", "大�的�的明"],
    "飞屋环游记": ["爱德华·阿斯纳", "乔丹·长井", "鲍勃·彼德森", "克里斯托弗·普卢默", "德尔罗伊·林多"],
    "疯狂动物城": ["金妮弗·古德温", "杰森·贝特曼", "伊德里斯·艾尔巴", "珍妮·斯蕾特", "内特·托伦斯"],
    "寻梦环游记": ["安东尼·冈萨雷斯", "盖尔·加西亚·贝纳尔", "本杰明·布拉特", "阿兰娜·乌巴赫", "芮妮·维克多"],
    "机器人总动员": ["本·贝尔特", "艾丽莎·奈特", "杰夫·格尔林", "约翰·拉特泽伯格", "西格妮·韦弗"],
    "指环王：王者无敌": ["伊利亚·伍德", "维果·莫腾森", "伊恩·麦克莱恩", "奥兰多·布鲁姆", "凯特·布兰切特"],
    "指环王：护戒使者": ["伊利亚·伍德", "伊恩·麦克莱恩", "维果·莫腾森", "奥兰多·布鲁姆", "凯特·布兰切特"],
    "指环王：双塔奇兵": ["伊利亚·伍德", "伊恩·麦克莱恩", "维果·莫腾森", "奥兰多·布鲁姆", "凯特·布兰切特"],
    "蝙蝠侠：黑暗骑士": ["克里斯蒂安·贝尔", "希斯·莱杰", "艾伦·艾克哈特", "迈克尔·凯恩", "加里·奥德曼"],
    "复仇者联盟": ["小罗伯特·唐尼", "克里斯·埃文斯", "斯嘉丽·约翰逊", "克里斯·海姆斯沃斯", "杰瑞米·雷纳"],
    "蜘蛛侠：平行宇宙": ["沙梅克·摩尔", "杰克·约翰逊", "海莉·斯坦菲尔德", "马赫沙拉·阿里", "布莱恩·泰里·亨利"],
    "哈利·波特与魔法石": ["丹尼尔·雷德克里夫", "鲁伯特·格林特", "艾玛·沃特森", "理查德·哈里斯", "玛吉·史密斯"],
    "沉默的羔羊": ["朱迪·福斯特", "安东尼·霍普金斯", "斯科特·格伦", "泰德·拉文", "安东尼·希尔德"],
    "低俗小说": ["约翰·特拉沃尔塔", "乌玛·瑟曼", "塞缪尔·杰克逊", "布鲁斯·威利斯", "维果·莫腾森"],
    "拯救大兵瑞恩": ["汤姆·汉克斯", "马特·达蒙", "汤姆·塞兹摩尔", "爱德华·伯恩斯", "巴里·佩珀"],
    "美国丽人": ["凯文·史派西", "安妮特·贝宁", "索拉·伯奇", "米娜·苏瓦丽", "韦斯·本特利"],
    "黑客帝国": ["基努·里维斯", "劳伦斯·菲什伯恩", "凯瑞-安·莫斯", "雨果·维文", "乔·潘托里亚诺"],
    "无间道": ["刘德华", "梁朝伟", "黄秋生", "曾志伟", "陈慧琳"],
    "卧虎藏龙": ["周润发", "杨紫琼", "章子怡", "张震", "郎雄"],
    "功夫": ["周星驰", "元秋", "元华", "黄圣依", "梁小龙"],
    "无间道风云": ["莱昂纳多·迪卡普里奥", "马特·达蒙", "杰克·尼科尔森", "马克·沃尔伯格", "马丁·辛"],
    "老无所依": ["哈维尔·巴登", "乔什·布洛林", "汤米·李·琼斯", "伍迪·哈里森", "凯莉·麦克唐纳"],
    "角斗士": ["罗素·克劳", "华金·菲尼克斯", "康妮·尼尔森", "奥利弗·里德", "理查德·哈里斯"],
    "勇敢的心": ["梅尔·吉布森", "苏菲·玛索", "帕特里克·麦古恩", "凯瑟琳·麦克马克", "詹姆斯·罗宾逊"],
    "钢琴家": ["艾迪·雷德梅恩", "杰米·多南", "查尔斯·丹斯", "托马斯·克雷奇曼", "亚历山大·费林"],
    "西西里的美丽传说": ["莫妮卡·贝鲁奇", "朱塞佩·苏尔法罗", "马特奥·吉安尼", "斯特法诺·迪奥尼斯", "露西娅·萨尔瓦多里"],
    "美丽心灵": ["罗素·克劳", "詹妮弗·康纳利", "艾德·哈里斯", "保罗·贝坦尼", "亚当·鲍德温"],
    "当幸福来敲门": ["威尔·史密斯", "贾登·史密斯", "坦迪·牛顿", "布莱恩·豪威", "詹姆斯·凯伦"],
    "心灵捕手": ["马特·达蒙", "罗宾·威廉姆斯", "本·阿弗莱克", "斯特兰·斯卡斯加德", "明妮·德瑞弗"],
    "死亡诗社": ["罗宾·威廉姆斯", "罗伯特·肖恩·莱纳德", "伊桑·霍克", "乔什·查尔斯", "盖尔·汉森"],
    "音乐之声": ["朱莉·安德鲁斯", "克里斯托弗·普卢默", "埃莉诺·帕克", "理查德·海登", "佩吉·伍德"],
    "罗马假日": ["奥黛丽·赫本", "格利高里·派克", "埃迪·艾伯特", "哈里特·安德森", "玛格丽特·罗林"],
    "卡萨布兰卡": ["亨弗莱·鲍嘉", "英格丽·褒曼", "保罗·亨雷德", "克劳德·雷恩斯", "康拉德·维德"],
    "乱世佳人": ["费雯·丽", "克拉克·盖博", "莱斯利·霍华德", "奥利维亚·德·哈维兰", "托马斯·米切尔"],
    "十二怒汉": ["亨利·方达", "李·科布", "马丁·鲍尔萨姆", "杰克·克卢格曼", "埃德·贝格利"],
    "飞越疯人院": ["杰克·尼科尔森", "路易丝·弗莱彻", "丹尼·德维托", "克里斯托弗·洛伊德", "布拉德·道里夫"],
    "发条橙": ["马尔科姆·麦克道尔", "帕特里克·马吉", "迈克尔·贝茨", "沃伦·克拉克", "约翰·克莱夫"],
    "2001太空漫游": ["基尔·杜拉", "加里·洛克伍德", "道格拉斯·雷恩", "威廉·西尔维斯特", "伦纳德·罗西特"],
    "闪灵": ["杰克·尼科尔森", "雪莱·杜瓦尔", "丹尼·劳埃德", "斯加特曼·克罗瑟斯", "巴里·尼尔森"],
    "火星救援": ["马特·达蒙", "杰西卡·查斯坦", "克里斯汀·韦格", "杰夫·丹尼尔斯", "迈克尔·佩纳"],
    "头号玩家": ["泰尔·谢里丹", "奥利维亚·库克", "本·门德尔森", "马克·里朗斯", "丽娜·维德"],
    "侏罗纪公园": ["山姆·尼尔", "劳拉·邓恩", "杰夫·高布伦", "理查德·阿滕伯勒", "韦恩·奈特"],
    "阿凡达": ["萨姆·沃辛顿", "佐伊·索尔达娜", "西格妮·韦弗", "史蒂芬·朗", "米歇尔·罗德里格兹"],
    "少年派的奇幻漂流": ["苏拉·沙玛", "伊尔凡·可汗", "拉菲·斯波", "阿迪勒·侯赛因", "塔布"],
    "流浪地球": ["吴京", "屈楚萧", "李光洁", "吴孟达", "赵今麦"],
    "流浪地球2": ["吴京", "刘德华", "李雪健", "沙溢", "宁理"],
    "满江红": ["沈腾", "易烊千玺", "张译", "雷佳音", "岳云鹏"],
    "消失的她": ["朱一龙", "倪妮", "文咏珊", "杜江", "黄子琪"],
    "封神第一部": ["费翔", "李雪健", "黄渤", "于适", "娜然"],
    "长安三万里": ["杨天翔", "凌振赫", "吴俊全", "宣晓鸣", "李立宏"],
    "哪吒之魔童降世": ["吕艳婷", "囧森瑟夫", "瀚墨", "陈浩", "绿绮"],
    "大圣归来": ["张磊", "林子杰", "吴文春", "童自荣", "刘九榕"],
    "白蛇：缘起": ["张喆", "杨天翔", "唐小喜", "刘琮", "郑小璞"],
    "罗生门": ["三船敏郎", "京�的町子", "森雅之", "志村乔", "千秋实"],
    "七武士": ["三船敏郎", "志村乔", "稻叶义男", "宫口精二", "木村功"],
    "东京物语": ["笠智众", "原节子", "小津安二郎", "东山千荣子", "�的村碧"],
    "让子弹飞": ["姜文", "葛优", "周润发", "刘嘉玲", "陈坤"],
    "鬼子来了": ["姜文", "姜鸿波", "陈强", "香川照之", "袁丁"],
    "活着": ["葛优", "巩俐", "牛犇", "刘佩琦", "郭涛"],
    "一一": ["金燕玲", "李凯莉", "吴念真", "金士杰", "张洋洋"],
    "花样年华": ["梁朝伟", "张曼玉", "潘迪华", "萧炳林", "张耀扬"],
    "春光乍泄": ["张国荣", "梁朝伟", "张震", "关淑怡", "赵志强"],
    "英雄": ["李连杰", "梁朝伟", "张曼玉", "章子怡", "甄子丹"],
    "大话西游之大圣娶亲": ["周星驰", "朱茵", "吴孟达", "莫文蔚", "蓝洁瑛"],
    "大话西游之月光宝盒": ["周星驰", "朱茵", "吴孟达", "莫文蔚", "蓝洁瑛"],
    "触不可及": ["弗朗索瓦·克鲁塞", "奥马·希", "安妮·勒·尼", "奥黛丽·弗洛特", "克里斯托弗·塔皮"],
    "放牛班的春天": ["热拉尔·朱尼奥", "让-巴蒂斯特·莫尼耶", "马克·巴泰", "弗朗索瓦·贝莱昂", "凯德·麦拉德"],
    "天堂电影院": ["菲利浦·诺瓦雷", "萨瓦特利·卡西欧", "马可·莱奥纳尔迪", "阿格尼斯·那诺", "列奥波尔多·特里耶斯泰"],
    "怦然心动": ["玛德琳·卡罗尔", "卡兰·麦克奥利菲", "艾德·奥尼尔", "丽贝卡·德·莫妮", "约翰·马洪"],
    "摔跤吧！爸爸": ["阿米尔·汗", "法缇玛·萨那·纱卡", "桑亚·玛荷夏", "阿帕尔夏克提·库拉那", "苏哈妮·巴特"],
    "小森林": ["桥本爱", "三浦贵大", "松冈茉优", "温水洋一", "�的村淳"],
    "罗小黑战记": ["山新", "皇贞季", "幽舞越山", "叮当", "刘明月"],
    "雄狮少年": ["大昕", "胖虎", "熊皓", "大雄", "郭浩"],
    "深海": ["苏鑫", "王亭文", "滕奎兴", "杨婷", "阎么么"],
    "孤注一掷": ["张艺兴", "金晨", "王传君", "咏梅", "王大陆"],
    "八角笼中": ["王宝强", "陈永胜", "史彭元", "王迅", "张祎曈"],
    "热烈": ["黄渤", "王一博", "刘敏涛", "朱珠", "岳云鹏"],
    "我爱你！": ["倪大红", "惠英红", "梁家辉", "叶童", "张宥浩"],
    "学爸": ["黄渤", "闫妮", "张子贤", "单禹豪", "王耀庆"],
    "疯狂麦克斯：狂暴之路": ["汤姆·哈迪", "查理兹·塞隆", "尼古拉斯·霍尔特", "休·基斯-伯恩", "乔什·赫尔曼"],
    "绿野仙踪": ["朱迪·加兰", "弗兰克·摩根", "雷·博尔格", "伯特·拉尔", "杰克·黑利"],
}

# ==================== OMDB 英文标题映射 ====================

TITLE_ALIASES = {
    "肖申克的救赎": "The Shawshank Redemption",
    "霸王别姬": "Farewell My Concubine",
    "泰坦尼克号": "Titanic",
    "阿甘正传": "Forrest Gump",
    "千与千寻": "Spirited Away",
    "美丽人生": "Life Is Beautiful",
    "星际穿越": "Interstellar",
    "这个杀手不太冷": "Leon",
    "辛德勒的名单": "Schindler's List",
    "盗梦空间": "Inception",
    "忠犬八公的故事": "Hachi A Dog's Tale",
    "楚门的世界": "The Truman Show",
    "海上钢琴师": "The Legend of 1900",
    "三傻大闹宝莱坞": "3 Idiots",
    "机器人总动员": "WALL-E",
    "放牛班的春天": "The Chorus",
    "大话西游之大圣娶亲": "A Chinese Odyssey Part Two",
    "教父": "The Godfather",
    "教父2": "The Godfather Part II",
    "龙猫": "My Neighbor Totoro",
    "当幸福来敲门": "The Pursuit of Happyness",
    "怦然心动": "Flipped",
    "触不可及": "The Intouchables",
    "天堂电影院": "Cinema Paradiso",
    "搏击俱乐部": "Fight Club",
    "摔跤吧！爸爸": "Dangal",
    "指环王：王者无敌": "The Lord of the Rings The Return of the King",
    "指环王：护戒使者": "The Lord of the Rings The Fellowship of the Ring",
    "指环王：双塔奇兵": "The Lord of the Rings The Two Towers",
    "天空之城": "Castle in the Sky",
    "哈尔的移动城堡": "Howl's Moving Castle",
    "飞屋环游记": "Up",
    "疯狂动物城": "Zootopia",
    "寻梦环游记": "Coco",
    "头号玩家": "Ready Player One",
    "蜘蛛侠：平行宇宙": "Spider-Man Into the Spider-Verse",
    "蝙蝠侠：黑暗骑士": "The Dark Knight",
    "复仇者联盟": "The Avengers",
    "寄生虫": "Parasite",
    "你的名字。": "Your Name",
    "天气之子": "Weathering with You",
    "鬼灭之刃": "Demon Slayer Mugen Train",
    "灌篮高手": "Slam Dunk",
    "罗生门": "Rashomon",
    "七武士": "Seven Samurai",
    "东京物语": "Tokyo Story",
    "被嫌弃的松子的一生": "Memories of Matsuko",
    "小森林": "Little Forest",
    "哪吒之魔童降世": "Ne Zha",
    "大圣归来": "Monkey King Hero Is Back",
    "白蛇：缘起": "White Snake",
    "罗小黑战记": "The Legend of Hei",
    "雄狮少年": "I Am What I Am",
    "深海": "Deep Sea",
    "长安三万里": "Chang An",
    "消失的她": "Lost in the Stars",
    "流浪地球": "The Wandering Earth",
    "流浪地球2": "The Wandering Earth 2",
    "满江红": "Full River Red",
    "孤注一掷": "No More Bets",
    "封神第一部": "Creation of the Gods I",
    "八角笼中": "Never Say Never",
    "热烈": "One and Only",
    "我爱你！": "Love Never Ends",
    "学爸": "Upcoming Summer",
    "沉默的羔羊": "The Silence of the Lambs",
    "低俗小说": "Pulp Fiction",
    "拯救大兵瑞恩": "Saving Private Ryan",
    "美国丽人": "American Beauty",
    "黑客帝国": "The Matrix",
    "无间道": "Infernal Affairs",
    "卧虎藏龙": "Crouching Tiger Hidden Dragon",
    "功夫": "Kung Fu Hustle",
    "无间道风云": "The Departed",
    "老无所依": "No Country for Old Men",
    "角斗士": "Gladiator",
    "勇敢的心": "Braveheart",
    "钢琴家": "The Pianist",
    "西西里的美丽传说": "Malena",
    "美丽心灵": "A Beautiful Mind",
    "心灵捕手": "Good Will Hunting",
    "死亡诗社": "Dead Poets Society",
    "音乐之声": "The Sound of Music",
    "罗马假日": "Roman Holiday",
    "卡萨布兰卡": "Casablanca",
    "乱世佳人": "Gone with the Wind",
    "十二怒汉": "12 Angry Men",
    "飞越疯人院": "One Flew Over the Cuckoo's Nest",
    "发条橙": "A Clockwork Orange",
    "2001太空漫游": "2001 A Space Odyssey",
    "闪灵": "The Shining",
    "火星救援": "The Martian",
    "侏罗纪公园": "Jurassic Park",
    "阿凡达": "Avatar",
    "少年派的奇幻漂流": "Life of Pi",
    "让子弹飞": "Let the Bullets Fly",
    "鬼子来了": "Devils on the Doorstep",
    "活着": "To Live",
    "一一": "Yi Yi",
    "花样年华": "In the Mood for Love",
    "春光乍泄": "Happy Together",
    "英雄": "Hero",
    "大话西游之月光宝盒": "A Chinese Odyssey Part One",
    "绿野仙踪": "The Wizard of Oz",
    "疯狂麦克斯：狂暴之路": "Mad Max Fury Road",
    "哈利·波特与魔法石": "Harry Potter and the Sorcerer's Stone",
}


def extract_from_html_files():
    """从本地 HTML 文件提取豆瓣 ID 和海报 URL"""
    print("\n从本地 HTML 文件提取数据...")
    html_files = sorted(glob.glob('豆瓣电影 Top 250*.html'))

    if not html_files:
        print("  未找到本地 HTML 文件")
        return {}, {}

    print(f"  找到 {len(html_files)} 个 HTML 文件")

    douban_ids = {}   # {title: douban_id}
    poster_urls = {}  # {title: poster_url}

    for html_file in html_files:
        try:
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()

            soup = BeautifulSoup(content, 'html.parser')
            items = soup.find_all('div', class_='item')

            for item in items:
                title_elem = item.find('span', class_='title')
                if not title_elem:
                    continue
                title = title_elem.get_text().strip()

                # 提取豆瓣 ID
                link = item.find('a', href=True)
                if link:
                    href = link['href']
                    match = re.search(r'subject/(\d+)/', href)
                    if match:
                        douban_ids[title] = match.group(1)

                # 提取海报 URL
                img = item.find('img')
                if img and img.get('src'):
                    poster_urls[title] = img['src']

        except Exception as e:
            print(f"  解析 {html_file} 失败: {e}")

    print(f"  提取到 {len(douban_ids)} 个豆瓣 ID")
    print(f"  提取到 {len(poster_urls)} 个海报 URL")
    return douban_ids, poster_urls


def query_omdb(title, year, api_key):
    """通过 OMDB API 获取片长、完整演员、获奖信息"""
    search_title = TITLE_ALIASES.get(title, title)

    url = "https://www.omdbapi.com/"
    params = {'apikey': api_key, 't': search_title, 'y': str(year), 'type': 'movie'}

    for attempt in range(MAX_RETRIES):
        try:
            resp = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
            resp.raise_for_status()
            data = resp.json()

            if data.get('Response') == 'True':
                return {
                    'runtime': data.get('Runtime', ''),
                    'actors': data.get('Actors', ''),
                    'awards': data.get('Awards', ''),
                }
            return None

        except requests.exceptions.RequestException as e:
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY * (attempt + 1))

    return None


def parse_runtime(runtime_str):
    """解析片长字符串为分钟数"""
    if not runtime_str or runtime_str == 'N/A':
        return None
    match = re.search(r'(\d+)\s*min', runtime_str)
    if match:
        return int(match.group(1))
    return None


def update_movies_data_py(enriched_data):
    """更新 movies_data.py，添加新字段"""
    if not os.path.exists(MOVIES_DATA_PY):
        print(f"警告: 找不到 {MOVIES_DATA_PY}，跳过更新")
        return

    with open(MOVIES_DATA_PY, 'r', encoding='utf-8') as f:
        content = f.read()

    # 备份
    backup_path = MOVIES_DATA_PY + '.bak2'
    if not os.path.exists(backup_path):
        shutil.copy2(MOVIES_DATA_PY, backup_path)
        print(f"已备份到 {backup_path}")

    updated_count = 0

    for rank_str, info in enriched_data.items():
        rank = int(rank_str)
        pattern = rf'("rank":\s*{rank},\s*"title":\s*"[^"]*")'
        match = re.search(pattern, content)
        if not match:
            continue

        entry_start = match.start()
        next_entry = content.find('"rank":', entry_start + 10)
        if next_entry == -1:
            next_entry = content.rfind('}')

        entry_block = content[entry_start:next_entry]

        # 添加各字段
        fields_to_add = []

        if 'douban_id' in info and info['douban_id'] and 'douban_id' not in entry_block:
            fields_to_add.append(f'"douban_id": "{info["douban_id"]}"')

        if 'runtime' in info and info['runtime'] and 'runtime' not in entry_block:
            fields_to_add.append(f'"runtime": {info["runtime"]}')

        if 'awards' in info and info['awards'] and 'awards' not in entry_block:
            # 转义引号
            awards_str = info['awards'].replace('"', '\\"')
            fields_to_add.append(f'"awards": "{awards_str}"')

        if 'poster_url' in info and info['poster_url'] and 'poster_url' not in entry_block:
            fields_to_add.append(f'"poster_url": "{info["poster_url"]}"')

        if not fields_to_add:
            continue

        # 在 summary 后面插入
        summary_pattern = r'("summary":\s*"[^"]*")'
        summary_match = re.search(summary_pattern, entry_block)

        if summary_match:
            insert_pos = entry_start + summary_match.end()
            new_fields = ',\n        ' + ',\n        '.join(fields_to_add)
            content = content[:insert_pos] + new_fields + content[insert_pos:]
            updated_count += 1

    with open(MOVIES_DATA_PY, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"已更新 {MOVIES_DATA_PY}，为 {updated_count} 部电影添加了新字段")


def main():
    print("=" * 60)
    print("豆瓣电影 Top 250 数据补充工具")
    print("=" * 60)

    # 加载现有数据
    sys.path.insert(0, '完善')
    from movies_data import movies

    print(f"已加载 {len(movies)} 部电影")

    # 从 HTML 提取豆瓣 ID 和海报
    douban_ids, poster_urls = extract_from_html_files()

    # 加载已有进度
    enriched_data = {}
    if os.path.exists(ENRICHED_JSON):
        with open(ENRICHED_JSON, 'r', encoding='utf-8') as f:
            enriched_data = json.load(f)
        print(f"已有 {len(enriched_data)} 条记录（断点续传）")

    # 统计
    success = len(enriched_data)
    omdb_count = 0
    local_count = 0

    print(f"\n开始补充数据...\n")

    for movie in movies:
        rank = str(movie['rank'])
        title = movie['title']
        year = movie['year']

        if rank in enriched_data:
            continue

        info = {}

        # 1. 豆瓣 ID（从本地 HTML）
        if title in douban_ids:
            info['douban_id'] = douban_ids[title]

        # 2. 海报 URL（从本地 HTML）
        if title in poster_urls:
            info['poster_url'] = poster_urls[title]

        # 3. 扩展演员到 5 人（内置数据）
        if title in CAST_EXTENSION:
            info['cast'] = CAST_EXTENSION[title]

        # 4. 获奖情况（内置数据）
        if title in AWARDS_DATA:
            info['awards'] = AWARDS_DATA[title]

        # 5. 片长和获奖（OMDB API，如果有 Key）
        if OMDB_API_KEY:
            omdb_result = query_omdb(title, year, OMDB_API_KEY)
            if omdb_result:
                if omdb_result['runtime']:
                    info['runtime'] = parse_runtime(omdb_result['runtime'])
                if omdb_result['awards'] and omdb_result['awards'] != 'N/A':
                    # OMDB 获奖信息可能更详细，优先使用
                    if 'awards' not in info or len(omdb_result['awards']) > len(info.get('awards', '')):
                        info['awards'] = omdb_result['awards']
                if omdb_result['actors'] and omdb_result['actors'] != 'N/A':
                    # OMDB 演员是英文名，仅在无内置数据时使用
                    if 'cast' not in info:
                        actors = [a.strip() for a in omdb_result['actors'].split(',')][:5]
                        info['cast'] = actors
                omdb_count += 1
                print(f"[{rank}/250] {title} ({year}) → OMDB ✓", end='')
            else:
                print(f"[{rank}/250] {title} ({year}) → OMDB 未找到", end='')
        else:
            print(f"[{rank}/250] {title} ({year}) → 本地数据", end='')

        # 显示补充了哪些字段
        fields = [k for k in info.keys()]
        if fields:
            print(f" [{', '.join(fields)}]")
        else:
            print(f" [无新数据]")

        enriched_data[rank] = info
        success += 1
        local_count += 1

        # 请求延迟
        if OMDB_API_KEY:
            delay = random.uniform(REQUEST_DELAY_MIN, REQUEST_DELAY_MAX)
            time.sleep(delay)

        # 每 20 部保存一次
        if success % 20 == 0:
            with open(ENRICHED_JSON, 'w', encoding='utf-8') as f:
                json.dump(enriched_data, f, ensure_ascii=False, indent=2)
            print(f"  --- 进度已保存 ({success} 部) ---\n")

    # 保存最终数据
    with open(ENRICHED_JSON, 'w', encoding='utf-8') as f:
        json.dump(enriched_data, f, ensure_ascii=False, indent=2)

    # 更新 movies_data.py
    print(f"\n更新 movies_data.py...")
    update_movies_data_py(enriched_data)

    # 统计
    has_douban_id = sum(1 for v in enriched_data.values() if 'douban_id' in v)
    has_runtime = sum(1 for v in enriched_data.values() if 'runtime' in v)
    has_awards = sum(1 for v in enriched_data.values() if 'awards' in v)
    has_cast = sum(1 for v in enriched_data.values() if 'cast' in v)
    has_poster = sum(1 for v in enriched_data.values() if 'poster_url' in v)

    print("\n" + "=" * 60)
    print("补充完成!")
    print(f"  处理: {success} 部电影")
    print(f"  豆瓣 ID: {has_douban_id} 部")
    print(f"  片长: {has_runtime} 部")
    print(f"  获奖情况: {has_awards} 部")
    print(f"  演员扩展: {has_cast} 部")
    print(f"  海报 URL: {has_poster} 部")
    print(f"  数据文件: {ENRICHED_JSON}")
    if OMDB_API_KEY:
        print(f"  OMDB 查询: {omdb_count} 次")
    print("=" * 60)


if __name__ == '__main__':
    main()
