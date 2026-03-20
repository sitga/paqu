"""
博客文章爬虫核心模块
负责网页请求、解析和文章信息提取
"""

import time
import random
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, asdict
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


@dataclass
class ArticleInfo:
    """
    文章信息数据类
    
    Attributes:
        title: 文章标题
        publish_time: 发布时间
        author: 作者
        summary: 文章摘要
        detail_url: 详情页链接
        crawl_time: 爬取时间
    """
    title: str
    publish_time: str
    author: str
    summary: str
    detail_url: str
    crawl_time: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return asdict(self)


class BlogCrawler:
    """
    博客文章爬虫类
    
    负责爬取博客列表页的文章信息，支持分页爬取
    """
    
    DEFAULT_HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    }
    
    COMMON_ARTICLE_SELECTORS = [
        {'container': 'article', 'title': 'h1, h2, h3, .title, .post-title', 
         'time': 'time, .time, .date, .post-date', 'author': '.author, .post-author',
         'summary': '.summary, .excerpt, .post-excerpt, p', 'link': 'a'},
        {'container': '.post, .article, .blog-post', 'title': 'h1, h2, h3, .title',
         'time': 'time, .time, .date', 'author': '.author',
         'summary': '.summary, .excerpt, p', 'link': 'a'},
        {'container': 'li', 'title': 'h1, h2, h3, h4, a, .title',
         'time': 'time, .time, .date', 'author': '.author',
         'summary': '.summary, .excerpt, p', 'link': 'a'},
    ]
    
    NEXT_PAGE_SELECTORS = [
        'a.next', 'a.next-page', '.next a', '.pagination .next a',
        'a[rel="next"]', '.pager .next a', '.page-nav .next a',
        'a:contains("下一页")', 'a:contains("Next")', '.pagination a:last-child'
    ]

    def __init__(
        self,
        headers: Optional[Dict[str, str]] = None,
        min_delay: float = 1.0,
        max_delay: float = 3.0,
        timeout: int = 30,
        max_retries: int = 3
    ):
        """
        初始化爬虫
        
        Args:
            headers: 自定义请求头，会与默认请求头合并
            min_delay: 最小延时（秒）
            max_delay: 最大延时（秒）
            timeout: 请求超时时间（秒）
            max_retries: 最大重试次数
        """
        self.headers = {**self.DEFAULT_HEADERS, **(headers or {})}
        self.min_delay = min_delay
        self.max_delay = max_delay
        self.timeout = timeout
        self.max_retries = max_retries
        self.session = requests.Session()
        self.session.headers.update(self.headers)

    def _random_delay(self) -> None:
        """随机延时，防止被封"""
        delay = random.uniform(self.min_delay, self.max_delay)
        time.sleep(delay)

    def _make_request(self, url: str) -> Optional[requests.Response]:
        """
        发送HTTP请求
        
        Args:
            url: 目标URL
            
        Returns:
            响应对象，失败返回None
        """
        for attempt in range(self.max_retries):
            try:
                response = self.session.get(url, timeout=self.timeout)
                response.raise_for_status()
                response.encoding = response.apparent_encoding or 'utf-8'
                return response
            except requests.exceptions.RequestException as e:
                print(f"请求失败 (尝试 {attempt + 1}/{self.max_retries}): {e}")
                if attempt < self.max_retries - 1:
                    self._random_delay()
        return None

    def _parse_article_from_container(
        self, 
        container: BeautifulSoup, 
        base_url: str,
        selectors: Dict[str, str]
    ) -> Optional[ArticleInfo]:
        """
        从容器元素解析文章信息
        
        Args:
            container: BeautifulSoup容器元素
            base_url: 基础URL，用于拼接相对链接
            selectors: 选择器配置
            
        Returns:
            文章信息对象，解析失败返回None
        """
        try:
            title_elem = container.select_one(selectors.get('title', 'h2'))
            title = title_elem.get_text(strip=True) if title_elem else ""
            
            if not title:
                return None
            
            time_elem = container.select_one(selectors.get('time', 'time'))
            publish_time = time_elem.get_text(strip=True) if time_elem else ""
            if not publish_time and time_elem:
                publish_time = time_elem.get('datetime', '')
            
            author_elem = container.select_one(selectors.get('author', '.author'))
            author = author_elem.get_text(strip=True) if author_elem else ""
            
            summary_elem = container.select_one(selectors.get('summary', '.summary'))
            summary = summary_elem.get_text(strip=True) if summary_elem else ""
            if len(summary) > 200:
                summary = summary[:200] + "..."
            
            link_elem = container.select_one(selectors.get('link', 'a'))
            detail_url = ""
            if link_elem and link_elem.has_attr('href'):
                detail_url = urljoin(base_url, link_elem['href'])
            
            return ArticleInfo(
                title=title,
                publish_time=publish_time,
                author=author,
                summary=summary,
                detail_url=detail_url,
                crawl_time=time.strftime("%Y-%m-%d %H:%M:%S")
            )
        except Exception as e:
            print(f"解析文章容器失败: {e}")
            return None

    def _find_next_page_url(self, soup: BeautifulSoup, base_url: str) -> Optional[str]:
        """
        查找下一页链接
        
        Args:
            soup: BeautifulSoup对象
            base_url: 基础URL
            
        Returns:
            下一页URL，未找到返回None
        """
        for selector in self.NEXT_PAGE_SELECTORS:
            try:
                next_elem = soup.select_one(selector)
                if next_elem and next_elem.has_attr('href'):
                    href = next_elem['href']
                    if href and href != '#' and href != 'javascript:void(0)':
                        return urljoin(base_url, href)
            except Exception:
                continue
        
        all_links = soup.find_all('a', href=True)
        for link in all_links:
            text = link.get_text(strip=True).lower()
            href = link['href']
            if any(keyword in text for keyword in ['下一页', 'next', '>', '»', '›']):
                if href and href != '#' and not href.startswith('javascript'):
                    return urljoin(base_url, href)
        
        return None

    def _try_extract_articles(
        self, 
        soup: BeautifulSoup, 
        base_url: str
    ) -> List[ArticleInfo]:
        """
        尝试使用多种选择器策略提取文章
        
        Args:
            soup: BeautifulSoup对象
            base_url: 基础URL
            
        Returns:
            文章信息列表
        """
        articles = []
        
        for selector_config in self.COMMON_ARTICLE_SELECTORS:
            container_selector = selector_config['container']
            containers = soup.select(container_selector)
            
            if not containers:
                continue
            
            for container in containers:
                article = self._parse_article_from_container(
                    container, base_url, selector_config
                )
                if article and article.title:
                    articles.append(article)
            
            if articles:
                print(f"使用选择器 '{container_selector}' 成功提取 {len(articles)} 篇文章")
                break
        
        if not articles:
            print("尝试使用通用解析策略...")
            articles = self._generic_parse(soup, base_url)
        
        return articles

    def _generic_parse(self, soup: BeautifulSoup, base_url: str) -> List[ArticleInfo]:
        """
        通用解析策略，当预设选择器都失败时使用
        
        Args:
            soup: BeautifulSoup对象
            base_url: 基础URL
            
        Returns:
            文章信息列表
        """
        articles = []
        
        links = soup.find_all('a', href=True)
        seen_urls = set()
        
        for link in links:
            href = link['href']
            full_url = urljoin(base_url, href)
            
            if full_url in seen_urls:
                continue
            seen_urls.add(full_url)
            
            text = link.get_text(strip=True)
            if len(text) < 5 or len(text) > 200:
                continue
            
            parent = link.find_parent(['div', 'li', 'article', 'section'])
            summary = ""
            author = ""
            publish_time = ""
            
            if parent:
                time_elem = parent.find(['time', 'span', 'p'], class_=lambda x: x and any(
                    k in str(x).lower() for k in ['time', 'date', 'pub']
                ))
                if time_elem:
                    publish_time = time_elem.get_text(strip=True)
                
                author_elem = parent.find(['span', 'a', 'p'], class_=lambda x: x and 'author' in str(x).lower())
                if author_elem:
                    author = author_elem.get_text(strip=True)
                
                for p in parent.find_all('p'):
                    p_text = p.get_text(strip=True)
                    if len(p_text) > 30 and p_text != text:
                        summary = p_text[:200] + "..." if len(p_text) > 200 else p_text
                        break
            
            if text:
                articles.append(ArticleInfo(
                    title=text,
                    publish_time=publish_time,
                    author=author,
                    summary=summary,
                    detail_url=full_url,
                    crawl_time=time.strftime("%Y-%m-%d %H:%M:%S")
                ))
        
        return articles[:50]

    def crawl_page(self, url: str) -> tuple[List[ArticleInfo], Optional[str]]:
        """
        爬取单个页面
        
        Args:
            url: 目标页面URL
            
        Returns:
            (文章列表, 下一页URL)
        """
        print(f"正在爬取: {url}")
        
        response = self._make_request(url)
        if not response:
            print(f"无法获取页面内容: {url}")
            return [], None
        
        try:
            soup = BeautifulSoup(response.text, 'html.parser')
        except Exception as e:
            print(f"解析页面失败: {e}")
            return [], None
        
        articles = self._try_extract_articles(soup, url)
        next_page = self._find_next_page_url(soup, url)
        
        return articles, next_page

    def crawl(
        self, 
        start_url: str, 
        max_pages: int = 5,
        verbose: bool = True
    ) -> List[ArticleInfo]:
        """
        爬取博客文章（支持分页）
        
        Args:
            start_url: 起始URL
            max_pages: 最大爬取页数
            verbose: 是否输出详细信息
            
        Returns:
            所有文章信息列表
        """
        all_articles = []
        current_url = start_url
        pages_crawled = 0
        
        while current_url and pages_crawled < max_pages:
            if pages_crawled > 0:
                self._random_delay()
            
            articles, next_url = self.crawl_page(current_url)
            
            if articles:
                all_articles.extend(articles)
                if verbose:
                    print(f"第 {pages_crawled + 1} 页: 获取 {len(articles)} 篇文章")
            else:
                if verbose:
                    print(f"第 {pages_crawled + 1} 页: 未获取到文章")
            
            pages_crawled += 1
            current_url = next_url
            
            if next_url and verbose:
                print(f"发现下一页: {next_url}")
        
        if verbose:
            print(f"\n爬取完成! 共 {pages_crawled} 页, {len(all_articles)} 篇文章")
        
        return all_articles

    def close(self) -> None:
        """关闭会话"""
        self.session.close()

    def __enter__(self) -> 'BlogCrawler':
        """上下文管理器入口"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """上下文管理器出口"""
        self.close()
