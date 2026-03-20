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
        {'container': '.news_item, .post_item, .article_item', 'title': 'h1, h2, .news_title, .post_title',
         'time': '.time, .date, .post_date', 'author': '.author, .news_meta a',
         'summary': '.news_summary, .post_summary', 'link': 'a'},
        {'container': '.item, .entry, .list-item', 'title': 'h1, h2, h3, .title, a',
         'time': 'time, .time, .date', 'author': '.author, .name',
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

    NAV_KEYWORDS = [
        '登录', '注册', '首页', '关于', '联系', '帮助', '客服',
        'login', 'register', 'signin', 'signup', 'home', 'about', 'contact', 'help',
        '更多', '菜单', 'menu', 'search', '搜索', 'QQ', '微信', '微博',
        'javascript', 'mailto:', 'tel:', '#', 'javascript:void',
        '订阅', '投稿', '广告', '合作', '版权', '备案',
        '返回', 'top', 'bottom', 'back', 'next', 'prev',
        'app', '下载', 'download', 'APP', '软件',
        '条款', '协议', 'policy', 'terms', 'privacy',
        'feedback', '友链', '友链', '收藏', 'favor',
        '会员', '周边', '新闻', '博问', '闪存', '班级', '赞助商',
        '发现', '分类', '精华', '候选', '关注', '我评', '我赞', '足迹', '反馈',
    ]
    
    ARTICLE_URL_PATTERNS = [
        '/article/', '/post/', '/p/', '/blog/', '/news/',
        '/topic/', '/question/', '/tech/', '/coding/', '/code/',
        '/news/', '/info/', '/detail/',
    ]

    def _is_valid_article_link(self, href: str, text: str, base_url: str) -> bool:
        """
        判断链接是否为文章链接
        
        Args:
            href: 链接href属性
            text: 链接文本
            base_url: 基础URL
            
        Returns:
            是否为有效文章链接
        """
        href_lower = href.lower()
        text_lower = text.lower().strip()
        
        if not href or href.startswith('#') or 'javascript' in href_lower or href.startswith('mailto:') or href.startswith('tel:'):
            return False
        
        for keyword in self.NAV_KEYWORDS:
            if keyword.lower() in text_lower:
                return False
        
        if any(pattern in href_lower for pattern in self.ARTICLE_URL_PATTERNS):
            return True
        
        if len(text) >= 8 and len(text) <= 150:
            if any(c.isdigit() for c in text) or any(ord(c) > 127 for c in text):
                return True
        
        return False

    def _extract_meta_info(self, container: BeautifulSoup) -> tuple[str, str]:
        """
        从容器中提取元信息（时间、作者）
        
        Args:
            container: BeautifulSoup容器元素
            
        Returns:
            (发布时间, 作者)
        """
        publish_time = ""
        author = ""
        
        time_elem = container.find('time')
        if not time_elem:
            time_elem = container.find(['span', 'p', 'div'], class_=lambda x: x and any(
                k in str(x).lower() for k in ['time', 'date', 'pub', 'create']
            ))
        if time_elem:
            publish_time = time_elem.get('datetime', '') or time_elem.get_text(strip=True)
        
        author_elem = container.find(['a', 'span'], class_=lambda x: x and 'author' in str(x).lower())
        if not author_elem:
            author_elem = container.find(['a', 'span'], attrs={'rel': 'author'})
        if author_elem:
            author = author_elem.get_text(strip=True)
        
        return publish_time, author

    def _extract_summary(self, container: BeautifulSoup, exclude_text: str) -> str:
        """
        从容器中提取摘要
        
        Args:
            container: BeautifulSoup容器元素
            exclude_text: 需要排除的文本
            
        Returns:
            摘要文本
        """
        summary = ""
        
        summary_elem = container.find(['p', 'div'], class_=lambda x: x and any(
            k in str(x).lower() for k in ['summary', 'excerpt', 'desc', 'intro', 'content']
        ))
        if summary_elem:
            summary = summary_elem.get_text(strip=True)
        
        if not summary:
            for p in container.find_all('p'):
                p_text = p.get_text(strip=True)
                if len(p_text) > 20 and p_text != exclude_text and len(p_text) < 300:
                    summary = p_text
                    break
        
        if len(summary) > 200:
            summary = summary[:200] + "..."
        
        return summary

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
        seen_urls = set()
        
        link_containers = soup.find_all(['div', 'li', 'article', 'section'], class_=lambda x: x and any(
            k in str(x).lower() for k in ['post', 'article', 'item', 'entry', 'card', 'list', 'news', 'topic']
        ))
        
        if not link_containers:
            link_containers = soup.find_all(['div', 'li', 'article'], attrs={'class': True})
        
        for container in link_containers:
            links = container.find_all('a', href=True)
            
            for link in links:
                href = link.get('href', '')
                text = link.get_text(strip=True)
                
                if not text or len(text) < 5:
                    continue
                
                full_url = urljoin(base_url, href)
                
                if full_url in seen_urls:
                    continue
                
                if not self._is_valid_article_link(href, text, base_url):
                    continue
                
                seen_urls.add(full_url)
                
                publish_time, author = self._extract_meta_info(container)
                summary = self._extract_summary(container, text)
                
                if text and len(text) >= 8:
                    articles.append(ArticleInfo(
                        title=text,
                        publish_time=publish_time,
                        author=author,
                        summary=summary,
                        detail_url=full_url,
                        crawl_time=time.strftime("%Y-%m-%d %H:%M:%S")
                    ))
        
        articles = self._deduplicate_articles(articles)
        
        return articles[:50]

    def _deduplicate_articles(self, articles: List[ArticleInfo]) -> List[ArticleInfo]:
        """
        对文章列表去重
        
        Args:
            articles: 文章列表
            
        Returns:
            去重后的文章列表
        """
        seen = set()
        unique_articles = []
        
        for article in articles:
            key = (article.title.lower().strip(), article.detail_url)
            if key not in seen:
                seen.add(key)
                unique_articles.append(article)
        
        return unique_articles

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
