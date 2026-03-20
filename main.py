"""
博客文章爬虫工具 - 主程序入口
提供命令行交互界面
"""

import argparse
import sys
from typing import Optional

from crawler import BlogCrawler
from saver import DataSaver


def parse_arguments() -> argparse.Namespace:
    """
    解析命令行参数
    
    Returns:
        解析后的参数对象
    """
    parser = argparse.ArgumentParser(
        description='博客文章爬虫工具 - 自动爬取博客文章并保存为CSV',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
使用示例:
  python main.py https://example.com/blog
  python main.py https://example.com/blog --pages 10
  python main.py https://example.com/blog --output my_articles.csv
  python main.py https://example.com/blog --delay 2.0 5.0
        '''
    )
    
    parser.add_argument(
        'url',
        nargs='?',
        help='博客列表页URL'
    )
    
    parser.add_argument(
        '-p', '--pages',
        type=int,
        default=5,
        help='最大爬取页数 (默认: 5)'
    )
    
    parser.add_argument(
        '-o', '--output',
        type=str,
        default=None,
        help='输出CSV文件名 (默认: 自动生成)'
    )
    
    parser.add_argument(
        '-d', '--output-dir',
        type=str,
        default='output',
        help='输出目录 (默认: output)'
    )
    
    parser.add_argument(
        '--delay',
        type=float,
        nargs=2,
        default=[1.0, 3.0],
        metavar=('MIN', 'MAX'),
        help='请求延时范围(秒) (默认: 1.0 3.0)'
    )
    
    parser.add_argument(
        '--timeout',
        type=int,
        default=30,
        help='请求超时时间(秒) (默认: 30)'
    )
    
    parser.add_argument(
        '--json',
        action='store_true',
        help='同时保存为JSON格式'
    )
    
    parser.add_argument(
        '-q', '--quiet',
        action='store_true',
        help='安静模式，减少输出'
    )
    
    return parser.parse_args()


def interactive_mode() -> tuple[str, int, str]:
    """
    交互式输入模式
    
    Returns:
        (URL, 最大页数, 输出文件名)
    """
    print("\n" + "=" * 50)
    print("博客文章爬虫工具")
    print("=" * 50)
    
    while True:
        url = input("\n请输入博客列表页URL: ").strip()
        if url:
            if url.startswith('http://') or url.startswith('https://'):
                break
            print("错误: URL必须以 http:// 或 https:// 开头")
        else:
            print("错误: URL不能为空")
    
    while True:
        pages_input = input("请输入最大爬取页数 (默认5): ").strip()
        if not pages_input:
            pages = 5
            break
        try:
            pages = int(pages_input)
            if pages > 0:
                break
            print("错误: 页数必须大于0")
        except ValueError:
            print("错误: 请输入有效的数字")
    
    output_name = input("请输入输出文件名 (直接回车自动生成): ").strip()
    
    return url, pages, output_name


def main() -> int:
    """
    主函数
    
    Returns:
        退出码 (0成功, 1失败)
    """
    args = parse_arguments()
    
    if args.url:
        url = args.url
        max_pages = args.pages
        output_name = args.output
    else:
        url, max_pages, output_name = interactive_mode()
    
    print("\n" + "=" * 50)
    print("开始爬取")
    print("=" * 50)
    print(f"目标URL: {url}")
    print(f"最大页数: {max_pages}")
    print(f"延时范围: {args.delay[0]}-{args.delay[1]}秒")
    print("=" * 50 + "\n")
    
    try:
        with BlogCrawler(
            min_delay=args.delay[0],
            max_delay=args.delay[1],
            timeout=args.timeout
        ) as crawler:
            articles = crawler.crawl(
                start_url=url,
                max_pages=max_pages,
                verbose=not args.quiet
            )
        
        if not articles:
            print("\n未获取到任何文章，请检查URL是否正确")
            print("提示: 某些网站可能有反爬虫机制或需要特殊的选择器配置")
            return 1
        
        saver = DataSaver(output_dir=args.output_dir)
        
        csv_path = saver.save_to_csv(articles, filename=output_name)
        
        if args.json:
            json_filename = output_name.replace('.csv', '.json') if output_name else None
            saver.save_to_json(articles, filename=json_filename)
        
        saver.print_summary(articles)
        
        if csv_path:
            print(f"\n结果已保存到: {csv_path}")
            return 0
        else:
            print("\n保存失败")
            return 1
            
    except KeyboardInterrupt:
        print("\n\n用户中断操作")
        return 1
    except Exception as e:
        print(f"\n发生错误: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
