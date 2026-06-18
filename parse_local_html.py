from bs4 import BeautifulSoup
import csv

def parse_douban_html(html_file):
    """解析豆瓣电影Top250 HTML文件"""
    
    # 读取HTML文件
    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # 创建BeautifulSoup对象
    soup = BeautifulSoup(html_content, 'lxml')
    
    # 查找电影列表
    movie_list = soup.find('ol', class_='grid_view')
    
    if not movie_list:
        print("未找到电影列表")
        return []
    
    movies = []
    items = movie_list.find_all('div', class_='item')
    
    print(f"找到 {len(items)} 部电影\n")
    
    for idx, item in enumerate(items, 1):
        try:
            # 提取排名
            rank_elem = item.find('em')
            rank = rank_elem.get_text().strip() if rank_elem else str(idx)
            
            # 提取标题（可能有多个title span）
            title_elems = item.find_all('span', class_='title')
            if title_elems:
                # 第一个是中文标题
                title = title_elems[0].get_text().strip()
                # 如果有英文标题，也提取出来
                if len(title_elems) > 1:
                    english_title = title_elems[1].get_text().strip()
                    title = f"{title} {english_title}"
            else:
                title = ''
            
            # 提取评分
            rating_elem = item.find('span', class_='rating_num')
            rating = rating_elem.get_text().strip() if rating_elem else ''
            
            # 提取评价人数
            rating_text = item.find('div', property="v:average")
            if rating_text:
                # 查找评价人数
                eval_span = rating_text.find_next_sibling('span')
                eval_count = eval_span.get_text().strip() if eval_span else ''
            else:
                eval_count = ''
            
            # 提取短评
            quote_p = item.find('p', class_='quote')
            if quote_p:
                quote_span = quote_p.find('span')
                quote = quote_span.get_text().strip() if quote_span else '暂无短评'
            else:
                quote = '暂无短评'
            
            # 提取导演和主演信息
            info_p = item.find('div', class_='bd').find('p')
            if info_p:
                info_text = info_p.get_text().strip()
                # 清理文本
                info_text = ' '.join(info_text.split())
            else:
                info_text = ''
            
            # 提取年份和国家
            year_country = ''
            if info_p:
                br_tags = info_p.find_all('br')
                if len(br_tags) >= 2:
                    # 第二行包含年份和国家
                    year_country = br_tags[1].previous_sibling.strip() if br_tags[1].previous_sibling else ''
            
            movie_info = {
                'rank': rank,
                'title': title,
                'rating': rating,
                'eval_count': eval_count,
                'quote': quote,
                'info': info_text,
                'year_country': year_country
            }
            
            movies.append(movie_info)
            
            # 打印前几部电影的信息
            if idx <= 5:
                print(f"{rank}. {title}")
                print(f"   评分: {rating} | {eval_count}")
                print(f"   短评: {quote}")
                print()
                
        except Exception as e:
            print(f"解析第 {idx} 部电影时出错: {e}")
            continue
    
    return movies


def save_to_csv(movies, filename='douban_top250_parsed.csv'):
    """将数据保存为CSV文件"""
    if not movies:
        print("没有数据可保存")
        return False
    
    try:
        with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
            fieldnames = ['rank', 'title', 'rating', 'eval_count', 'quote', 'info', 'year_country']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for movie in movies:
                writer.writerow(movie)
        
        print(f"\n✓ 数据已保存到 {filename}")
        print(f"✓ 共保存 {len(movies)} 条记录")
        return True
    except Exception as e:
        print(f"✗ 保存CSV文件时出错: {e}")
        return False


def main():
    html_file = '豆瓣电影 Top 250.html'
    
    print("="*60)
    print("开始解析豆瓣电影Top250 HTML文件...")
    print("="*60)
    print()
    
    # 解析HTML
    movies = parse_douban_html(html_file)
    
    if movies:
        print("="*60)
        print(f"解析完成！共获取到 {len(movies)} 部电影")
        print("="*60)
        
        # 保存为CSV
        save_to_csv(movies)
        
        # 显示统计信息
        ratings = [float(m['rating']) for m in movies if m['rating']]
        if ratings:
            print(f"\n统计信息:")
            print(f"  最高评分: {max(ratings)}")
            print(f"  最低评分: {min(ratings)}")
            print(f"  平均评分: {sum(ratings)/len(ratings):.2f}")
    else:
        print("未获取到任何数据")


if __name__ == "__main__":
    main()
