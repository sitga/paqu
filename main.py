# 主程序入口
import argparse
from blog_crawler import BlogCrawler, DataSaver, __version__

def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description=f'博客文章爬虫工具 v{__version__}',
        formatter_class=argparse.RawTextHelpFormatter
    )
    
    # 命令行参数
    parser.add_argument('url', help='目标博客列表页URL')
    parser.add_argument('-o', '--output', default='blog_articles.csv', help='输出CSV文件名 (默认: blog_articles.csv)')
    parser.add_argument('-p', '--pages', type=int, default=10, help='最大爬取页数 (默认: 10)')
    parser.add_argument('--min-delay', type=float, help='最小请求延时(秒)')
    parser.add_argument('--max-delay', type=float, help='最大请求延时(秒)')
    parser.add_argument('--preview', type=int, default=5, help='预览显示文章数 (默认: 5)')
    
    args = parser.parse_args()
    
    # 打印欢迎信息
    print('='*60)
    print(f'博客文章爬虫工具 v{__version__}')
    print('='*60)
    
    try:
        # 初始化爬虫
        crawler = BlogCrawler(
            base_url=args.url,
            min_delay=args.min_delay,
            max_delay=args.max_delay
        )
        
        # 开始爬取
        articles = crawler.crawl(max_pages=args.pages)
        
        if articles:
            # 预览结果
            DataSaver.print_articles(articles, limit=args.preview)
            
            # 保存到CSV
            DataSaver.save_to_csv(articles, args.output)
        else:
            print("[结果] 未爬取到任何文章")
    
    except KeyboardInterrupt:
        print("\n[信息] 用户中断爬取")
    except Exception as e:
        print(f"[错误] 程序异常: {str(e)}")

if __name__ == '__main__':
    main()
