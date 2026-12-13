# 搜索诊断手册 · 从网页发现到有效询盘

适用于自然搜索、生成式搜索可见性（GEO）和跨语言网站。平台功能核对到 2026-12-13。文中的抽样、观察期和决策顺序是工作建议。变更发生前重新查相应官方说明，记录实际账户可用的功能。

**先挑一条有业务价值的页面，找出最先失效的一步。** 例如采购经理能否从分类页找到规格表，读懂适用条件，提交图纸，并在销售系统中留下可跟进的记录。取证阶段只读。把涉及模板、URL、索引、抓取权限、对外联系的动作交给对应负责人，另记改动范围、恢复版本与验收人。

## 1. 先建一张可复查的表

| 要查什么 | 实际动作 | 判断和下一步 |
|---|---|---|
| 哪些页面应当被找到 | 从产品清单和内容台账列目标页，按语言、市场、页面类型、模板分组。并入站点地图、站内链接图、搜索报告和有价值的历史入口 | 保留各来源存在标记。单靠爬站发现不了真正的孤儿页。单靠地图会漏掉误删的入口 |
| 哪一层发生变化 | 在 Google Search Console（GSC）同一资源、搜索类型、国家和设备下，比最近两个等长完整窗口，如 28 天对前 28 天。另看完整一周的异常，有季节性时加同比 | 分开保存全站趋势、目标页、查询和页面交叉结果。时区按报告记录，注明最后完整日和异常期。两张独立的热门列表不能按行号拼接 |
| 查询落到了哪里 | 常规效果报告先筛查询，再切网页看各 URL。逆向按完整 URL 筛选，再切查询。聚焦选型、价格、交付和供应商等真实意图 | 一词多页先查市场、语言、搜索意图和版本差异。比较页与商品页各尽其用时保留。只有角色重合且持续争抢同一需求时才考虑合并 |
| 搜索后发生了什么 | 按落地页查看会话、规格下载、表单成功、去重线索和销售确认的合格询盘。另查电话等非表单入口 | 页面失效先修页面。事件消失先复测记录链路。只有访问者匹配、线索可跟进，才进一步判断获客价值 |

**表头建议**

`时间窗｜资源｜搜索类型｜国家｜设备｜语言｜页面角色｜目标 URL｜规范 URL｜查询或查询组｜展示｜点击｜CTR｜平均排名｜会话｜表单成功｜合格询盘｜数据缺口｜变更版本`

