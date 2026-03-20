# 数据保存模块
import csv
from typing import List, Dict
import os

class DataSaver:
    """数据保存类"""
    
    @staticmethod
    def save_to_csv(articles: List[Dict[str, str]], filename: str = 'blog_articles.csv', encoding: str = 'utf-8-sig') -> bool:
        """
        保存文章列表到CSV文件
        :param articles: 文章列表
        :param filename: 输出文件名
        :param encoding: 文件编码（默认utf-8-sig兼容Excel）
        :return: 保存成功返回True
        """
        if not articles:
            print("[警告] 没有数据需要保存")
            return False
        
        # 确定字段顺序
        fieldnames = ['title', 'author', 'pub_date', 'summary', 'link']
        
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(os.path.abspath(filename)) if os.path.dirname(filename) else '.', exist_ok=True)
            
            with open(filename, 'w', newline='', encoding=encoding) as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                # 写入表头（中文）
                writer.writerow({
                    'title': '文章标题',
                    'author': '作者',
                    'pub_date': '发布时间',
                    'summary': '摘要',
                    'link': '详情链接'
                })
                
                # 写入数据
                for article in articles:
                    writer.writerow(article)
            
            print(f"[成功] 数据已保存到: {os.path.abspath(filename)}")
            return True
            
        except IOError as e:
            print(f"[错误] 保存文件失败: {str(e)}")
            return False
        except Exception as e:
            print(f"[错误] 未知错误: {str(e)}")
            return False
    
    @staticmethod
    def print_articles(articles: List[Dict[str, str]], limit: int = 5) -> None:
        """
        在控制台打印文章摘要
        :param articles: 文章列表
        :param limit: 打印数量限制
        """
        if not articles:
            print("[信息] 没有文章数据")
            return
        
        print(f"\n{'='*80}")
        print(f"[预览] 共 {len(articles)} 篇文章（显示前 {min(limit, len(articles))} 篇）")
        print('='*80)
        
        for i, article in enumerate(articles[:limit], 1):
            print(f"\n[{i}] 标题: {article['title'][:50]}{'...' if len(article['title'])>50 else ''}")
            print(f"    作者: {article['author'] or '未知'}")
            print(f"    时间: {article['pub_date'] or '未知'}")
            print(f"    链接: {article['link'] or '无'}")
            if article['summary']:
                print(f"    摘要: {article['summary'][:80]}{'...' if len(article['summary'])>80 else ''}")
        
        print('='*80)
