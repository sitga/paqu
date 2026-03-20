"""
博客文章爬虫工具 - 主入口

使用方法:
    python main.py <URL> [选项]

示例:
    python main.py https://example.com/blog
    python main.py https://example.com/blog --max-pages 5 --output my_posts
    python main.py https://example.com/blog?page={page} --pagination-mode --max-pages 10
"""

import argparse
import sys
import logging
from typing import Optional

from crawler import BlogCrawler
from storage import DataStorage, DataExporter

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


def create_parser() -> argparse.ArgumentParser:
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        description='博客文章爬虫工具 - 自动爬取博客文章并保存为CSV/JSON',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 基础用法
  python main.py https://example.com/blog
  
  # 限制爬取页数
  python main.py https://example.com/blog --max-pages 5
  
  # 使用分页模式（URL包含页码）
  python main.py "https://example.com/blog?page={page}" --pagination-mode
  
  # 自定义输出文件名
  python main.py https://example.com/blog --output my_blog_posts
  
  # 同时输出CSV和JSON
  python main.py https://example.com/blog --format csv json
  
  # 指定CSS选择器（适配特定网站结构）
  python main.py https://example.com/blog --article-selector ".post-item" --title-selector "h2.title"
        """
    )
    
    # 必需参数
    parser.add_argument(
        'url',
        help='目标博客列表页URL。分页模式下使用{page}作为页码占位符'
    )
    
    # 爬取选项
    parser.add_argument(
        '--max-pages',
        type=int,
        default=10,
        help='最大爬取页数（默认：10）'
    )
    
    parser.add_argument(
        '--pagination-mode',
        action='store_true',
        help='启用分页模式，URL中需包含{page}占位符'
    )
    
    parser.add_argument(
        '--page-param',
        default='page',
        help='分页参数名称（默认：page）'
    )
    
    parser.add_argument(
        '--start-page',
        type=int,
        default=1,
        help='起始页码（默认：1）'
    )
    
    parser.add_argument(
        '--next-page-selector',
        help='下一页链接的CSS选择器（自动识别失败时使用）'
    )
    
    # CSS选择器选项
    parser.add_argument(
        '--article-selector',
        default='article',
        help='文章列表项的CSS选择器（默认：article）'
    )
    
    parser.add_argument(
        '--title-selector',
        default='h1, h2, .title',
        help='标题的CSS选择器（默认：h1, h2, .title）'
    )
    
    parser.add_argument(
        '--time-selector',
        default='time, .date, .post-date',
        help='发布时间的CSS选择器（默认：time, .date, .post-date）'
    )
    
    parser.add_argument(
        '--author-selector',
        default='.author, .post-author',
        help='作者的CSS选择器（默认：.author, .post-author）'
    )
    
    parser.add_argument(
        '--summary-selector',
        default='.summary, .excerpt, p',
        help='摘要的CSS选择器（默认：.summary, .excerpt, p）'
    )
    
    parser.add_argument(
        '--link-selector',
        default='a',
        help='详情页链接的CSS选择器（默认：a）'
    )
    
    # 输出选项
    parser.add_argument(
        '--output',
        default='blog_posts',
        help='输出文件名前缀（默认：blog_posts）'
    )
    
    parser.add_argument(
        '--output-dir',
        default='output',
        help='输出目录（默认：output）'
    )
    
    parser.add_argument(
        '--format',
        nargs='+',
        choices=['csv', 'json'],
        default=['csv'],
        help='输出格式，可指定多个（默认：csv）'
    )
    
    # 爬虫配置
    parser.add_argument(
        '--delay-min',
        type=float,
        default=1.0,
        help='最小请求间隔（秒）（默认：1）'
    )
    
    parser.add_argument(
        '--delay-max',
        type=float,
        default=3.0,
        help='最大请求间隔（秒）（默认：3）'
    )
    
    parser.add_argument(
        '--timeout',
        type=int,
        default=30,
        help='请求超时时间（秒）（默认：30）'
    )
    
    parser.add_argument(
        '--max-retries',
        type=int,
        default=3,
        help='最大重试次数（默认：3）'
    )
    
    return parser


def progress_callback(page: int, total: int) -> None:
    """爬取进度回调函数"""
    logger.info(f"进度：已爬取 {page} 页，共 {total} 篇文章")


def main() -> int:
    """
    主函数
    
    Returns:
        退出码：0表示成功，1表示失败
    """
    parser = create_parser()
    args = parser.parse_args()
    
    # 打印欢迎信息
    print("=" * 60)
    print("博客文章爬虫工具")
    print("=" * 60)
    print(f"目标URL: {args.url}")
    print(f"最大页数: {args.max_pages}")
    print(f"输出格式: {', '.join(args.format)}")
    print("-" * 60)
    
    try:
        # 初始化爬虫
        crawler = BlogCrawler(
            delay_range=(args.delay_min, args.delay_max),
            timeout=args.timeout,
            max_retries=args.max_retries
        )
        
        # 构建选择器字典
        selectors = {
            'article': args.article_selector,
            'title': args.title_selector,
            'time': args.time_selector,
            'author': args.author_selector,
            'summary': args.summary_selector,
            'link': args.link_selector,
        }
        
        # 开始爬取
        if args.pagination_mode:
            logger.info("使用分页模式爬取...")
            articles = crawler.crawl_with_pagination_pattern(
                base_url=args.url,
                selectors=selectors,
                page_param=args.page_param,
                start_page=args.start_page,
                max_pages=args.max_pages,
                progress_callback=progress_callback
            )
        else:
            logger.info("使用自动识别分页模式爬取...")
            articles = crawler.crawl(
                start_url=args.url,
                selectors=selectors,
                max_pages=args.max_pages,
                next_page_selector=args.next_page_selector,
                progress_callback=progress_callback
            )
        
        # 检查爬取结果
        if not articles:
            logger.warning("未爬取到任何文章，请检查URL和选择器配置")
            return 1
            
        print("-" * 60)
        logger.info(f"爬取完成！共获取 {len(articles)} 篇文章")
        
        # 保存数据
        storage = DataStorage(output_dir=args.output_dir)
        saved_files = storage.save_to_multiple_formats(
            articles,
            formats=args.format,
            prefix=args.output
        )
        
        # 输出保存结果
        print("=" * 60)
        print("文件保存成功！")
        print("=" * 60)
        for fmt, filepath in saved_files.items():
            print(f"  [{fmt.upper()}] {filepath}")
        print("=" * 60)
        
        # 显示前3条数据预览
        print("\n数据预览（前3条）：")
        print("-" * 60)
        for i, article in enumerate(articles[:3], 1):
            print(f"\n[{i}] {article.title}")
            print(f"    作者: {article.author}")
            print(f"    时间: {article.publish_time}")
            print(f"    链接: {article.detail_url}")
            print(f"    摘要: {article.summary[:80]}...")
        
        if len(articles) > 3:
            print(f"\n... 还有 {len(articles) - 3} 条数据")
            
        return 0
        
    except KeyboardInterrupt:
        print("\n\n用户中断操作")
        return 130
    except Exception as e:
        logger.error(f"程序执行出错: {str(e)}")
        return 1


def run_simple_crawl(
    url: str,
    max_pages: int = 10,
    output_prefix: str = "blog_posts"
) -> Optional[str]:
    """
    简化版爬取函数，供其他程序调用
    
    Args:
        url: 目标URL
        max_pages: 最大页数
        output_prefix: 输出文件名前缀
        
    Returns:
        保存的CSV文件路径，失败返回None
    """
    try:
        crawler = BlogCrawler()
        storage = DataStorage()
        
        articles = crawler.crawl(url, max_pages=max_pages)
        
        if articles:
            filepath = storage.save_to_csv(articles, prefix=output_prefix)
            return filepath
        return None
        
    except Exception as e:
        logger.error(f"爬取失败: {str(e)}")
        return None


if __name__ == "__main__":
    sys.exit(main())
