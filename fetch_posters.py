"""
fetch_posters.py
从 OMDB API 获取豆瓣电影 Top 250 海报图片

使用方法:
  1. 在 https://www.omdbapi.com/apikey.aspx 获取免费 API Key
  2. 设置环境变量 OMDB_API_KEY 或在脚本中填入
  3. 运行: python fetch_posters.py

功能:
  - 读取 movies.json 获取电影标题和年份
  - 通过 OMDB API 搜索电影并获取海报 URL
  - 下载海报到 static/posters/ 目录
  - 更新 movies_data.py 添加 poster_url 字段
  - 支持断点续传（跳过已下载的海报）
  - 请求延迟 + 错误重试机制
"""

import json
import os
import time
import random
import re
import sys
import requests
from pathlib import Path
from urllib.parse import quote

# ==================== 配置 ====================

# OMDB API Key（免费申请: https://www.omdbapi.com/apikey.aspx）
OMDB_API_KEY = os.environ.get('OMDB_API_KEY', '')

# 文件路径
MOVIES_JSON = 'movies.json'
MOVIES_DATA_PY = os.path.join('完善', 'movies_data.py')
POSTERS_DIR = os.path.join('static', 'posters')

# 请求配置
REQUEST_DELAY_MIN = 0.3    # 最小延迟（秒）
REQUEST_DELAY_MAX = 0.8    # 最大延迟（秒）
MAX_RETRIES = 3            # 最大重试次数
RETRY_DELAY = 2            # 重试间隔（秒）
REQUEST_TIMEOUT = 10       # 请求超时（秒）

# 电影标题到英文的映射（OMDB 主要支持英文搜索）
TITLE_ALIASES = {
    "肖申克的救赎": "The Shawshank Redemption",
    "霸王别姬": "Farewell My Concubine",
    "泰坦尼克号": "Titanic",
    "阿甘正传": "Forrest Gump",
    "千与千寻": "Spirited Away",
    "美丽人生": "Life Is Beautiful",
    "星际穿越": "Interstellar",
    "这个杀手不太冷": "Leon The Professional",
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
    "龙猫": "My Neighbor Totoro",
    "当幸福来敲门": "The Pursuit of Happyness",
    "怦然心动": "Flipped",
    "触不可及": "The Intouchables",
    "天堂电影院": "Cinema Paradiso",
    "搏击俱乐部": "Fight Club",
    "摔跤吧！爸爸": "Dangal",
    "指环王：王者无敌": "The Lord of the Rings The Return of the King",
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
    "鬼灭之刃": "Demon Slayer",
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
    "长安三万里": "Chang An",
    "热烈": "One and Only",
}


def load_movies():
    """从 movies.json 加载电影数据"""
    if not os.path.exists(MOVIES_JSON):
        print(f"错误: 找不到 {MOVIES_JSON}")
        sys.exit(1)

    with open(MOVIES_JSON, 'r', encoding='utf-8') as f:
        movies = json.load(f)

    print(f"已加载 {len(movies)} 部电影数据")
    return movies


