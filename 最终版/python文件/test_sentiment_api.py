"""
测试情感分析API
"""

import requests
import json


def test_sentiment_api():
    """测试情感分析API"""
    
    api_url = "http://127.0.0.1:5000/api/sentiment"
    
    print("="*80)
    print("🧪 测试情感分析API")
    print("="*80)
    print(f"\n请求URL: {api_url}\n")
    
    try:
        # 发送GET请求
        response = requests.get(api_url)
        
        # 检查响应状态码
        if response.status_code == 200:
            print("✅ API请求成功！")
            print(f"状态码: {response.status_code}")
            
            # 解析JSON数据
            data = response.json()
            
            print("\n" + "="*80)
            print("📊 情感分析统计结果")
            print("="*80)
            
            # 显示基本信息
            print(f"\n总电影数: {data['total_movies']}")
            print(f"\n统计数据:")
            print(f"  平均情感分: {data['statistics']['average']}")
            print(f"  最高情感分: {data['statistics']['max']}")
            print(f"  最低情感分: {data['statistics']['min']}")
            print(f"  中位数: {data['statistics']['median']}")
            
            # 显示分类统计
            print(f"\n情感分类统计:")
            print(f"  🟢 积极情感 (>= 0.6): {data['classification']['positive']['count']} 部 ({data['classification']['positive']['percentage']}%)")
            print(f"  🟡 中性情感 (0.4-0.6): {data['classification']['neutral']['count']} 部 ({data['classification']['neutral']['percentage']}%)")
            print(f"  🔴 消极情感 (< 0.4): {data['classification']['negative']['count']} 部 ({data['classification']['negative']['percentage']}%)")
            
            # 显示ECharts饼图数据
            print(f"\n📈 ECharts饼图数据:")
            for item in data['pie_chart_data']:
                print(f"  {item['name']}: {item['value']}")
            
            # 显示ECharts柱状图数据
            print(f"\n📊 ECharts柱状图数据:")
            print(f"  分类: {data['bar_chart_data']['categories']}")
            print(f"  数量: {data['bar_chart_data']['values']}")
            print(f"  百分比: {data['bar_chart_data']['percentages']}")
            
            # 显示部分电影示例
            print(f"\n🎬 积极情感电影示例（前5部）:")
            for movie in data['top_positive_movies'][:5]:
                print(f"  #{int(movie['rank'])} {movie['title']} - 得分: {movie['Sentiment-score']}")
            
            print(f"\n🎬 中性情感电影示例:")
            for movie in data['top_neutral_movies'][:3]:
                print(f"  #{int(movie['rank'])} {movie['title']} - 得分: {movie['Sentiment-score']}")
            
            print(f"\n🎬 消极情感电影示例:")
            for movie in data['top_negative_movies'][:3]:
                print(f"  #{int(movie['rank'])} {movie['title']} - 得分: {movie['Sentiment-score']}")
            
            # 保存完整JSON到文件
            output_file = 'sentiment_api_response.json'
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"\n💾 完整响应已保存到: {output_file}")
            
            print("\n" + "="*80)
            print("✅ 测试完成！")
            print("="*80)
            
        else:
            print(f"❌ API请求失败")
            print(f"状态码: {response.status_code}")
            print(f"响应内容: {response.text}")
    
    except requests.exceptions.ConnectionError:
        print("❌ 连接失败：请确保Flask服务器正在运行")
        print("   运行命令: python app.py")
    
    except Exception as e:
        print(f"❌ 发生错误: {e}")


if __name__ == '__main__':
    test_sentiment_api()
