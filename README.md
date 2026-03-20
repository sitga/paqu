# 博客文章爬虫工具

一个简单易用的Python博客文章爬虫工具，支持自动爬取博客列表页、分页识别、数据保存为CSV格式。

## 功能特性

- ✅ **自动爬取**：提取文章标题、发布时间、作者、摘要、详情页链接
- ✅ **分页支持**：自动识别下一页链接，支持批量爬取
- ✅ **数据保存**：结果保存为CSV格式，可直接用Excel打开
- ✅ **防封机制**：请求头伪装、随机延时防屏蔽
- ✅ **异常处理**：网络错误、解析失败时友好提示
- ✅ **命令行接口**：简单的命令行参数配置

## 安装依赖

```bash
pip install -r requirements.txt
```

## 快速开始

### 命令行使用（推荐）

```bash
# 基本使用
python main.py https://example-blog.com/page/1

# 指定输出文件名和爬取页数
python main.py https://example-blog.com/page/1 -o my_articles.csv -p 5

# 自定义延时（秒）
python main.py https://example-blog.com/page/1 --min-delay 2 --max-delay 5

# 显示更多预览
python main.py https://example-blog.com/page/1 --preview 10
```

### 代码调用示例

```python
from blog_crawler import BlogCrawler, DataSaver

# 初始化爬虫
crawler = BlogCrawler(base_url='https://example-blog.com/page/1')

# 开始爬取（最多10页）
articles = crawler.crawl(max_pages=10)

# 预览结果
DataSaver.print_articles(articles, limit=5)

# 保存到CSV
DataSaver.save_to_csv(articles, 'articles.csv')
```

## 命令行参数说明

| 参数 | 短参数 | 说明 | 默认值 |
|------|--------|------|--------|
| `url` | - | 目标博客列表页URL（必填） | - |
| `--output` | `-o` | 输出CSV文件名 | `blog_articles.csv` |
| `--pages` | `-p` | 最大爬取页数 | `10` |
| `--min-delay` | - | 最小请求延时（秒） | 配置文件值 |
| `--max-delay` | - | 最大请求延时（秒） | 配置文件值 |
| `--preview` | - | 预览显示文章数 | `5` |

## 输出字段说明

CSV文件包含以下字段：

| 字段 | 说明 |
|------|------|
| 文章标题 | 爬取到的文章标题 |
| 作者 | 文章作者（如未识别则为空） |
| 发布时间 | 文章发布时间（如未识别则为空） |
| 摘要 | 文章摘要（前200字） |
| 详情链接 | 文章完整URL |

## 项目结构

```
blog_crawler/
├── __init__.py      # 包初始化文件
├── config.py        # 配置文件（请求头、延时等）
├── crawler.py       # 爬虫核心逻辑
└── saver.py         # 数据保存模块
main.py              # 命令行入口
requirements.txt     # 依赖清单
README.md            # 使用说明
```

## 自定义配置

编辑 `blog_crawler/config.py` 可自定义：

- `DEFAULT_HEADERS`：默认请求头
- `USER_AGENTS`：用户代理池（随机切换）
- `MIN_DELAY`/`MAX_DELAY`：默认请求延时范围（秒）

## 支持的网站类型

本工具采用通用解析规则，适用于大多数博客网站：

- WordPress博客
- Typecho博客
- Hexo/GitHub Pages静态博客
- 其他常规博客网站

**注意**：对于结构复杂或反爬严格的网站，可能需要针对性调整解析规则。

## 免责声明

- 本工具仅供学习研究使用
- 爬取数据时请遵守目标网站的`robots.txt`协议和版权规定
- 请勿用于商业用途或非法活动
- 使用者自行承担使用本工具产生的一切责任

## 许可证

MIT License