def search_omdb(title, year, api_key):
    """
    通过 OMDB API 搜索电影海报

    Args:
        title: 电影标题（优先使用英文）
        year: 上映年份
        api_key: OMDB API Key

    Returns:
        dict: {'poster_url': str, 'omdb_title': str} 或 None
    """
    # 优先使用英文标题搜索
    search_title = TITLE_ALIASES.get(title, title)

    url = f"https://www.omdbapi.com/"
    params = {
        'apikey': api_key,
        't': search_title,
        'y': str(year),
        'type': 'movie'
    }

    for attempt in range(MAX_RETRIES):
        try:
            resp = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
            resp.raise_for_status()
            data = resp.json()

            if data.get('Response') == 'True' and data.get('Poster') and data.get('Poster') != 'N/A':
                return {
                    'poster_url': data['Poster'],
                    'omdb_title': data.get('Title', search_title)
                }

            # 如果精确搜索失败，尝试模糊搜索
            if attempt == 0:
                params['s'] = search_title.split(':')[0].split('(')[0].strip()
                params.pop('t', None)
                resp2 = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
                resp2.raise_for_status()
                data2 = resp2.json()

                if data2.get('Response') == 'True' and data2.get('Search'):
                    for result in data2['Search'][:3]:
                        # 用搜索结果的第一条精确查询
                        detail_params = {
                            'apikey': api_key,
                            't': result['Title'],
                            'y': str(year),
                            'type': 'movie'
                        }
                        resp3 = requests.get(url, params=detail_params, timeout=REQUEST_TIMEOUT)
                        resp3.raise_for_status()
                        detail = resp3.json()

                        if detail.get('Response') == 'True' and detail.get('Poster') and detail.get('Poster') != 'N/A':
                            return {
                                'poster_url': detail['Poster'],
                                'omdb_title': detail.get('Title', search_title)
                            }

            return None

        except requests.exceptions.RequestException as e:
            print(f"    请求失败 (第{attempt + 1}次): {e}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY * (attempt + 1))

    return None


def download_poster(url, save_path):
    """
    下载海报图片到本地

    Args:
        url: 海报图片 URL
        save_path: 本地保存路径

    Returns:
        bool: 是否下载成功
    """
    for attempt in range(MAX_RETRIES):
        try:
            resp = requests.get(url, timeout=REQUEST_TIMEOUT, stream=True)
            resp.raise_for_status()

            # 检查是否为有效图片（至少 1KB）
            content_length = int(resp.headers.get('Content-Length', 0))
            if content_length > 0 and content_length < 1024:
                return False

            with open(save_path, 'wb') as f:
                for chunk in resp.iter_content(chunk_size=8192):
                    f.write(chunk)

            # 验证文件大小
            file_size = os.path.getsize(save_path)
            if file_size < 1024:
                os.remove(save_path)
                return False

            return True

        except requests.exceptions.RequestException as e:
            print(f"    下载失败 (第{attempt + 1}次): {e}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY * (attempt + 1))

    return False


def update_movies_data_py(poster_map):
    """
    更新 movies_data.py，为每部电影添加 poster_url 字段

    Args:
        poster_map: dict {rank: poster_url}
    """
    if not os.path.exists(MOVIES_DATA_PY):
        print(f"警告: 找不到 {MOVIES_DATA_PY}，跳过更新")
        return

    with open(MOVIES_DATA_PY, 'r', encoding='utf-8') as f:
        content = f.read()

    # 备份原文件
    backup_path = MOVIES_DATA_PY + '.bak'
    if not os.path.exists(backup_path):
        import shutil
        shutil.copy2(MOVIES_DATA_PY, backup_path)
        print(f"已备份原文件到 {backup_path}")

    # 使用正则为每个电影条目添加 poster_url
    updated_count = 0

    for rank, poster_url in poster_map.items():
        # 查找对应 rank 的电影条目
        # 匹配模式: "rank": N, 后面跟着 "title": "...",
        pattern = rf'("rank":\s*{rank},\s*"title":\s*"[^"]*")'
        match = re.search(pattern, content)

        if match:
            # 在 summary 字段后添加 poster_url
            # 找到该电影条目的 summary 行
            entry_start = match.start()
            # 找到这个电影字典的结束位置（下一个 "rank" 或列表结尾）
            next_entry = content.find('"rank":', entry_start + 10)
            if next_entry == -1:
                next_entry = content.rfind('}')

            entry_block = content[entry_start:next_entry]

            # 如果已经有 poster_url，跳过
            if 'poster_url' in entry_block:
                continue

            # 在 summary 行的末尾添加 poster_url
            summary_pattern = r'("summary":\s*"[^"]*")'
            summary_match = re.search(summary_pattern, entry_block)

            if summary_match:
                # 在 summary 后面插入 poster_url
                insert_pos = entry_start + summary_match.end()
                new_field = f',\n        "poster_url": "{poster_url}"'
                content = content[:insert_pos] + new_field + content[insert_pos:]
                updated_count += 1

    with open(MOVIES_DATA_PY, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"已更新 {MOVIES_DATA_PY}，添加了 {updated_count} 个 poster_url 字段")


def save_poster_map(poster_map):
    """保存海报映射到 JSON 文件（用于断点续传）"""
    map_file = 'poster_map.json'
    with open(map_file, 'w', encoding='utf-8') as f:
        json.dump(poster_map, f, ensure_ascii=False, indent=2)
    return map_file


def load_poster_map():
    """加载已有的海报映射（断点续传）"""
    map_file = 'poster_map.json'
    if os.path.exists(map_file):
        with open(map_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def main():
    print("=" * 60)
    print("豆瓣电影 Top 250 海报获取工具")
    print("=" * 60)

    # 检查 API Key
    if not OMDB_API_KEY:
        print("\n⚠️  未设置 OMDB API Key!")
        print("请通过以下方式获取免费 Key:")
        print("  1. 访问 https://www.omdbapi.com/apikey.aspx")
        print("  2. 填写邮箱获取 Key（即时生效）")
        print("  3. 设置环境变量: set OMDB_API_KEY=你的key")
        print("\n或者直接在脚本中修改 OMDB_API_KEY 变量")
        print("\n将使用占位图模式继续...\n")

        use_placeholder = True
    else:
        use_placeholder = False
        print(f"API Key: {OMDB_API_KEY[:8]}...")

    # 创建海报目录
    os.makedirs(POSTERS_DIR, exist_ok=True)
    print(f"海报保存目录: {POSTERS_DIR}/")

    # 加载电影数据
    movies = load_movies()

    # 加载已有映射（断点续传）
    poster_map = load_poster_map()
    if poster_map:
        print(f"已有 {len(poster_map)} 个海报记录（断点续传）")

    # 统计
    success_count = len(poster_map)
    fail_count = 0
    skip_count = 0

    print(f"\n开始获取海报...\n")

    for movie in movies:
        rank = movie.get('rank')
        title = movie.get('title', '')
        year = movie.get('year', '')

        # 跳过已处理的电影
        if str(rank) in poster_map:
            skip_count += 1
            continue

        # 文件名：使用排名作为文件名，保证唯一性
        filename = f"{rank}.jpg"
        filepath = os.path.join(POSTERS_DIR, filename)

        print(f"[{rank}/250] {title} ({year})...", end=' ')

        if use_placeholder:
            # 占位图模式：使用 picsum.photos
            poster_url = f"https://picsum.photos/seed/movie{rank}/300/450"
            if download_poster(poster_url, filepath):
                poster_map[str(rank)] = f"/static/posters/{filename}"
                success_count += 1
                print(f"✓ 占位图")
            else:
                fail_count += 1
                print(f"✗ 下载失败")
        else:
            # OMDB API 模式
            result = search_omdb(title, year, OMDB_API_KEY)

            if result:
                poster_url = result['poster_url']
                print(f"找到: {result['omdb_title']}", end=' ')

                if download_poster(poster_url, filepath):
                    poster_map[str(rank)] = f"/static/posters/{filename}"
                    success_count += 1
                    print(f"✓")
                else:
                    # 下载失败，记录原始 URL
                    poster_map[str(rank)] = poster_url
                    fail_count += 1
                    print(f"✗ 下载失败（已记录URL）")
            else:
                fail_count += 1
                print(f"✗ 未找到")

        # 请求延迟
        delay = random.uniform(REQUEST_DELAY_MIN, REQUEST_DELAY_MAX)
        time.sleep(delay)

        # 每 10 部保存一次进度
        if (success_count + fail_count) % 10 == 0:
            save_poster_map(poster_map)
            print(f"  --- 进度已保存 ({success_count} 成功) ---")

    # 保存最终映射
    save_poster_map(poster_map)

    # 更新 movies_data.py
    print(f"\n更新 movies_data.py...")
    update_movies_data_py(poster_map)

    # 输出统计
    print("\n" + "=" * 60)
    print("获取完成!")
    print(f"  成功: {success_count}")
    print(f"  失败: {fail_count}")
    print(f"  跳过: {skip_count}（已有记录）")
    print(f"  海报目录: {POSTERS_DIR}/")
    print(f"  映射文件: poster_map.json")
    print("=" * 60)


if __name__ == '__main__':
    main()
