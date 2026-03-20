"""
博客文章爬虫核心模块
提供网页抓取、解析、分页处理等功能
"""

import time
import random
import logging
from typing import List, Dict, Optional, Callable
from urllib.parse import urljoin, urlparse
from dataclasses import dataclass

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class BlogPost:
    """博客文章数据类"""
    title: str
    publish_time: str
    author: str
    summary: str
    detail_url: str


class BlogCrawler:
    """
    博客文章爬虫类
    
    功能：
    - 自动爬取文章标题、发布时间、作者、摘要、详情页链接
    - 支持分页爬取
    - 请求头伪装和延时防封
    - 完善的异常处理
    """
    
    # 默认请求头，模拟浏览器访问
    DEFAULT_HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    }
    
    def __init__(
        self,
        delay_range: tuple = (1, 3),
        timeout: int = 30,
        max_retries: int = 3,
        headers: Optional[Dict[str, str]] = None
    ):
        """
        初始化爬虫
        
        Args:
            delay_range: 请求间隔延时范围（秒），默认1-3秒随机
            timeout: 请求超时时间（秒）
            max_retries: 最大重试次数
            headers: 自定义请求头
        """
        self.delay_range = delay_range
        self.timeout = timeout
        self.session = requests.Session()
        
        # 设置重试策略
        retry_strategy = Retry(
            total=max_retries,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        
        # 设置请求头
        self.session.headers.update(headers or self.DEFAULT_HEADERS)
        
        self.crawled_urls = set()  # 已爬取的URL集合，用于去重
        
    def _random_delay(self) -> None:
        """随机延时，防止请求过快被封"""
        delay = random.uniform(self.delay_range[0], self.delay_range[1])
        time.sleep(delay)
        
    def _fetch_page(self, url: str) -> Optional[BeautifulSoup]:
        """
        获取并解析网页
        
        Args:
            url: 目标网页URL
            
        Returns:
            BeautifulSoup对象或None（失败时）
        """
        try:
            logger.info(f"正在爬取: {url}")
            self._random_delay()
            
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            response.encoding = response.apparent_encoding
            
            return BeautifulSoup(response.text, 'lxml')
            
        except requests.exceptions.Timeout:
            logger.error(f"请求超时: {url}")
        except requests.exceptions.ConnectionError:
            logger.error(f"网络连接错误: {url}")
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP错误 {e.response.status_code}: {url}")
        except requests.exceptions.RequestException as e:
            logger.error(f"请求异常: {url}, 错误: {str(e)}")
        except Exception as e:
            logger.error(f"未知错误: {url}, 错误: {str(e)}")
            
        return None
        
    def _extract_articles(
        self,
        soup: BeautifulSoup,
        selectors: Dict[str, str],
        base_url: str
    ) -> List[BlogPost]:
        """
        从页面中提取文章信息
        
        Args:
            soup: BeautifulSoup对象
            selectors: CSS选择器字典
            base_url: 基础URL，用于拼接相对链接
            
        Returns:
            BlogPost列表
        """
        articles = []
        
        try:
            # 获取文章列表容器
            article_elements = soup.select(selectors.get('article', 'article'))
            
            # 如果没有找到，尝试常见的文章容器选择器
            if not article_elements:
                for selector in ['.post', '.article', '.entry', '.blog-item', '.post-item']:
                    article_elements = soup.select(selector)
                    if article_elements:
                        break
            
            logger.info(f"找到 {len(article_elements)} 篇文章")
            
            for element in article_elements:
                try:
                    # 提取标题
                    title_elem = (
                        element.select_one(selectors.get('title', 'h1, h2, .title, .post-title'))
                        or element.find('a')
                    )
                    title = title_elem.get_text(strip=True) if title_elem else "未知标题"
                    
                    # 提取发布时间
                    time_elem = element.select_one(
                        selectors.get('time', 'time, .date, .post-date, .published, .entry-date')
                    )
                    publish_time = time_elem.get_text(strip=True) if time_elem else "未知时间"
                    
                    # 提取作者
                    author_elem = element.select_one(
                        selectors.get('author', '.author, .post-author, .byline, .user')
                    )
                    author = author_elem.get_text(strip=True) if author_elem else "未知作者"
                    
                    # 提取摘要
                    summary_elem = element.select_one(
                        selectors.get('summary', '.summary, .excerpt, .post-excerpt, .description, p')
                    )
                    summary = summary_elem.get_text(strip=True) if summary_elem else ""
                    
                    # 提取详情页链接
                    link_elem = element.select_one(selectors.get('link', 'a'))
                    detail_url = ""
                    if link_elem and link_elem.get('href'):
                        detail_url = urljoin(base_url, link_elem['href'])
                    
                    # 创建文章对象
                    article = BlogPost(
                        title=title,
                        publish_time=publish_time,
                        author=author,
                        summary=summary[:200] + "..." if len(summary) > 200 else summary,
                        detail_url=detail_url
                    )
                    articles.append(article)
                    
                except Exception as e:
                    logger.warning(f"解析单篇文章时出错: {str(e)}")
                    continue
                    
        except Exception as e:
            logger.error(f"提取文章列表时出错: {str(e)}")
            
        return articles
        
    def _find_next_page(
        self,
        soup: BeautifulSoup,
        current_url: str,
        next_page_selector: Optional[str] = None
    ) -> Optional[str]:
        """
        查找下一页链接
        
        Args:
            soup: BeautifulSoup对象
            current_url: 当前页面URL
            next_page_selector: 下一页链接的选择器
            
        Returns:
            下一页URL或None
        """
        try:
            # 使用自定义选择器或常见选择器
            selectors = [next_page_selector] if next_page_selector else [
                'a.next',
                '.pagination .next a',
                '.pagination a[rel="next"]',
                'a[rel="next"]',
                '.page-numbers.next',
                'a:contains("下一页")',
                'a:contains("Next")',
            ]
            
            for selector in selectors:
                if not selector:
                    continue
                next_link = soup.select_one(selector)
                if next_link and next_link.get('href'):
                    next_url = urljoin(current_url, next_link['href'])
                    # 避免重复爬取
                    if next_url not in self.crawled_urls:
                        return next_url
                        
            # 尝试通过页码数字查找
            pagination = soup.select_one('.pagination, .page-numbers, .pager')
            if pagination:
                current_page = pagination.select_one('.current, .active')
                if current_page:
                    # 查找下一个页码链接
                    all_links = pagination.find_all('a')
                    for i, link in enumerate(all_links):
                        if link.get('href') and current_page.get_text(strip=True) in link.get_text(strip=True):
                            if i + 1 < len(all_links):
                                next_url = urljoin(current_url, all_links[i + 1]['href'])
                                if next_url not in self.crawled_urls:
                                    return next_url
                                    
        except Exception as e:
            logger.warning(f"查找下一页时出错: {str(e)}")
            
        return None
        
    def crawl(
        self,
        start_url: str,
        selectors: Optional[Dict[str, str]] = None,
        max_pages: int = 10,
        next_page_selector: Optional[str] = None,
        progress_callback: Optional[Callable[[int, int], None]] = None
    ) -> List[BlogPost]:
        """
        开始爬取博客文章
        
        Args:
            start_url: 起始URL
            selectors: CSS选择器字典，可选键：article, title, time, author, summary, link
            max_pages: 最大爬取页数
            next_page_selector: 下一页链接的CSS选择器
            progress_callback: 进度回调函数，参数为(当前页数, 已爬取文章数)
            
        Returns:
            BlogPost列表
        """
        selectors = selectors or {}
        all_articles = []
        current_url = start_url
        page_count = 0
        
        logger.info(f"开始爬取，起始URL: {start_url}")
        
        while current_url and page_count < max_pages:
            # 检查是否已爬取过
            if current_url in self.crawled_urls:
                logger.info(f"跳过已爬取的URL: {current_url}")
                break
                
            self.crawled_urls.add(current_url)
            page_count += 1
            
            # 获取页面
            soup = self._fetch_page(current_url)
            if not soup:
                logger.error(f"无法获取页面: {current_url}，停止爬取")
                break
                
            # 提取文章
            articles = self._extract_articles(soup, selectors, current_url)
            all_articles.extend(articles)
            
            logger.info(f"第 {page_count} 页爬取完成，获取 {len(articles)} 篇文章")
            
            # 调用进度回调
            if progress_callback:
                progress_callback(page_count, len(all_articles))
            
            # 查找下一页
            next_url = self._find_next_page(soup, current_url, next_page_selector)
            if next_url:
                logger.info(f"发现下一页: {next_url}")
                current_url = next_url
            else:
                logger.info("未找到下一页，爬取结束")
                break
                
        logger.info(f"爬取完成！共爬取 {page_count} 页，{len(all_articles)} 篇文章")
        return all_articles
        
    def crawl_with_pagination_pattern(
        self,
        base_url: str,
        selectors: Optional[Dict[str, str]] = None,
        page_param: str = "page",
        start_page: int = 1,
        max_pages: int = 10,
        progress_callback: Optional[Callable[[int, int], None]] = None
    ) -> List[BlogPost]:
        """
        使用分页模式爬取（适用于URL包含页码参数的博客）
        
        Args:
            base_url: 基础URL，应包含{page}占位符或不包含页码参数
            selectors: CSS选择器字典
            page_param: 页码参数名
            start_page: 起始页码
            max_pages: 最大爬取页数
            progress_callback: 进度回调函数
            
        Returns:
            BlogPost列表
        """
        selectors = selectors or {}
        all_articles = []
        
        for page_num in range(start_page, start_page + max_pages):
            # 构建URL
            if "{page}" in base_url:
                current_url = base_url.format(page=page_num)
            else:
                separator = "&" if "?" in base_url else "?"
                current_url = f"{base_url}{separator}{page_param}={page_num}"
            
            # 检查是否已爬取
            if current_url in self.crawled_urls:
                continue
                
            self.crawled_urls.add(current_url)
            
            # 获取页面
            soup = self._fetch_page(current_url)
            if not soup:
                logger.error(f"无法获取页面: {current_url}")
                continue
                
            # 提取文章
            articles = self._extract_articles(soup, selectors, current_url)
            
            # 如果没有找到文章，可能已到最后一页
            if not articles:
                logger.info(f"第 {page_num} 页无文章，停止爬取")
                break
                
            all_articles.extend(articles)
            
            logger.info(f"第 {page_num} 页爬取完成，获取 {len(articles)} 篇文章")
            
            # 调用进度回调
            if progress_callback:
                progress_callback(page_num - start_page + 1, len(all_articles))
                
        logger.info(f"爬取完成！共 {len(all_articles)} 篇文章")
        return all_articles
