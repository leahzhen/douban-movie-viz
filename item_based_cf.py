import pandas as pd
import numpy as np
from collections import defaultdict


class ItemBasedCF:
    """基于物品的协同过滤推荐算法"""
    
    def __init__(self, similarity_method='cosine'):
        """
        初始化推荐器
        
        参数:
            similarity_method: 相似度计算方法，'cosine'或'pearson'
        """
        self.similarity_method = similarity_method
        self.item_similarity_matrix = None
        self.user_item_matrix = None
        self.items = None
        self.users = None
    
    def fit(self, ratings_df):
        """
        训练模型，计算物品相似度矩阵
        
        参数:
            ratings_df: DataFrame，包含'user_id', 'item_id', 'rating'三列
        """
        print("=" * 70)
        print("基于物品的协同过滤推荐系统")
        print("=" * 70)
        
        # 构建用户-物品评分矩阵
        self.user_item_matrix = ratings_df.pivot_table(
            index='user_id', 
            columns='item_id', 
            values='rating'
        )
        
        self.users = self.user_item_matrix.index.tolist()
        self.items = self.user_item_matrix.columns.tolist()
        
        print(f"✓ 用户数量: {len(self.users)}")
        print(f"✓ 物品数量: {len(self.items)}")
        print(f"✓ 评分矩阵形状: {self.user_item_matrix.shape}")
        print(f"✓ 稀疏度: {1 - self.user_item_matrix.count().sum() / (len(self.users) * len(self.items)):.2%}")
        
        # 计算物品相似度矩阵
        print("\n正在计算物品相似度矩阵...")
        self.item_similarity_matrix = self._calculate_item_similarity()
        print(f"✓ 相似度矩阵形状: {self.item_similarity_matrix.shape}")
        
        return self
    
    def _calculate_item_similarity(self):
        """
        计算物品之间的相似度
        
        返回:
            DataFrame: 物品相似度矩阵
        """
        if self.similarity_method == 'cosine':
            # 使用余弦相似度
            items_matrix = self.user_item_matrix.T.fillna(0)
            
            # 计算余弦相似度
            norm = np.linalg.norm(items_matrix.values, axis=1)
            norm[norm == 0] = 1  # 避免除零
            
            # 标准化
            normalized = items_matrix.values / norm[:, np.newaxis]
            similarity = np.dot(normalized, normalized.T)
            
        elif self.similarity_method == 'pearson':
            # 使用皮尔逊相关系数
            similarity = self.user_item_matrix.T.corr()
            similarity = similarity.fillna(0)
        else:
            raise ValueError(f"不支持的相似度方法: {self.similarity_method}")
        
        # 转换为DataFrame
        similarity_df = pd.DataFrame(
            similarity,
            index=self.items,
            columns=self.items
        )
        
        return similarity_df
    
    def recommend(self, user_id, n_recommendations=5, exclude_rated=True):
        """
        为指定用户推荐物品
        
        参数:
            user_id: 用户ID
            n_recommendations: 推荐数量，默认5
            exclude_rated: 是否排除用户已评分的物品
            
        返回:
            list: 推荐的物品ID列表
        """
        if user_id not in self.users:
            raise ValueError(f"用户 {user_id} 不存在于训练数据中")
        
        # 获取用户已评分的物品
        user_ratings = self.user_item_matrix.loc[user_id].dropna()
        rated_items = user_ratings.index.tolist()
        
        if len(rated_items) == 0:
            print(f"⚠ 警告: 用户 {user_id} 没有任何评分记录")
            return []
        
        # 计算未评分物品的预测得分
        all_items = set(self.items)
        unrated_items = list(all_items - set(rated_items)) if exclude_rated else self.items
        
        predictions = {}
        
        for item in unrated_items:
            if item not in self.item_similarity_matrix.index:
                continue
                
            # 获取该物品与用户已评分物品的相似度
            similarities = self.item_similarity_matrix.loc[item, rated_items]
            ratings = user_ratings[rated_items]
            
            # 只考虑有相似度的物品
            valid_mask = similarities != 0
            if not valid_mask.any():
                continue
            
            valid_similarities = similarities[valid_mask]
            valid_ratings = ratings[valid_mask]
            
            # 加权平均计算预测评分
            if valid_similarities.sum() != 0:
                predicted_rating = (valid_similarities * valid_ratings).sum() / valid_similarities.abs().sum()
                predictions[item] = predicted_rating
        
        if not predictions:
            print(f"⚠ 警告: 无法为用户 {user_id} 生成推荐")
            return []
        
        # 按预测评分排序，取前N个
        sorted_items = sorted(predictions.items(), key=lambda x: x[1], reverse=True)
        recommended_items = [item for item, score in sorted_items[:n_recommendations]]
        
        return recommended_items
    
    def recommend_with_scores(self, user_id, n_recommendations=5, exclude_rated=True):
        """
        为指定用户推荐物品并返回预测评分
        
        参数:
            user_id: 用户ID
            n_recommendations: 推荐数量，默认5
            exclude_rated: 是否排除用户已评分的物品
            
        返回:
            DataFrame: 包含推荐物品和预测评分
        """
        if user_id not in self.users:
            raise ValueError(f"用户 {user_id} 不存在于训练数据中")
        
        # 获取用户已评分的物品
        user_ratings = self.user_item_matrix.loc[user_id].dropna()
        rated_items = user_ratings.index.tolist()
        
        if len(rated_items) == 0:
            print(f"⚠ 警告: 用户 {user_id} 没有任何评分记录")
            return pd.DataFrame()
        
        # 计算未评分物品的预测得分
        all_items = set(self.items)
        unrated_items = list(all_items - set(rated_items)) if exclude_rated else self.items
        
        predictions = []
        
        for item in unrated_items:
            if item not in self.item_similarity_matrix.index:
                continue
                
            # 获取该物品与用户已评分物品的相似度
            similarities = self.item_similarity_matrix.loc[item, rated_items]
            ratings = user_ratings[rated_items]
            
            # 只考虑有相似度的物品
            valid_mask = similarities != 0
            if not valid_mask.any():
                continue
            
            valid_similarities = similarities[valid_mask]
            valid_ratings = ratings[valid_mask]
            
            # 加权平均计算预测评分
            if valid_similarities.sum() != 0:
                predicted_rating = (valid_similarities * valid_ratings).sum() / valid_similarities.abs().sum()
                predictions.append({
                    'item_id': item,
                    'predicted_rating': round(predicted_rating, 4)
                })
        
        if not predictions:
            print(f"⚠ 警告: 无法为用户 {user_id} 生成推荐")
            return pd.DataFrame()
        
        # 转换为DataFrame并排序
        pred_df = pd.DataFrame(predictions)
        pred_df = pred_df.sort_values('predicted_rating', ascending=False)
        
        return pred_df.head(n_recommendations)
    
    def get_similar_items(self, item_id, n_similar=5):
        """
        获取与指定物品最相似的N个物品
        
        参数:
            item_id: 物品ID
            n_similar: 相似物品数量
            
        返回:
            DataFrame: 相似物品及其相似度
        """
        if item_id not in self.items:
            raise ValueError(f"物品 {item_id} 不存在")
        
        similarities = self.item_similarity_matrix.loc[item_id].drop(item_id)
        similar_items = similarities.nlargest(n_similar)
        
        result = pd.DataFrame({
            'item_id': similar_items.index,
            'similarity': similar_items.values
        })
        
        return result


