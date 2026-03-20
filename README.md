# 博客文章爬虫工具

一个基于 Python + BeautifulSoup4 + requests 开发的博客文章爬虫工具，支持自动分页、数据导出和完善的异常处理。

## 功能特性

- 自动爬取文章标题、发布时间、作者、摘要、详情页链接
- 智能分页识别（自动查找下一页链接）
- 支持分页模式（URL包含页码参数）
- 数据导出为 CSV / JSON 格式
- 请求头伪装和随机延时防封
- 完善的异常处理机制
- 模块化设计，易于扩展

## 项目结构

```
.
├── crawler.py          # 爬虫核心模块
├── storage.py          # 数据存储模块
├── main.py             # 主程序入口
├── requirements.txt    # 依赖文件
└── README.md           # 使用说明
```

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 1. 基础用法

```bash
python main.py https://example.com/blog
```

### 2. 限制爬取页数

```bash
python main.py https://example.com/blog --max-pages 5
```

### 3. 分页模式（URL包含页码）

```bash
# URL中使用 {page} 作为页码占位符
python main.py "https://example.com/blog?page={page}" --pagination-mode
```

### 4. 自定义输出

```bash
# 自定义文件名和格式
python main.py https://example.com/blog --output my_posts --format csv json
```

### 5. 适配特定网站结构

```bash
# 通过CSS选择器指定网站结构
python main.py https://example.com/blog \
  --article-selector ".post-item" \
  --title-selector "h2.entry-title" \
  --time-selector ".published" \
  --author-selector ".author-name"
```

## 命令行参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `url` | 目标博客列表页URL | 必填 |
| `--max-pages` | 最大爬取页数 | 10 |
| `--pagination-mode` | 启用分页模式 | False |
| `--page-param` | 分页参数名称 | page |
| `--start-page` | 起始页码 | 1 |
| `--output` | 输出文件名前缀 | blog_posts |
| `--output-dir` | 输出目录 | output |
| `--format` | 输出格式(csv/json) | csv |
| `--delay-min` | 最小请求间隔(秒) | 1 |
| `--delay-max` | 最大请求间隔(秒) | 3 |
| `--timeout` | 请求超时时间(秒) | 30 |

### CSS选择器参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--article-selector` | 文章列表项选择器 | article |
| `--title-selector` | 标题选择器 | h1, h2, .title |
| `--time-selector` | 发布时间选择器 | time, .date |
| `--author-selector` | 作者选择器 | .author |
| `--summary-selector` | 摘要选择器 | .summary, p |
| `--link-selector` | 链接选择器 | a |

## 作为模块使用

```python
from crawler import BlogCrawler
from storage import DataStorage

# 创建爬虫实例
crawler = BlogCrawler(
    delay_range=(1, 3),  # 1-3秒随机延时
    timeout=30,
    max_retries=3
)

# 开始爬取
articles = crawler.crawl(
    start_url="https://example.com/blog",
    max_pages=5
)

# 保存数据
storage = DataStorage(output_dir="output")
storage.save_to_csv(articles, filename="posts.csv")
storage.save_to_json(articles, filename="posts.json")
```

## 输出示例

### CSV文件格式

```csv
title,publish_time,author,summary,detail_url
"文章标题1","2024-01-15","作者A","文章摘要...","https://example.com/post/1"
"文章标题2","2024-01-14","作者B","文章摘要...","https://example.com/post/2"
```

### JSON文件格式

```json
[
  {
    "title": "文章标题1",
    "publish_time": "2024-01-15",
    "author": "作者A",
    "summary": "文章摘要...",
    "detail_url": "https://example.com/post/1"
  }
]
```

## 异常处理

工具已内置完善的异常处理机制：

- **网络超时**: 自动重试，超过最大次数后友好提示
- **连接错误**: 捕获并记录错误信息
- **HTTP错误**: 显示状态码和错误信息
- **解析失败**: 跳过当前文章，继续爬取其他内容
- **权限错误**: 提示检查文件占用情况

## 注意事项

1. **遵守robots.txt**: 爬取前请检查目标网站的robots.txt文件
2. **控制爬取频率**: 合理设置延时参数，避免对目标网站造成压力
3. **尊重版权**: 仅用于学习和研究，请勿用于商业用途
4. **法律合规**: 确保爬取行为符合当地法律法规

## 运行示例

```bash
# 示例1: 爬取博客园文章
python main.py "https://www.cnblogs.com/" --max-pages 3

# 示例2: 爬取CSDN博客
python main.py "https://blog.csdn.net/nav/python" --max-pages 5 --format csv json

# 示例3: 使用分页模式爬取
python main.py "https://example.com/page/{page}" --pagination-mode --max-pages 10
```

## 许可证

MIT License