- 常规报告直接导出最多展示 1,000 行示例。用 Search Analytics API 逐日按搜索类型读取时，`rowLimit=25000`，`startRow` 从 0 每次增加 25,000，读到空结果停止。官方说明中每天每搜索类型最多提供 50,000 行。查询匿名化和明细截断仍存在。先保存不带页面或查询维度的总量，再单独取明细，写明覆盖程度。[导出限制](https://support.google.com/webmasters/answer/12919797) · [API 分页与损失](https://developers.google.com/webmaster-tools/v1/how-tos/all-your-data) · [汇总差异](https://support.google.com/webmasters/answer/17010575?hl=en)
- 筛空格分词的四词以上问句，可在常规查询正则中试用 `^\s*\S+(\s+\S+){3,}\s*$`。按信息、比较、采购、导航分组，另留噪声和未知。中文改用词组或人工标注。长句只能提示需求，不能反推来源模型。
- 同口径 CTR 用总点击除以总展示，分母为零时留空。不要平均各行百分比。GSC 同一 AI 概览内的链接共享一个位置，平均位置靠前仍须检查当地真实结果样式、设备与意图。[展示与位置定义](https://support.google.com/webmasters/answer/7042828?hl=en)

## 2. 一条 URL 的故障排查顺序

1. **找得到。** 从首页或分类页沿可访问的 `<a href>` 进入，查看中途跳转。核对站点地图是否列出首选正式 URL。`lastmod` 跟随正文、结构化数据或有意义的链接更新。版权年份变化不算内容更新。[站点地图](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap) · [可抓取的链接](https://developers.google.com/search/docs/crawling-indexing/links-crawlable)
2. **抓得到。** 对目标公开页记录最终 HTTP 状态、重定向链、robots.txt、HTTP `X-Robots-Tag` 和页面 robots 指令。检查未登录访问是否只看到验证、同意遮罩、空壳或错误模板。遇到限流暂停抓取，保留响应和时间，查服务器负载及经授权的日志。不要把一次访问失败外推为全站不可抓。[最低技术条件](https://developers.google.com/search/docs/essentials/technical)
3. **读得懂。** 对照原始 HTML、浏览器渲染结果和 GSC 实时测试的已测试网页，逐项找主标题、关键参数、正文、价格条件、主链接和 canonical。JS 页面可被 Google 渲染，依赖登录、点击或接口失败才显示正文的页面风险更高。优先让关键内容随初始 HTML 返回。Googlebot 通常每个非 PDF 资源取前 2 MB，含响应头，PDF 限 64 MB。按单个响应检查，勿拿整页网络传输总量判断截断。[JavaScript 搜索基础](https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics) · [Googlebot 抓取限制](https://developers.google.com/search/blog/2026/03/crawler-blog-post)
4. **核对索引。** GSC 网址检查先记索引版本的最近抓取、允许索引、用户声明与 Google 选定的规范网址。再单独做实时测试。实时测试只说明当前可访问性等条件，无法预判 Google 最终选哪一页。`site:` 可找候选内链，不能算收录率。[网址检查](https://support.google.com/webmasters/answer/9012289?hl=en) · [site 运算符](https://developers.google.com/search/docs/monitor-debug/search-operators/all-search-site)
5. **按原因处理。** 未发现先补发现路径。已发现未抓取查响应稳定性、入口和无效组合。已抓未收录查空壳、内容重复、可替代性、规范信号及独有价值。已收录无展示查市场需求、语言和页面任务。展示多点击少查搜索结果和标题承诺。点击后无询盘查可用性、售前资料、报价路径及线索记录。经过若干天仍未收录不能替代原因诊断。
6. **分开记录通知和结果。** 少数有实质变化的页面可通过 GSC 请求重新抓取，批量用站点地图。Google 已停用 sitemap ping。Indexing API 限职位页和符合要求的直播页。对参与 IndexNow 的引擎，只通知新增、更新或删除的 URL，HTTP 200 仅确认收到。另在 Bing Webmaster Tools 核验 URL、抓取与搜索表现。保存每个引擎自己的回执、索引结果和日期。[Google 重新抓取](https://developers.google.com/search/docs/crawling-indexing/ask-google-to-recrawl) · [Ping 停用](https://developers.google.com/search/blog/2023/06/sitemaps-lastmod-ping) · [Indexing API 适用范围](https://developers.google.com/search/apis/indexing-api/v3/quickstart) · [IndexNow 协议](https://www.indexnow.org/documentation)

**验收口径**　把已确认索引、应收录但未索引、未知三组列在同一个应收录分母中，另列计划排除项。例，100 个目标页中已确认 72 个，未索引 18 个，未知 10 个。核验覆盖率 90%，已确认索引占目标集 72%，不能将未知 10 个算作失败或成功。

## 3. 选择 URL 策略

| 页面情形 | 处理 | 必查反例 |
|---|---|---|
| 内容移动或多页合成同一答案 | 为旧页逐条指定等价新页，永久迁移用 301 或 308，更新内链、语言映射和站点地图 | 所有旧页跳首页、循环、多跳、目标页禁止索引。无替代且永久移除的 URL 返回 404 或 410 |
| 内容重复且多个地址须保留 | 首选 URL 自引用 canonical，近似重复页指向首选页，站内链接和地图保持一致 | canonical 是信号，Google 可以另选。不要用 robots.txt 代替规范化 |
| 用户仍需使用但不希望被搜索找到 | 让爬虫可以读取 `noindex` 的 meta 或响应头。保密内容另用身份验证 | 先封抓取可能让爬虫看不到排除指令。删除页面和控制抓取是两个决策 |
| 筛选与排序 | 有稳定需求、差异化内容的组合可建独立入口。对无穷且无价值的空间限制生成与发现，必要时规划抓取规则 | 无结果、无意义的组合返回真实 404。不要一律把有独特内容的筛选页指回母页 |
| 分页或加载更多 | 每页有独立 URL、自身规范地址和可抓取的上一页或下一页链接 | 仅靠按钮或滚动无法保证后续商品被发现。不要把所有分页 canonical 到第一页 |

依据见 [站点迁移](https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes)、[规范网址](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls)、[排除索引](https://developers.google.com/search/docs/crawling-indexing/block-indexing)、[分面导航](https://developers.google.com/crawling/docs/faceted-navigation) 和 [分页](https://developers.google.com/search/docs/specialty/ecommerce/pagination-and-incremental-page-loading)。

**多语言逐组检查。** 以同一产品或内容 ID 分组。逐页列出真实语言、市场、最终 URL、规范 URL 和所有 alternate。每个语言版列出自身及其他对应版本，使用绝对 URL，逐对检查 A 指向 B 且 B 指回 A。独立译文通常自规范，同语种重复版本先定同语言首选页。`x-default` 供没有匹配语言的用户选择，可指向语言选择器或适当的默认版本。遗漏这项不能单独判整组失效。五个有效版本应核对 5 条自指和 20 条有方向的跨页映射，另记兜底。校对当地术语、单位、币种、可售范围、表单与关键链接。[Google 多语言规范](https://developers.google.com/search/docs/specialty/international/localized-versions)

**迁移验收。** 迁移前保存旧 URL、流量、询盘、引用来源、目标映射与恢复版本。上线后重查旧地址、目标页、语言映射和关键流程。严重错跳、核心页误封或交易中断时暂停扩大范围并按恢复方案处理。不要为追求域名长度、插件分数或所谓平台排名优势而迁移。

## 4. 页面优化与商品事实

- **选页与改稿。** 先处理真实采购问题已有展示却答不全的页面。标题描述具体任务与差异，首段给结论、适用条件或关键限制，随后给对照表、证据来源、版本日期和下一步。为比较、单品、服务询价、排错分别选择页面角色。选型表应有指向适用产品的自然链接，产品页应能回查限制和证据。
- **不要按字符数和密度验收。** Google 可能根据查询与设备截断或改写标题和摘要。检查独特性、准确性与正文一致性。清晰的主标题和层级方便阅读。Google 没有理想标题数量，不使用 meta keywords。图片替代文字说明图片为当前任务提供的信息，避免把同一关键词重复贴到整组图片。[标题](https://developers.google.com/search/docs/appearance/title-link) · [摘要](https://developers.google.com/search/docs/appearance/snippet) · [SEO 入门](https://developers.google.com/search/docs/fundamentals/seo-starter-guide)
- **改旧页有具体证据。** 浏览减少时核对季节性、同类页、可售状态、版本发布和数据异常。补上能改变买家判断的新条件、比较方法或实测。留存前后版本。低流量但有售后用途、外部引用或高价值询盘的页面保留用途。AI 可以提纲或查漏，作者要核实原始资料、型号和适用范围。没有固定改写比例可以保证质量。E-E-A-T 用于审视经验、专业、权威和可信度，不能折成一个排名分数。[以人为本的内容](https://developers.google.com/search/docs/fundamentals/creating-helpful-content)
- **结构化数据按交易能力选择。** 可直接购买时检查 Merchant listings 所需的商品、图片和真实报价字段。不能直购时评估 Product snippets 的适用性。除名称外，至少要有合规的 `offers`、`review`、`aggregateRating` 之一并满足其细项。纯询价页缺少这些事实时放弃这项富结果，不填零价或虚构评分。样品报价不得冒充批量采购价。[产品类型选择](https://developers.google.com/search/docs/appearance/structured-data/product) · [产品摘要要求](https://developers.google.com/search/docs/appearance/structured-data/product-snippet) · [商家信息](https://developers.google.com/search/docs/appearance/structured-data/merchant-listing)
- **验变体，验全部输出。** 对照可见内容、JSON-LD、商品源与购物流程，逐一查 SKU、价格、币种、库存、图片和对应变体 URL。可用 `ProductGroup`、`productGroupID`、`variesBy`、`hasVariant` 组织变体。排查主题与应用重复输出、同一对象价格矛盾。先做富媒体搜索结果测试，再核对公开页面与 GSC 对应报告。语法通过不能保证展示。Google 自 2026-05-07 起停止展示 FAQ 富结果，保留真正解决问题的问答即可。[变体](https://developers.google.com/search/docs/appearance/structured-data/product-variants) · [标记政策](https://developers.google.com/search/docs/appearance/structured-data/sd-policies) · [FAQ 变动记录](https://support.google.com/webmasters/answer/6211453?hl=en)

**性能复核。** 在 PageSpeed Insights 先辨别真实用户数据来自该 URL 还是整个来源域。CrUX 反映过去 28 天，移动与桌面分开看第 75 百分位。良好目标为 LCP ≤ 2.5 秒、INP ≤ 200 毫秒、CLS ≤ 0.1。若无页面数据，标记缺样。用同设备条件的实验室测试定位首屏大图、阻塞脚本、主线程长任务和图片占位，再复测交互。实验室 TBT 可辅助定位阻塞，不能代替现场 INP。不要据单次分数推断搜索处罚。[PageSpeed 数据](https://developers.google.com/speed/docs/insights/v5/about) · [指标定义](https://web.dev/articles/vitals) · [页面体验与排名](https://developers.google.com/search/docs/appearance/page-experience)

## 5. 生成式搜索的诊断与衡量

Google 搜索的 AI 功能依托搜索索引。先核可抓取、可索引、允许摘要和内容可信度。到 GSC 设置中的 Search generative AI 查看资源的实际选择及继承状态。另查页面的 `nosnippet`、`max-snippet` 和局部 `data-nosnippet`。Google-Extended 与搜索展示控制用途不同。Google 明确说明，搜索会忽略 `llms.txt`，无需为此制作另一版网页、硬切段落或增加特殊标记。若另有系统使用这个文件，写明使用方、维护人和同步规则。[Google AI 指南](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide) · [搜索生成式 AI 控制](https://support.google.com/webmasters/answer/16908024?hl=en) · [摘要控制](https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag)

ChatGPT 搜索看 OAI-SearchBot，训练选择另看 GPTBot，用户主动访问另有 ChatGPT-User。不要因一类用途而批量更改其他用途。结合机器人规则、平台公布的地址范围与经授权的访问日志核对。商品卡还要另查目录资格、数据更新时间和实际展示。Shopify Catalog 已有集成路径，不能据此断言某个 SKU 已展示或获得推荐。[OpenAI 爬虫说明](https://developers.openai.com/api/docs/bots/) · [购物搜索](https://help.openai.com/en/articles/11128490-shopping-with-chatgpt-search)

| 要回答的问题 | 数据与操作 | 不能推断什么 |
|---|---|---|
| Google 生成式搜索带来多少展示和点击 | GSC 的搜索生成式 AI 效果报告按页面、国家、设备、日期看 AI Overviews 和 AI Mode 的展示、点击、CTR。区分网页文本与多模态，Discover 另看 | 与常规网页搜索口径有重叠，不可相加。不覆盖 Gemini 应用。报告缺失先查可用数据和控制设置。[帮助](https://support.google.com/webmasters/answer/16984139?hl=en) |
| 哪些问题群经常出现本站链接 | 2026-12-01 公布的 GSC 数据洞见可查看生成式 AI 查询组。超过 100 次展示时，展示份额按五档呈现，分母为该组查询对应的全部生成式 AI 回答，分子为含至少一条本站链接的回答 | 分档不能换算出精确市场占有率，也无法恢复逐条提问。[查询组说明](https://developers.google.com/search/blog/2026/12/search-generative-ai-insights) |
| 哪些页面被微软相关 AI 体验引用 | Bing Webmaster Tools → AI Performance，记录引用、来源页和检索用语，注意 grounding queries 为样本 | 引用次数、用户原始问题、网站排名和点击量各有不同定义。[Bing 报告说明](https://blogs.bing.com/webmaster/2026/2/Introducing-AI-Performance-in-Bing-Webmaster-Tools-Public-Preview/) |
| 哪些助手带来了会话 | GA4 流量获取按会话默认渠道组筛 AI Assistant，再按来源和落地页核关键事件 | 该渠道排除 Google AI Overviews 和 AI Mode。来源缺失、同意状态、归因规则都会影响对账。[渠道定义](https://support.google.com/analytics/answer/9756891?hl=en) |
| 买家提问时模型是否推荐 | 按角色、国家、语言、问题、日期、模型、联网状态固定测试。对每次有效回答分别记品牌出现、链接引用、明确推荐和事实错误 | 仅代表该组模拟测试。失败请求另计，不能拿第三方可见度估算实际成交 |

自 2026-12-09，支持新参数的 Search Analytics API 可按下列请求体读取生成式搜索页级数据。示例为过去一个完整自然月。历史最早到 2026-05-18。该口径没有逐查询明细或平均排名。若客户端尚未支持，保留报错并回到对应界面核实，不能删掉 `scope` 后沿用原标签。[Google API 更新说明](https://developers.google.com/search/blog/2026/12/search-console-api-ai-platforms)

```json
{
  "startDate": "2026-11-01",
  "endDate": "2026-11-30",
  "type": "web",
  "scope": "generativeAi",
  "dimensions": ["page"],
  "rowLimit": 1000,
  "startRow": 0
}
```

**模拟结果例。** 计划测试 24 次，4 次失败。20 次有效回答中，8 次提到品牌，5 次链接到官网，3 次明确推荐。分别记录为 8/20、5/20、3/20，另报失败 4/24。三类可以重叠。逐条回看被推荐的型号、地区和证据，错误推荐单列。

## 6. 外链与内容合作

1. 从竞品公开引用页找相关协会、刊物、合作方或行业目录，记录读者、栏目、引用的具体资料、目标 URL、是否付费和编辑独立性。第三方 DR 仅作筛选参考。
2. 先做一项能复查的资料，如带样本范围、适用边界、计算假设和更新日期的对照表。给编辑准备指向具体段落的说明，标明作者关系，不要求排名链接。社区回答要直接解决问题，披露利益关系，遵守社区规则。
3. 商业展示和赞助链接优先用 `rel="sponsored"`，Google 也接受 `nofollow`。用户投稿链接可用 `ugc`。拒绝为操纵排名买链、批量低质目录、虚假提及、滥用过期域名及批量生成低价值页面。[垃圾内容政策](https://developers.google.com/search/docs/essentials/spam-policies) · [外链标注](https://developers.google.com/search/docs/crawling-indexing/qualify-outbound-links)
4. 核对真实发布 URL、读者可见位置、链接目标和属性，再跟踪相关引荐域名、合格访问和销售反馈。遇到异常反链，先看是否存在大量操纵性链接及已发生或很可能发生的人工处置。能移除的先移除，剩余才交专业人员评估拒绝链接工具，不能按第三方毒性分批量提交。[拒绝链接的适用范围](https://support.google.com/webmasters/answer/2648487?hl=en)

## 7. 复核与交接

每次只挑一个可解释的改动，保留同类未改页对照。记录基线、变更 URL 和版本、预期变化、主要指标、护栏、观察窗口、外部干扰及下一步。先验公开结果和关键流程，再看重新抓取与索引，最后复盘业务表现。若发现覆盖期内有报告延迟、数据分类变化、版本发布或搜索更新，给比较加注释。核心更新应查实际结束时间，结束后至少等完整一周再比较更新前后。业务中断照常立即处置。[Google 排名事件](https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history) · [报告数据异常](https://support.google.com/webmasters/answer/6211453?hl=en) · [核心更新复盘](https://developers.google.com/search/docs/appearance/core-updates)

**交接例**　某分类页的第二页只可通过按钮打开，商品缺少可抓取入口。建议为每页增加稳定 URL 及可访问链接，并保留第二页自身规范地址。验收人需在未登录状态下沿链接打开第二页、确认示例商品和规范地址、检查筛选与返回路径，随后复核索引与搜索表现。若只在测试环境通过，写清“测试环境通过，公开结果待核”。若展示增长而有效询盘仍无改善，回到买家问题和选型路径继续排查。