def generate_sample_data(n_users=50, n_items=100, sparsity=0.8):
    """
    生成示例评分数据
    
    参数:
        n_users: 用户数量
        n_items: 物品数量
        sparsity: 稀疏度（0-1）
        
    返回:
        DataFrame: 评分数据
    """
    np.random.seed(42)
    
    # 生成所有可能的用户-物品组合
    users = range(1, n_users + 1)
    items = range(1, n_items + 1)
    
    ratings = []
    for user in users:
        for item in items:
            # 根据稀疏度决定是否生成评分
            if np.random.random() > sparsity:
                rating = np.random.randint(1, 6)  # 1-5分
                ratings.append({
                    'user_id': user,
                    'item_id': item,
                    'rating': rating
                })
    
    return pd.DataFrame(ratings)


def main():
    """主函数 - 演示推荐系统"""
    
    print("\n" + "=" * 70)
    print("示例1: 使用随机生成的数据")
    print("=" * 70)
    
    # 生成示例数据
    print("\n生成示例评分数据...")
    ratings_df = generate_sample_data(n_users=50, n_items=100, sparsity=0.85)
    print(f"✓ 生成了 {len(ratings_df)} 条评分记录")
    print(f"\n数据预览:")
    print(ratings_df.head(10))
    
    # 初始化并训练推荐器
    recommender = ItemBasedCF(similarity_method='cosine')
    recommender.fit(ratings_df)
    
    # 为用户1推荐
    print("\n" + "-" * 70)
    print("为用户 1 推荐电影:")
    print("-" * 70)
    recommendations = recommender.recommend(user_id=1, n_recommendations=5)
    print(f"推荐的电影ID: {recommendations}")
    
    # 显示带评分的推荐
    print("\n详细推荐结果（含预测评分）:")
    rec_with_scores = recommender.recommend_with_scores(user_id=1, n_recommendations=5)
    print(rec_with_scores.to_string(index=False))
    
    # 查看相似物品
    print("\n" + "-" * 70)
    print("查找与物品 1 最相似的物品:")
    print("-" * 70)
    similar_items = recommender.get_similar_items(item_id=1, n_similar=5)
    print(similar_items.to_string(index=False))
    
    # 为多个用户推荐
    print("\n" + "-" * 70)
    print("为多个用户推荐:")
    print("-" * 70)
    for user_id in [1, 2, 3, 4, 5]:
        recs = recommender.recommend(user_id=user_id, n_recommendations=5)
        print(f"用户 {user_id}: {recs}")
    
    print("\n" + "=" * 70)
    print("示例2: 使用豆瓣电影数据（如果存在）")
    print("=" * 70)
    
    # 尝试加载真实的豆瓣电影数据
    import os
    sentiment_file = 'douban_top250_with_sentiment.csv'
    
    if os.path.exists(sentiment_file):
        print(f"\n加载文件: {sentiment_file}")
        
        # 读取数据
        df = pd.read_csv(sentiment_file, encoding='utf-8-sig')
        
        # 创建模拟的用户评分数据
        # 这里我们假设每个用户对不同电影有不同的情感倾向作为评分
        np.random.seed(123)
        
        # 选择前50部电影
        movies = df['rank'].head(50).tolist()
        
        # 生成20个用户的评分
        users_ratings = []
        for user_id in range(1, 21):
            for movie_rank in movies:
                # 模拟评分：基于情感得分加上一些随机性
                if np.random.random() > 0.7:  # 30%的评分率
                    base_rating = np.random.uniform(3, 5)
                    rating = min(5, max(1, int(base_rating)))
                    users_ratings.append({
                        'user_id': user_id,
                        'item_id': movie_rank,
                        'rating': rating
                    })
        
        movie_ratings_df = pd.DataFrame(users_ratings)
        print(f"✓ 创建了 {len(movie_ratings_df)} 条模拟评分记录")
        print(f"✓ 用户数: {movie_ratings_df['user_id'].nunique()}")
        print(f"✓ 电影数: {movie_ratings_df['item_id'].nunique()}")
        
        # 训练推荐器
        movie_recommender = ItemBasedCF(similarity_method='cosine')
        movie_recommender.fit(movie_ratings_df)
        
        # 为用户1推荐
        print("\n为用户 1 推荐豆瓣Top电影:")
        recs = movie_recommender.recommend_with_scores(user_id=1, n_recommendations=5)
        if not recs.empty:
            print(recs.to_string(index=False))
            
            # 映射电影排名到电影名称
            rank_to_title = dict(zip(df['rank'], df['title']))
            recs_with_titles = recs.copy()
            recs_with_titles['movie_title'] = recs_with_titles['item_id'].map(rank_to_title)
            print("\n推荐结果（含电影名称）:")
            print(recs_with_titles[['item_id', 'movie_title', 'predicted_rating']].to_string(index=False))
    else:
        print(f"\n⚠ 未找到文件: {sentiment_file}")
        print("跳过真实数据演示")
    
    print("\n" + "=" * 70)
    print("推荐系统演示完成！")
    print("=" * 70)


if __name__ == '__main__':
    main()
