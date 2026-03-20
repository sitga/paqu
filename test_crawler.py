# 测试爬虫功能
from blog_crawler import BlogCrawler, DataSaver
from blog_crawler.config import get_random_headers, get_random_delay

def test_config():
    """测试配置模块"""
    print("测试配置模块...")
    headers = get_random_headers()
    print(f"随机User-Agent: {headers['User-Agent']}")
    delay = get_random_delay()
    print(f"随机延时: {delay:.2f}秒")
    print("✓ 配置模块测试通过\n")

def test_crawler_init():
    """测试爬虫初始化"""
    print("测试爬虫初始化...")
    crawler = BlogCrawler(base_url='https://blog.csdn.net/nav/python')
    print(f"爬虫实例创建成功，目标URL: {crawler.base_url}")
    print("✓ 爬虫初始化测试通过\n")

def test_data_saver():
    """测试数据保存模块"""
    print("测试数据保存模块...")
    test_data = [
        {
            'title': '测试文章1',
            'author': '作者1',
            'pub_date': '2024-01-01',
            'summary': '这是一篇测试文章的摘要内容，用于验证数据保存功能是否正常工作。',
            'link': 'https://example.com/article1'
        },
        {
            'title': '测试文章2',
            'author': '作者2',
            'pub_date': '2024-01-02',
            'summary': '第二篇测试文章，确保多条数据可以正确保存。',
            'link': 'https://example.com/article2'
        }
    ]
    
    # 测试打印
    DataSaver.print_articles(test_data, limit=2)
    
    # 测试保存
    success = DataSaver.save_to_csv(test_data, 'test_output.csv')
    if success:
        print("✓ 数据保存测试通过")
    else:
        print("✗ 数据保存测试失败")
    print()

def main():
    """运行所有测试"""
    print("="*50)
    print("博客爬虫工具测试")
    print("="*50 + "\n")
    
    test_config()
    test_crawler_init()
    test_data_saver()
    
    print("="*50)
    print("所有基础测试完成！")
    print("="*50)
    print("\n提示：使用以下命令进行实际爬取测试：")
    print("python main.py https://blog.csdn.net/nav/python -p 1")
    print("\n注意：实际网络请求测试需要可用的网络连接")

if __name__ == '__main__':
    main()
