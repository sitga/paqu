# 博客文章爬虫工具

基于 Python + BeautifulSoup4 + requests 开发的博客文章爬虫工具，支持自动分页爬取并保存为 CSV 文件。

## 功能特性

- 自动爬取文章标题、发布时间、作者、摘要、详情页链接
- 支持分页爬取（自动识别下一页链接）
- 结果保存为 CSV 文件（兼容 Excel 打开）
- 请求头伪装、随机延时防封
- 完善的异常处理
- 模块化设计，易于扩展

## 项目结构

```
paqu/
├── crawler.py    # 爬虫核心模块
├── saver.py      # 数据保存模块
├── main.py       # 主程序入口
├── README.md     # 使用说明
└── output/       # 输出目录（自动创建）
```

## 安装依赖

```bash
pip install requests beautifulsoup4
```

## 使用方法

### 方式一：命令行参数模式

```bash
# 基本用法
python main.py https://example.com/blog

# 指定爬取页数
python main.py https://example.com/blog --pages 10

# 指定输出文件名
python main.py https://example.com/blog --output my_articles.csv

# 自定义延时范围
python main.py https://example.com/blog --delay 2.0 5.0

# 同时保存JSON格式
python main.py https://example.com/blog --json

# 完整参数示例
python main.py https://example.com/blog -p 10 -o result.csv --delay 1.5 3.5 --json
```

### 方式二：交互式模式

直接运行程序，按提示输入：

```bash
python main.py
```

程序会提示输入：
1. 博客列表页URL
2. 最大爬取页数
3. 输出文件名（可选）

### 命令行参数说明

| 参数 | 简写 | 说明 | 默认值 |
|------|------|------|--------|
| url | - | 博客列表页URL | 交互输入 |
| --pages | -p | 最大爬取页数 | 5 |
| --output | -o | 输出CSV文件名 | 自动生成 |
| --output-dir | -d | 输出目录 | output |
| --delay | - | 请求延时范围(秒) | 1.0 3.0 |
| --timeout | - | 请求超时时间(秒) | 30 |
| --json | - | 同时保存JSON格式 | False |
| --quiet | -q | 安静模式 | False |

## 代码示例

### 作为模块使用

```python
from crawler import BlogCrawler
from saver import DataSaver

# 创建爬虫实例
with BlogCrawler(
    min_delay=1.0,
    max_delay=3.0,
    timeout=30
) as crawler:
    # 爬取文章
    articles = crawler.crawl(
        start_url='https://example.com/blog',
        max_pages=5,
        verbose=True
    )

# 保存结果
saver = DataSaver(output_dir='output')
saver.save_to_csv(articles, filename='my_articles.csv')

# 打印统计
saver.print_summary(articles)
```

### 自定义请求头

```python
from crawler import BlogCrawler

custom_headers = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)',
    'Referer': 'https://example.com'
}

with BlogCrawler(headers=custom_headers) as crawler:
    articles = crawler.crawl('https://example.com/blog')
```

### 单独保存JSON

```python
from saver import DataSaver

saver = DataSaver()
saver.save_to_json(articles, filename='articles.json')
```

## 输出格式

### CSV 文件字段

| 字段 | 说明 |
|------|------|
| title | 文章标题 |
| publish_time | 发布时间 |
| author | 作者 |
| summary | 文章摘要 |
| detail_url | 详情页链接 |
| crawl_time | 爬取时间 |

### JSON 文件结构

```json
{
  "total": 50,
  "crawl_time": "2024-01-15 10:30:00",
  "articles": [
    {
      "title": "文章标题",
      "publish_time": "2024-01-10",
      "author": "作者名",
      "summary": "文章摘要...",
      "detail_url": "https://example.com/article/1",
      "crawl_time": "2024-01-15 10:30:00"
    }
  ]
}
```

## 注意事项

1. **遵守 robots.txt**：请遵守目标网站的 robots.txt 规则
2. **合理延时**：默认延时 1-3 秒，可根据需要调整
3. **网站结构差异**：不同博客网站结构不同，可能需要调整选择器
4. **反爬机制**：部分网站有反爬机制，可能需要额外处理

## 异常处理

工具已内置以下异常处理：

- 网络请求失败自动重试（默认3次）
- 页面解析失败友好提示
- 文件保存失败错误提示
- 用户中断操作优雅退出

## 扩展开发

### 自定义文章选择器

修改 `crawler.py` 中的 `COMMON_ARTICLE_SELECTORS` 列表：

```python
COMMON_ARTICLE_SELECTORS = [
    {
        'container': '.post-item',      # 文章容器
        'title': '.post-title',          # 标题选择器
        'time': '.post-date',            # 时间选择器
        'author': '.post-author',        # 作者选择器
        'summary': '.post-excerpt',      # 摘要选择器
        'link': 'a'                      # 链接选择器
    },
    # 添加更多选择器配置...
]
```

### 自定义下一页选择器

修改 `NEXT_PAGE_SELECTORS` 列表：

```python
NEXT_PAGE_SELECTORS = [
    'a.next',
    '.pagination .next a',
    # 添加更多选择器...
]
```

## 许可证

MIT License
