"""
数据存储模块
提供CSV、JSON等多种格式的数据保存功能
"""

import csv
import json
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
from datetime import datetime
from dataclasses import asdict

from crawler import BlogPost

logger = logging.getLogger(__name__)


class DataStorage:
    """
    数据存储类
    
    支持将爬取的数据保存为多种格式：
    - CSV格式（默认，适合Excel打开）
    - JSON格式（适合程序处理）
    """
    
    def __init__(self, output_dir: str = "output"):
        """
        初始化存储器
        
        Args:
            output_dir: 输出目录路径
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def _generate_filename(self, prefix: str = "blog_posts", extension: str = "csv") -> str:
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
        articles: List[BlogPost],
        filename: Optional[str] = None,
        prefix: str = "blog_posts",
        encoding: str = "utf-8-sig"
    ) -> str:
        """
        将文章保存为CSV文件
        
        Args:
            articles: BlogPost列表
            filename: 指定文件名（可选）
            prefix: 文件名前缀
            encoding: 文件编码，utf-8-sig支持Excel中文显示
            
        Returns:
            保存的文件路径
        """
        if not articles:
            logger.warning("没有文章需要保存")
            return ""
            
        # 生成文件名
        if not filename:
            filename = self._generate_filename(prefix, "csv")
            
        filepath = self.output_dir / filename
        
        try:
            with open(filepath, 'w', newline='', encoding=encoding) as f:
                # 定义CSV列
                fieldnames = ['title', 'publish_time', 'author', 'summary', 'detail_url']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                
                # 写入表头
                writer.writeheader()
                
                # 写入数据
                for article in articles:
                    writer.writerow(asdict(article))
                    
            logger.info(f"成功保存 {len(articles)} 篇文章到: {filepath}")
            return str(filepath)
            
        except PermissionError:
            logger.error(f"权限错误：无法写入文件 {filepath}，请检查文件是否被占用")
            raise
        except Exception as e:
            logger.error(f"保存CSV文件时出错: {str(e)}")
            raise
            
    def save_to_json(
        self,
        articles: List[BlogPost],
        filename: Optional[str] = None,
        prefix: str = "blog_posts",
        encoding: str = "utf-8",
        indent: int = 2
    ) -> str:
        """
        将文章保存为JSON文件
        
        Args:
            articles: BlogPost列表
            filename: 指定文件名（可选）
            prefix: 文件名前缀
            encoding: 文件编码
            indent: JSON缩进空格数
            
        Returns:
            保存的文件路径
        """
        if not articles:
            logger.warning("没有文章需要保存")
            return ""
            
        # 生成文件名
        if not filename:
            filename = self._generate_filename(prefix, "json")
            
        filepath = self.output_dir / filename
        
        try:
            # 转换为字典列表
            data = [asdict(article) for article in articles]
            
            with open(filepath, 'w', encoding=encoding) as f:
                json.dump(data, f, ensure_ascii=False, indent=indent)
                
            logger.info(f"成功保存 {len(articles)} 篇文章到: {filepath}")
            return str(filepath)
            
        except PermissionError:
            logger.error(f"权限错误：无法写入文件 {filepath}，请检查文件是否被占用")
            raise
        except Exception as e:
            logger.error(f"保存JSON文件时出错: {str(e)}")
            raise
            
    def save_to_multiple_formats(
        self,
        articles: List[BlogPost],
        formats: List[str] = None,
        prefix: str = "blog_posts"
    ) -> Dict[str, str]:
        """
        同时保存为多种格式
        
        Args:
            articles: BlogPost列表
            formats: 格式列表，可选值：csv, json
            prefix: 文件名前缀
            
        Returns:
            格式到文件路径的映射字典
        """
        formats = formats or ['csv']
        saved_files = {}
        
        # 生成统一的时间戳文件名基础
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        for fmt in formats:
            try:
                if fmt.lower() == 'csv':
                    filename = f"{prefix}_{timestamp}.csv"
                    filepath = self.save_to_csv(articles, filename)
                    saved_files['csv'] = filepath
                    
                elif fmt.lower() == 'json':
                    filename = f"{prefix}_{timestamp}.json"
                    filepath = self.save_to_json(articles, filename)
                    saved_files['json'] = filepath
                    
                else:
                    logger.warning(f"不支持的格式: {fmt}")
                    
            except Exception as e:
                logger.error(f"保存 {fmt} 格式时出错: {str(e)}")
                
        return saved_files
        
    def append_to_csv(
        self,
        articles: List[BlogPost],
        filepath: str,
        encoding: str = "utf-8-sig"
    ) -> bool:
        """
        追加文章到现有CSV文件
        
        Args:
            articles: BlogPost列表
            filepath: CSV文件路径
            encoding: 文件编码
            
        Returns:
            是否成功
        """
        if not articles:
            return False
            
        path = Path(filepath)
        file_exists = path.exists()
        
        try:
            with open(path, 'a', newline='', encoding=encoding) as f:
                fieldnames = ['title', 'publish_time', 'author', 'summary', 'detail_url']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                
                # 如果文件不存在，写入表头
                if not file_exists:
                    writer.writeheader()
                    
                # 写入数据
                for article in articles:
                    writer.writerow(asdict(article))
                    
            logger.info(f"成功追加 {len(articles)} 篇文章到: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"追加到CSV文件时出错: {str(e)}")
            return False


class DataExporter:
    """
    数据导出工具类
    
    提供额外的数据导出功能，如按条件筛选后导出
    """
    
    def __init__(self, storage: DataStorage = None):
        """
        初始化导出器
        
        Args:
            storage: DataStorage实例
        """
        self.storage = storage or DataStorage()
        
    def export_by_author(
        self,
        articles: List[BlogPost],
        author: str,
        output_format: str = "csv"
    ) -> str:
        """
        按作者筛选导出
        
        Args:
            articles: BlogPost列表
            author: 作者名称
            output_format: 输出格式
            
        Returns:
            保存的文件路径
        """
        filtered = [a for a in articles if author.lower() in a.author.lower()]
        
        if not filtered:
            logger.warning(f"未找到作者 '{author}' 的文章")
            return ""
            
        if output_format.lower() == 'csv':
            return self.storage.save_to_csv(filtered, prefix=f"posts_by_{author}")
        else:
            return self.storage.save_to_json(filtered, prefix=f"posts_by_{author}")
            
    def export_by_keyword(
        self,
        articles: List[BlogPost],
        keyword: str,
        output_format: str = "csv"
    ) -> str:
        """
        按关键词筛选导出（搜索标题和摘要）
        
        Args:
            articles: BlogPost列表
            keyword: 关键词
            output_format: 输出格式
            
        Returns:
            保存的文件路径
        """
        keyword_lower = keyword.lower()
        filtered = [
            a for a in articles 
            if keyword_lower in a.title.lower() or keyword_lower in a.summary.lower()
        ]
        
        if not filtered:
            logger.warning(f"未找到包含关键词 '{keyword}' 的文章")
            return ""
            
        if output_format.lower() == 'csv':
            return self.storage.save_to_csv(filtered, prefix=f"posts_keyword_{keyword}")
        else:
            return self.storage.save_to_json(filtered, prefix=f"posts_keyword_{keyword}")
