---
name: fde-brand-site
description: Plan, build and improve brand websites for retail, custom orders, B2B leads, services, subscriptions and content. Cover competitor research, visuals, SEO/GEO, organic growth, responsive interaction, model selection and release checks. For cross-border stores, verify local terminology, market offers and SKU selection through checkout or RFQ. Not for standalone ad diagnostics or autonomous production operations.
metadata:
  version: "1.1.0"
  category: "brand/storefront"
---

# 品牌独立站：从市场证据到可验证体验

交付一条能解释、能选择、能行动的品牌旅程，不以页面数、图片数或动画数判定完整。本技能是跨行业方法，不是珠宝站模板：按业务模式改变内容对象、证据、转化和交付；保持用户已选平台与授权，不自授发布、改价、库存、支付、跟踪或客户联系权限。

## 定标与路由

若只排查某笔跨境订单、翻译或询价差异，直接按下文的跨境分支核对，优先找交易断点。涉及实施、发布时再按相应流程验收。

1. 开工先读[业务模式适配](references/business-adaptation.md)与[模型调度](references/model-orchestration.md)。建立业务配置并解析本轮可用的前沿思考模型，由其确定执行模型、工作包与验收；没有可核实路由不声称已切换。读取项目状态和设计约定，冻结目标、保留项、范围、风险、资源上限、验收与回退。
2. 首次建站或定位有争议，读取[市场与竞品](references/market-competitors.md)；已有定位的局部修复只补相关证据。完成标准：每个关键品牌/页面决策有来源或明确假设，并保留竞争解释。
3. 页面职责、商品分类、文案或连接问题，读取[架构与内容](references/architecture-content.md)。用[研究与页面工作表](assets/research-page-workbook.md)固定主要旅程及每页的用户问题、证据、动作与状态。完成标准：页面不是孤岛，也不把同一段宣传文案复制到全站。
4. 品牌视觉、场景图、模块节奏、响应式或动效任务，读取[视觉与交互](references/visual-interaction.md)，使用[视觉与状态契约](assets/visual-state-contract.md)。完成标准：每张图有叙事任务、来源等级、显示尺寸与验收；每项交互有操作/反馈/失败/减少动态/无JS策略。
5. SEO、GEO、博客或自然流量任务，读取[发现与增长](references/discovery-growth.md)，用[内容与实验计划](assets/content-experiments.md)。完成标准：意图映射到可索引的有用页面，指标与归因分开；没有真实数据时交付验证计划，不承诺排名或引用。
6. 实施和发布读取[工程、发布与维护](references/release-maintenance.md)。优先在现有平台的主题/模板中做最小修改，不为一次优化换技术栈。完成人工/自动测试后，用[发布与持续改进记分卡](assets/release-improvement.md)逐项给出证据和边界；仅经已授权执行器保存/发布，并回读正确线上对象。
7. 收尾回答：本次改变了哪一个用户决策或体验；什么确实上线并测过；哪里只是本地结果；剩余阻塞与下一批证据触发条件。项目资料留项目工作区；本仓库只保留通用流程、空模板与标注合成的练习。

## 控制成本与质量

- 思考角色采用当前获授权、实际可用且适合任务的前沿模型；它选择足够可靠的最低合理执行层级，并在关键节点复核。不同代际模型名称、价格、推理档位不写死；普通执行不持续占用思考角色。交接使用[模型工作单](assets/model-work-order.md)，不为了形式建立常驻多Agent平台。
- 同类操作第一次失败先读错误与外部状态，第二次同条件失败回到根因判断；有新证据才换方案，已发出的请求先查结果再重发。
- 把“HTML可达、实屏正常、交互有效、真实业务成交”分成不同证据。结构检查不证明审美，截图不证明按钮能用，浏览器模拟不证明真实收款。
- 版本达标就停止；无证据的风格偏好放入可选清单。保留一份约定的回退，不把每次保存都复制成新包。

## 特殊分支

跨境独立站开新市场、翻译商品页、切换地区后选错规格或询价与页面不符时，读[多语言商品页与跨境下单核验](references/cross-border-storefront.md)。分开核对买家叫法、所选商品和目的地交易条件。排查交易问题时，交付一条可复现的购买或询价路径，标出第一处偏差与待核环节。

需要当前标准/源出处时读取[官方依据](references/sources.md)并实时复核；其中阈值是参考，不是平台排名承诺。需要演练时使用[合成场景](assets/forward-cases.md)，其数据不可当作客户事实。

与现有工具箱配合：增长约束交给可用的fde-brand-growth；访问问题用fde-connector-preflight；发布审查用fde-eval-release。未安装它们不阻塞本技能按参考文件工作，也不自动安装。

## 按需核查实务依据

处理搜索页面冲突、AI 可见性或多语种索引故障，查工具箱根目录的 docs/field-guide/search.md 与 queries.md。先给出查询、地区、设备和网址检查结果，保留意图不同的多页反例。商品与询价按 commerce.md 回查所选变体和实际受理记录。

项目安装时从 .fde/toolbox-lock.json 的 bundle_root 定位上述文档。仅有单个技能副本时，保留待核验项，不假设参考包已经安装。
