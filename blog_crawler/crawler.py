# 爬虫核心逻辑模块
import time
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from urllib.parse import urljoin, urlparse
from .config import get_random_headers, get_random_delay

class BlogCrawler:
    """博客文章爬虫类"""
    
    def __init__(self, base_url: str, min_delay: float = None, max_delay: float = None):
        """
        初始化爬虫
        :param base_url: 目标博客列表页URL
        :param min_delay: 最小请求延时（秒），覆盖配置文件
        :param max_delay: 最大请求延时（秒），覆盖配置文件
        """
        self.base_url = base_url
        self.min_delay = min_delay
        self.max_delay = max_delay
        self.session = requests.Session()
        self.visited_urls = set()  # 已访问URL集合，避免重复
        
    def _make_request(self, url: str) -> Optional[str]:
        """
        发送HTTP请求（带伪装和延时）
        :param url: 请求URL
        :return: 响应HTML内容，失败返回None
        """
        try:
            # 随机延时
            delay = get_random_delay() if self.min_delay is None else \
                    (self.min_delay + (self.max_delay or self.min_delay) - self.min_delay) * __import__('random').random()
            time.sleep(delay)
            
            # 发送请求
            headers = get_random_headers()
            response = self.session.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            response.encoding = response.apparent_encoding
            
            return response.text
            
        except requests.exceptions.RequestException as e:
            print(f"[错误] 请求失败: {str(e)}")
            return None
    
    def _parse_article(self, item: BeautifulSoup, base_url: str) -> Optional[Dict[str, str]]:
        """
        解析单篇文章信息
        :param item: BeautifulSoup文章元素
        :param base_url: 基础URL（用于拼接相对链接）
        :return: 文章信息字典，解析失败返回None
        """
        try:
            # 提取标题
            title = ''
            title_tag = item.find(['h1', 'h2', 'h3', 'h4']) or item.find(class_=lambda x: x and ('title' in x.lower() or 'name' in x.lower() or 'headline' in x.lower()))
            if title_tag:
                title = title_tag.get_text(strip=True)
            
            # 提取链接（优先从标题找a标签）
            link = ''
            link_tag = None
            if title_tag:
                link_tag = title_tag.find('a')
            if not link_tag:
                link_tag = item.find('a')
            if link_tag and 'href' in link_tag.attrs:
                link = urljoin(base_url, link_tag['href'])
            
            # 提取作者
            author = ''
            author_tag = item.find(class_=lambda x: x and ('author' in x.lower() or 'writer' in x.lower()))
            if author_tag:
                author = author_tag.get_text(strip=True)
            
            # 提取发布时间
            pub_date = ''
            date_tag = item.find(['time', 'span'], class_=lambda x: x and ('date' in x.lower() or 'time' in x.lower() or 'publish' in x.lower()))
            if date_tag:
                pub_date = date_tag.get_text(strip=True)
                if 'datetime' in date_tag.attrs:
                    pub_date = date_tag['datetime']
            
            # 提取摘要
            summary = ''
            summary_tag = item.find(['p', 'div'], class_=lambda x: x and ('summary' in x.lower() or 'desc' in x.lower() or 'excerpt' in x.lower()))
            if summary_tag:
                summary = summary_tag.get_text(strip=True)
            elif not summary_tag and pub_date and author:
                # 如果找不到摘要标签，尝试找第一个p标签
                p_tags = item.find_all('p')
                for p in p_tags:
                    p_text = p.get_text(strip=True)
                    if p_text and len(p_text) > 10 and p_text not in (author, pub_date):
                        summary = p_text[:200] + ('...' if len(p_text) > 200 else '')
                        break
            
            return {
                'title': title,
                'author': author,
                'pub_date': pub_date,
                'summary': summary,
                'link': link
            }
            
        except Exception as e:
            print(f"[警告] 解析文章失败: {str(e)}")
            return None
    
    def _find_next_page(self, soup: BeautifulSoup, current_url: str) -> Optional[str]:
        """
        查找下一页链接
        :param soup: BeautifulSoup对象
        :param current_url: 当前页面URL
        :return: 下一页URL，没有则返回None
        """
        try:
            # 常见的下一页选择器
            next_selectors = [
                {'name': 'a', 'text': lambda t: t and ('下一页' in t or 'next' in t.lower() or '>' in t)},
                {'name': 'a', 'class_': lambda x: x and ('next' in x.lower() or 'paging-next' in x.lower())},
                {'name': 'link', 'rel': 'next'},
            ]
            
            for selector in next_selectors:
                next_tag = soup.find(**selector)
                if next_tag and 'href' in next_tag.attrs:
                    next_url = urljoin(current_url, next_tag['href'])
                    if next_url not in self.visited_urls:
                        return next_url
            
            return None
            
        except Exception as e:
            print(f"[警告] 查找下一页失败: {str(e)}")
            return None
    
    def crawl_page(self, url: str) -> List[Dict[str, str]]:
        """
        爬取单页文章列表
        :param url: 页面URL
        :return: 文章列表
        """
        articles = []
        
        print(f"[信息] 正在爬取: {url}")
        self.visited_urls.add(url)
        
        html = self._make_request(url)
        if not html:
            return articles
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # 查找文章列表（常见的列表标签）
            article_containers = soup.find_all(['article', 'li']) or \
                                soup.find_all(class_=lambda x: x and ('post' in x.lower() or 'article' in x.lower() or 'item' in x.lower() or 'card' in x.lower()))
            
            if not article_containers:
                # 尝试查找包含多个子元素的div
                list_container = soup.find('div', class_=lambda x: x and ('list' in x.lower() or 'content' in x.lower() or 'container' in x.lower()))
                if list_container:
                    # 获取容器内的直接子元素作为文章项
                    article_containers = list_container.find_all('div', recursive=False)[:15]
            
            if not article_containers:
                # 尝试CSDN特定结构
                article_containers = soup.find_all('div', class_=lambda x: x and ('blog' in x.lower() or 'contentList' in str(x)))
            
            for item in article_containers:
                article = self._parse_article(item, url)
                if article and article['title'] and article['link']:
                    articles.append(article)
            
            print(f"[信息] 本页找到 {len(articles)} 篇文章")
            return articles
            
        except Exception as e:
            print(f"[错误] 页面解析失败: {str(e)}")
            return []
    
    def crawl(self, max_pages: int = 10) -> List[Dict[str, str]]:
        """
        开始爬取（支持分页）
        :param max_pages: 最大爬取页数
        :return: 所有文章列表
        """
        all_articles = []
        current_url = self.base_url
        pages_crawled = 0
        
        while current_url and pages_crawled < max_pages:
            pages_crawled += 1
            print(f"\n[信息] 正在爬取第 {pages_crawled} 页...")
            
            articles = self.crawl_page(current_url)
            all_articles.extend(articles)
            
            # 查找下一页
            html = self._make_request(current_url)
            if html:
                soup = BeautifulSoup(html, 'html.parser')
                current_url = self._find_next_page(soup, current_url)
            else:
                current_url = None
            
            if not current_url:
                print("[信息] 没有更多页面了")
                break
        
        print(f"\n[完成] 共爬取 {pages_crawled} 页，{len(all_articles)} 篇文章")
        return all_articles
