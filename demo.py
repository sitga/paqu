# 爬虫功能演示脚本
import sys
from blog_crawler import BlogCrawler, DataSaver

def demo_mode():
    """演示模式 - 使用模拟数据展示功能"""
    print("\n" + "="*60)
    print("📢 演示模式 - 展示爬虫功能（使用模拟数据）")
    print("="*60)
    
    # 模拟数据
    demo_articles = [
        {
            'title': 'Python入门教程：从零开始学习Python编程',
            'author': '技术达人',
            'pub_date': '2024-01-15',
            'summary': '本文将带你从零开始学习Python编程，包括环境搭建、基础语法、数据类型、控制流等核心知识点。适合初学者快速入门。',
            'link': 'https://example.com/article/python-intro'
        },
        {
            'title': 'BeautifulSoup4实战：高效解析HTML页面',
            'author': '爬虫小能手',
            'pub_date': '2024-01-14',
            'summary': '详细介绍如何使用BeautifulSoup4库进行HTML解析，包括标签查找、属性提取、CSS选择器等高级用法。',
            'link': 'https://example.com/article/beautifulsoup-tutorial'
        },
        {
            'title': 'Requests库深度解析：Python网络请求利器',
            'author': 'Python大师',
            'pub_date': '2024-01-13',
            'summary': '深入探讨Requests库的使用方法，包括GET/POST请求、会话管理、代理设置、异常处理等内容。',
            'link': 'https://example.com/article/requests-guide'
        },
        {
            'title': 'CSV文件操作大全：Python数据持久化',
            'author': '数据工匠',
            'pub_date': '2024-01-12',
            'summary': '全面介绍Python中CSV文件的读写操作，包括csv模块、pandas库的使用，以及常见问题解决方案。',
            'link': 'https://example.com/article/csv-handling'
        },
        {
            'title': '反爬虫策略与应对方案：爬虫工程师必备',
            'author': '安全专家',
            'pub_date': '2024-01-11',
            'summary': '分析常见的反爬虫机制，如User-Agent检测、IP封禁、验证码等，并提供相应的解决方案。',
            'link': 'https://example.com/article/anti-crawler'
        }
    ]
    
    print("\n📊 数据预览：")
    DataSaver.print_articles(demo_articles, limit=5)
    
    print("\n💾 保存数据到CSV...")
    DataSaver.save_to_csv(demo_articles, 'demo_articles.csv')
    
    print("\n✅ 演示完成！")
    print("\n📝 使用说明：")
    print("   1. 实际使用时，请替换为真实的博客列表URL")
    print("   2. 示例：python main.py https://blog.example.com/page/1")
    print("   3. 支持的参数：-o 输出文件名, -p 最大页数, --min-delay 最小延时")

def test_real_website():
    """测试实际网站爬取"""
    print("\n" + "="*60)
    print("🌐 实时爬取测试（需要网络连接）")
    print("="*60)
    
    # 尝试几个不同类型的博客网站
    test_urls = [
        'https://www.cnblogs.com/',
        'https://blog.csdn.net/',
        'https://segmentfault.com/blogs',
    ]
    
    for url in test_urls:
        print(f"\n🔍 测试: {url}")
        try:
            crawler = BlogCrawler(base_url=url)
            crawler.min_delay = 0.5  # 测试时缩短延时
            crawler.max_delay = 1.0
            articles = crawler.crawl_page(url)
            if articles:
                print(f"✅ 成功获取 {len(articles)} 篇文章")
                DataSaver.print_articles(articles, limit=2)
                return articles
            else:
                print(f"⚠️ 未能获取文章，尝试下一个网站...")
        except Exception as e:
            print(f"❌ 出错: {str(e)[:50]}...")
    
    return None

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--demo':
        demo_mode()
    else:
        print("博客爬虫工具演示")
        print("-" * 30)
        print("运行模式：")
        print("  python demo.py --demo   # 演示模式（模拟数据）")
        print("  python demo.py          # 实时爬取测试")
        print("-" * 30)
        
        choice = input("\n请选择运行模式 (1=演示, 2=实时测试): ")
        
        if choice == '1':
            demo_mode()
        elif choice == '2':
            articles = test_real_website()
            if articles:
                DataSaver.save_to_csv(articles, 'real_articles.csv')
        else:
            print("无效选择，运行演示模式")
            demo_mode()
