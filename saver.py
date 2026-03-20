"""
数据保存模块
负责将爬取的文章信息保存到各种格式
"""

import csv
import json
import os
from datetime import datetime
from typing import List, Optional, Dict, Any

from crawler import ArticleInfo


class DataSaver:
    """
    数据保存类
    
    支持将文章信息保存为CSV、JSON等格式
    """
    
    CSV_FIELDNAMES = ['title', 'publish_time', 'author', 'summary', 'detail_url', 'crawl_time']

    def __init__(self, output_dir: str = "output"):
        """
        初始化数据保存器
        
        Args:
            output_dir: 输出目录路径
        """
        self.output_dir = output_dir
        self._ensure_output_dir()

    def _ensure_output_dir(self) -> None:
        """确保输出目录存在"""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            print(f"创建输出目录: {self.output_dir}")

    def _generate_filename(self, prefix: str, extension: str) -> str:
        """
        生成带时间戳的文件名
        
        Args:
            prefix: 文件名前缀
            extension: 文件扩展名
            
        Returns:
            完整文件名
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"{prefix}_{timestamp}.{extension}"

    def save_to_csv(
        self, 
        articles: List[ArticleInfo], 
        filename: Optional[str] = None,
        encoding: str = 'utf-8-sig'
    ) -> str:
        """
        保存文章列表到CSV文件
        
        Args:
            articles: 文章信息列表
            filename: 自定义文件名，不指定则自动生成
            encoding: 文件编码，默认utf-8-sig（支持Excel打开）
            
        Returns:
            保存的文件路径
        """
        if not articles:
            print("警告: 没有文章需要保存")
            return ""
        
        if not filename:
            filename = self._generate_filename("articles", "csv")
        
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            with open(filepath, 'w', newline='', encoding=encoding) as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=self.CSV_FIELDNAMES)
                writer.writeheader()
                
                for article in articles:
                    writer.writerow(article.to_dict())
            
            print(f"成功保存 {len(articles)} 篇文章到: {filepath}")
            return filepath
            
        except IOError as e:
            print(f"保存CSV文件失败: {e}")
            return ""
        except Exception as e:
            print(f"发生未知错误: {e}")
            return ""

    def save_to_json(
        self, 
        articles: List[ArticleInfo], 
        filename: Optional[str] = None,
        indent: int = 2,
        ensure_ascii: bool = False
    ) -> str:
        """
        保存文章列表到JSON文件
        
        Args:
            articles: 文章信息列表
            filename: 自定义文件名，不指定则自动生成
            indent: JSON缩进空格数
            ensure_ascii: 是否确保ASCII编码
            
        Returns:
            保存的文件路径
        """
        if not articles:
            print("警告: 没有文章需要保存")
            return ""
        
        if not filename:
            filename = self._generate_filename("articles", "json")
        
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            data = {
                'total': len(articles),
                'crawl_time': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'articles': [article.to_dict() for article in articles]
            }
            
            with open(filepath, 'w', encoding='utf-8') as jsonfile:
                json.dump(data, jsonfile, indent=indent, ensure_ascii=ensure_ascii)
            
            print(f"成功保存 {len(articles)} 篇文章到: {filepath}")
            return filepath
            
        except IOError as e:
            print(f"保存JSON文件失败: {e}")
            return ""
        except Exception as e:
            print(f"发生未知错误: {e}")
            return ""

    def append_to_csv(
        self, 
        articles: List[ArticleInfo], 
        filepath: str
    ) -> bool:
        """
        追加文章到现有CSV文件
        
        Args:
            articles: 文章信息列表
            filepath: CSV文件路径
            
        Returns:
            是否成功
        """
        if not articles:
            print("警告: 没有文章需要追加")
            return False
        
        try:
            file_exists = os.path.exists(filepath)
            
            with open(filepath, 'a', newline='', encoding='utf-8-sig') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=self.CSV_FIELDNAMES)
                
                if not file_exists:
                    writer.writeheader()
                
                for article in articles:
                    writer.writerow(article.to_dict())
            
            print(f"成功追加 {len(articles)} 篇文章到: {filepath}")
            return True
            
        except IOError as e:
            print(f"追加CSV文件失败: {e}")
            return False

    def load_from_csv(self, filepath: str) -> List[Dict[str, Any]]:
        """
        从CSV文件加载文章数据
        
        Args:
            filepath: CSV文件路径
            
        Returns:
            文章字典列表
        """
        articles = []
        
        try:
            with open(filepath, 'r', encoding='utf-8-sig') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    articles.append(dict(row))
            
            print(f"从 {filepath} 加载了 {len(articles)} 篇文章")
            return articles
            
        except FileNotFoundError:
            print(f"文件不存在: {filepath}")
            return []
        except IOError as e:
            print(f"读取CSV文件失败: {e}")
            return []

    def get_statistics(self, articles: List[ArticleInfo]) -> Dict[str, Any]:
        """
        获取文章统计信息
        
        Args:
            articles: 文章信息列表
            
        Returns:
            统计信息字典
        """
        if not articles:
            return {'total': 0}
        
        authors = [a.author for a in articles if a.author]
        
        stats = {
            'total': len(articles),
            'with_author': len(authors),
            'with_time': len([a for a in articles if a.publish_time]),
            'with_summary': len([a for a in articles if a.summary]),
            'unique_authors': len(set(authors)) if authors else 0,
        }
        
        return stats

    def print_summary(self, articles: List[ArticleInfo]) -> None:
        """
        打印文章摘要信息
        
        Args:
            articles: 文章信息列表
        """
        stats = self.get_statistics(articles)
        
        print("\n" + "=" * 50)
        print("爬取结果统计")
        print("=" * 50)
        print(f"总文章数: {stats['total']}")
        print(f"包含作者: {stats['with_author']}")
        print(f"包含时间: {stats['with_time']}")
        print(f"包含摘要: {stats['with_summary']}")
        print(f"独立作者数: {stats['unique_authors']}")
        print("=" * 50)
        
        if articles:
            print("\n前5篇文章预览:")
            print("-" * 50)
            for i, article in enumerate(articles[:5], 1):
                print(f"{i}. {article.title[:50]}...")
                if article.author:
                    print(f"   作者: {article.author}")
                if article.publish_time:
                    print(f"   时间: {article.publish_time}")
                print()
