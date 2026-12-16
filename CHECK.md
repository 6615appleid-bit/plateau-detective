# 验证记录 — 原型 v1（2026-12-13）

## 运行验证

```bash
python3 src/make_mock_data.py
# Wrote data/mock_workouts.json (56 workouts)

python3 src/build_demo.py
# Barbell Bench Press        plateau          e1RM   81.7 ->   80.5 kg (-1.5%)  causes=1
# Deadlift                   plateau          e1RM  176.0 ->  170.7 kg (-3.0%)  causes=1
# Overhead Press             plateau          e1RM   48.9 ->   48.9 kg (+0.0%)  causes=2
# Lat Pulldown               not_enough_data  e1RM   75.0 ->   76.7 kg (+2.3%)  causes=1
# Barbell Squat              progressing      e1RM  118.2 ->  135.6 kg (+14.8%)  causes=0
# Incline Dumbbell Press     progressing      e1RM   33.8 ->   42.9 kg (+26.9%)  causes=0

python3 src/test_analysis.py
# All analysis sanity checks passed.

python3 -m py_compile src/*.py   # COMPILE_OK
```

判定与模拟数据埋设的情形一一对应：卧推=量不足（2.0 组/周）、
硬拉=累积负荷（量涨 37.8%、11.2 组/周）、推举=频率太低
（0.69 次/周）+量不足、拉背=数据不足、深蹲/上斜哑铃=进步中。

## 页面验证

- `index.html` 27,414 字节，HTML 解析无错误（html.parser 全量解析）。
- 12 个 SVG 图（6 个动作 × e1RM 折线图 + 周训练量柱状图），
  无 ASCII 图。
- 用色核对（grep 全部 hex）：`#6D5BA6` 雾紫、`#24344E` 海军蓝、
  `#5B7FA6` 板岩蓝、`#ffffff` 纯白背景，其余为文字灰与边框线色；
  **无绿色、无背景色块**（卡片为白底+边框，柱状图为描边空心）。
- 英文文案齐全：Plateau detected / confidence / Next session /
  What this data cannot tell us（含 sleep 等数据外因素）/
  Demo data 声明均在页面中。
- 本机无浏览器渲染工具（无 chromium/wkhtmltoimage/playwright），
  未做截图级视觉验证；页面为纯静态 HTML+内联 CSS/SVG，
  无 JS 依赖，file:// 直接打开即可。建议 Mill 打开看一次顺不顺眼。

## 边界确认

- 未注册任何账号，未使用真实账号/身份信息，未对外发送，未提交比赛。
- `HevyOAuthAdapter` 仅为占位并抛 NotImplementedError；
  未编造任何 Hevy API 端点/字段，TODO 已标注在 adapter.py 与 README。

# 验证记录 — v2 OAuth + Web 应用骨架（2026-12-13）

## 规则日期澄清

- 官方规则页 hevyapp.com/labs/rules 第 02 节：2026-12-16 开赛，
  2027-01-16 23:59 PST 截止 = 北京时间 2027-01-17 15:59。
- 开发者站 developers.hevy.com/labs 同日复读：只有 Build/Test/Apply
  说明并链接官方规则，未见「2026-12-31 第一轮截止 / demo 视频 /
  公开 GitHub」字样。12-31 说法无法核实，按官方规则 1-17 安排，
  细节见 docs/RULES_AND_DATES.md。

## 官方文档核对

- developers.hevy.com/authentication：authorize URL、state 校验、
  code 单次使用 10 分钟过期、POST hevy.com/api/token 换 token、
  access token 1 小时、refresh token 每次轮换、Bearer 调用
  GET api.hevyapp.com/v1/workouts（read-workout scope）。均已按此实现。
- workouts 响应完整 schema 未在该页公布：字段映射按社区客户端形状
  防御式实现（start_time/title/exercises[].title/sets weight_kg、
  reps、rpe、type），标注 TODO 需用 Mill 真实账号确认。

## 运行验证（实际执行）

```bash
python3 src/make_mock_data.py   # 56 workouts
python3 src/build_demo.py       # 判定与 v1 一致（3 plateau / 1 数据不足 / 2 进步）
python3 src/test_analysis.py    # All analysis sanity checks passed.
python3 src/test_adapter.py     # All adapter tests passed.
python3 -m py_compile src/*.py  # COMPILE_OK
```

adapter 测试（假 HTTP 层，无网络、无真实 secret）：授权 URL 参数、
code 换 token、refresh 轮换保留新 token、workouts 分页拉取与字段
映射（null 重量组丢弃、热身组保留类型、纯有氧训练丢弃）、缺
HEVY_CLIENT_SECRET 时报错明确。

Web 应用实测（PORT=3107 本地启动后 curl）：

- GET /healthz → 200 ok
- GET / → 200，27,460 字节，含 Demo data 声明、Plateau detected、
  12 个 SVG 图（模拟模式）
- GET /auth/login → 302 跳转 hevy.com/oauth/authorize，带 client_id、
  redirect_uri=https://localhost:3000/auth/callback、随机 state
- GET /auth/callback?code=x&state=wrong → 400（state 校验生效）
- GET /nope → 404

## 安全边界确认

- client_secret 只从环境变量 HEVY_CLIENT_SECRET 读取；代码、README、
  .env.example（只有变量名）均无 secret 原文。grep 核对仅命中
  README 里的占位符 your_client_secret。
- 未对外发布、未建 GitHub 仓库、未提交比赛、未联系任何人。
- 真实账号联调未做：需要 Mill 通过安全方式把 secret 注入部署/本地
  环境，并确认部署平台与公网回调地址后再测。

# 验证记录 — v3 真实账号联调（2026-12-13）

- Hevy 已通过安全流程连接（custom.hevy，OAuth2 authorization code，
  scopes: read-workout read-routine modify-routine read-exercise
  read-profile）。凭据只在安全存储中，未索要、未读取、未写入
  任何文件或日志 secret/token 原文。
- Connector 文档与 helper 已建：
  ~/workspace/custom-connectors/custom.hevy/CONNECTOR.md
  ~/workspace/custom-connectors/custom.hevy/bin/hevy.py
  （dynamic_credentials surrogate，禁用重定向，--structure-only
  只输出字段结构不输出值）
- 真实调用：GET https://api.hevyapp.com/v1/workouts?page=1&pageSize=5
  首次因审批等待超时，批准后重试一次成功：HTTP 200，
  顶层结构 {page: int, page_count: int, workouts: []}，
  本页 workouts 数量 0。
- 结论：授权与 read-workout scope 正常；mill0910 为新注册账号，
  暂无训练数据。内层字段映射（start_time / exercises[].title /
  sets[].weight_kg 等）仍未被真实 workout 验证，adapter 保持
  防御式映射，TODO 已更新为上述结论。
- 下一步：Mill 在 Hevy App 里记录几次训练（或先用模拟数据继续
  部署与演示材料），有数据后重跑 structure-only 核对内层字段，
  再做完整映射验证。未对外发布、未建 GitHub 仓库、未提交比赛。

# 验证记录 — v4 空状态/隐私/部署包/演示素材（2026-12-13）

## Web 应用完善

- 空数据状态：连接账号零 workout（mill0910 实测情形）或只有无
  重量组训练时，渲染友好引导页「Connected — now log a few
  workouts」，说明需要 4 次/4 周、提供 demo 预览链接，不报错。
  analyze() 新增 workout_count 供页面展示实际读取数。
- 错误状态：404、OAuth state 不符、缺 code、未捕获异常均渲染
  统一错误页（不泄露堆栈）；API 失败回退 demo 并带 notice。
- 隐私页 /privacy：声明与实现逐项一致——每请求拉取、内存分析、
  不写盘/不入库、token 只在服务端内存会话（HttpOnly cookie）、
  断开/重启/过期即丢弃、不出售/不分享/不训练模型、托管平台
  访问日志的诚实 caveat、Hevy 设置里可撤销。当前版本只读
  workouts，未用 routine/exercise/profile scopes 已明说。
- 新增 /auth/logout（断开并丢弃 token）、/?demo=1（强制 demo）、
  安全响应头（nosniff/no-referrer/DENY）、COOKIE_SECURE 环境开关。

## 部署包（未部署、未注册账号）

- 选 Render：零依赖 Python 原生运行时、无需 Docker、免费层
  无需绑卡、render.yaml 版本化配置、secret 用 sync:false 在
  控制台注入。Railway（额度计量）与 Fly.io（需绑卡+容器）为备选，
  对比与冷启动/内存会话取舍见 docs/DEPLOY.md。
- render.yaml（YAML 解析验证通过）、.python-version 3.12、
  docs/DEPLOY.md（步骤、secret 注入、生产 redirect URI 需加为
  Hevy 应用第 3 个 URI、冒烟测试清单）。

## 演示素材（模拟数据，实际检查过图片）

- 无浏览器渲染工具，截图由 PIL 按同一分析报告+同一配色绘制
  （白底、雾紫 #6D5BA6、海军蓝 #24344E、板岩蓝 #5B7FA6，无绿色）：
  assets/screenshots/01-demo-overview.png (1280x1160)、
  02-bench-plateau-detail.png (1280x1290)、
  03-empty-state-new-account.png (1280x1060)。三张均打开检查：
  标题/横幅/折线/柱状/原因/下一次训练/空状态文案完整无溢出。
- assets/demo-video-draft.mp4：30 秒、1920x1080、静音带字幕草稿
  （ffmpeg 合成，抽帧检查字幕与画面正常）。最终版待部署后在
  公网 URL 按 docs/DEMO_SCRIPT.md 录屏。

## 提交材料

- docs/SUBMISSION.md 定稿检查：scopes 诚实化（注册了 5 个、当前
  只读 workouts、未用 scopes 待裁剪）、隐私段与 /privacy 一致。
- docs/SUBMISSION_CHECKLIST.md：表单字段逐项预填（项目名/类别/
  摘要/链接占位/安装与测试说明/描述/素材）、提交前门禁清单、
  已知风险（冷启动、内存会话、动作名匹配、e1RM 边界）。

## 运行验证（实际执行）

```bash
python3 src/make_mock_data.py   # 56 workouts
python3 src/build_demo.py       # 判定与 v1 一致，index.html 已刷新
python3 src/test_analysis.py    # passed
python3 src/test_adapter.py     # passed
python3 src/test_pages.py       # passed（空状态/隐私/错误页断言）
python3 -m py_compile src/*.py  # COMPILE_OK
# 本地启动 PORT=3109 curl 实测：
# / 200 27620B（含 12 SVG） /?demo=1 200 /privacy 200
# /healthz 200 /nope 404 /auth/callback?state=wrong 400
# /auth/logout 200 /auth/login 302 -> hevy.com/oauth/authorize
grep 硬编码 secret/token 模式   # NO_HARDCODED_SECRETS
```

## 边界确认

- 未对外发布、未建公开仓库、未部署、未注册任何账号、未提交
  比赛、未联系任何人、未索要或写入 secret 原文。
- 只剩 Mill 本人隐私/账号事项，见 docs/SUBMISSION_CHECKLIST.md
  未勾选项（Render/GitHub 账号、secret 注入、生产 redirect URI、
  记录真实训练验证内层字段、集成审核申请、最终提交、收款银行）。

## v5 视觉重做（2026-12-13，Mill 反馈粗糙后）

- 参考（只读，未运行任何第三方代码/脚本，未安装 skill）：
  VoltAgent/awesome-design-md 中 Oura / Linear / Stripe 三份
  DESIGN.md（仓库为纯 Markdown 集合）；Google DESIGN.md 规范
  （google-labs-code/design.md 的 docs/spec.md）定格式。
  本项目设计规范落盘为根目录 DESIGN.md（YAML tokens + 章节），
  token 与 build_demo.py CSS 一一对应。
- Web 界面重做：顶部导航+品牌标记、英雄区、数据横幅、4 个概览
  数据块、动作卡片（判定徽章、KPI 大数字条、平滑渐变 e1RM
  面积图、实心圆角音量柱、编号原因+置信度徽章、深海军蓝
  Next session 面板）、诚实声明区、空状态三步卡、隐私/错误页
  同步新设计；白底、雾紫 #6D5BA6、海军蓝 #24344E、板岩蓝，
  无绿色；响应式（680px 断点 KPI/概览 2 列）。
- 截图重绘：make_screenshots.py 改为 2x 超采样 + Noto Sans/
  Display 字体镜像新设计，1600 宽三张（overview 1320 高、
  detail 1384、empty 1160），逐张打开检查并迭代（修箭头缺字形、
  徽章基线、KPI 口径标注 recent avg、空状态底部空白）。
- 视频重做：src/make_video.py 四幕场景（标题/概览/详情/诚实
  声明）缓慢推镜+交叉淡化+字幕条，30.0s、1920x1080、静音；
  抽帧 3/11/20/27s 打开检查，字幕缩小避免遮挡后重编码确认。
- 验证：build_demo/test_analysis/test_adapter/test_pages 全过；
  py_compile 全过；本地 app 实测 /、/?demo=1、/privacy 200，
  /healthz 200，未知路径 404。DESIGN.md front matter YAML
  解析通过。未对外发布、未部署、未建仓库。

## v6 去 AI 味第三版（2026-12-13，Mill 反馈「一看还是很 AI」+ 紫色太多）

- 参考（只读文档，未运行任何第三方脚本）：从
  ~/workspace/design-references/awesome-design-md/design-md/ 实际读取
  apple / oura / linear.app / stripe / notion 五份 DESIGN.md。
  借鉴：Apple 零装饰渐变、600 字重标题、发丝线代阴影、8px 实用圆角、
  单一强调色；Linear 发丝线层级、4px 徽章/8px 按钮、产品 UI 密度；
  Stripe tabular 数字、深海军蓝墨色、发丝线表格、每屏一个填充按钮；
  Oura 平涂+发丝线、行动色只给 CTA、数据色不上按钮；
  Notion 发丝线表格行、纯白顶栏、小圆角软状态标签。
  未采用（与 Mill 规则/工具定位冲突）：Apple/Oura 英雄区与居中营销栈、
  Oura 奶油底/大地色 sage 调色板/衬线展示字/eyebrow、Linear 深色底与
  绿色成功态、Stripe 渐变网格/胶囊按钮/奶油色带、Notion 粉彩多色卡片
  与徽章泛滥；Nike/Figma 式 campaign 排版未用。
- 界面重做为工具形态：52px 应用栏（纯文字 wordmark、连接状态、
  Privacy、一个海军蓝 Connect 按钮）→ 一行页头（Lift analysis +
  meta + 判定计数）→ demo 提示条 → 全动作汇总表（动作/状态/e1RM/
  变化/频率/组数/最近训练，数字右对齐 tabular，动作名锚点跳转）→
  每动作一个 8px 边框区块。砍掉英雄区、eyebrow、渐变品牌标记、
  概览瓷砖、深色 Next session 面板、置信度/增量徽章与 chips；
  全站只剩判定一个徽章（4px 圆角），置信度改纯灰字。
- 紫色大幅减少：中性海军蓝/板岩灰/灰阶为主，停滞=深海军蓝线、
  进步=板岩蓝、数据不足=灰；雾紫 #6D5BA6 全页只出现 1 处定义，
  仅作 Plateau 徽章内 6px 点缀圆点。按钮、链接、图表均无紫色。
- 图表专业化：直线段连接真实训练点（去 Catmull-Rom 平滑）、1.5px
  线、5% 平涂填充、y 轴刻度+标题单位、首/中/末日期、只标首尾点；
  音量柱直角平涂板岩蓝（去渐变、去峰值高亮）、kg 轴（k 格式）。
  双图并排（1.5fr/1fr），760px 以下堆叠。
- 文案去营销腔：Lift analysis / Possible causes / Next session /
  What the log cannot show；空状态改为纯编号列表面板，隐私/错误页
  同步（22px 标题、无 eyebrow）。DESIGN.md 重写为 v3 规范
  （YAML tokens 与 CSS 对应，解析通过）。
- 截图三张重绘镜像新设计（overview 1600x1436、detail 1600x1074、
  empty 1600x576），逐张打开检查并迭代：修箭头缺字形（改 "to"）、
  y 轴刻度与首点标签重叠、空状态面板过高、Next session 块贴底边。
- 视频重做四幕（总览表/详情/空状态/局限与判定定义），30.0s
  1920x1080 静音带字幕，抽帧 3/12/21/27s 打开检查通过；
  旧场景图已删除。
- 验证：make_mock_data/build_demo 判定与 v1 一致（3 plateau /
  1 数据不足 / 2 进步）；test_analysis/test_adapter/test_pages
  全过（test_pages 空状态标题断言同步更新）；py_compile 全过；
  index.html 无 linear-gradient/eyebrow/hero/box-shadow/pill/unlock，
  紫色定义仅 1 处，12 个 SVG；本地 app 实测 /、/?demo=1、/privacy、
  /healthz、/auth/logout 200，未知路径 404，/auth/login 302 跳
  Hevy 授权，错误 state 回调 400。secret grep 仅命中 test_adapter
  既有占位符，无真实凭据。未对外发布、未部署、未建仓库。

## v7 方向 B「高级极简风」完整版（2026-12-13，Mill 选定）

- Mill 从三方向真实渲染预览中选定 B（Apple/Oura：编辑衬线结论句、
  大量留白、细字重数字、发丝线事实表、极细趋势线、灰阶层级；
  Density 3 / Variance 4 / Motion 2）。全站统一 B 语言，功能与
  诚实性不变（判定、原因置信度、下次训练、数据局限、Connect/
  Disconnect、demo 标注）。
- 总览：结论先行「Three lifts have stopped *moving.*」+ 一句证据
  导语 + demo 标注行 + 发丝线汇总列表（衬线动作名/灰判定/细字重
  e1RM/彩色变化，整行锚点跳转）。结论句由判定数据动态生成
  （停滞数、动作简称），真实账号同样适用。
- 每动作详情：meta 行 → 衬线结论句（Your bench has stopped
  *moving.* / still *climbing.* / Too early to call）→ 导语 →
  128px 细字重大数字 + 竖发丝线 + 事实表（变化/最佳/频率/组数）
  → 2px 直线段趋势线（只标首尾、日期在标签行）→ 浅色周训练量
  条带 → Why / Next session 双栏（衬线小标题、置信度灰字）。
- 空状态（Connected. No workouts *yet.* + 衬线编号发丝线步骤）、
  隐私页（Privacy, plainly.）、错误页、局限区（What the log
  cannot *show.*）同步 B 语言。紫色全站不用；无绿色、无渐变、
  无阴影、无卡片、无徽章；唯一形状是 pill 按钮（按压 scale .96）。
- 截图改为真实浏览器渲染：make_screenshots.py 用无头 Chromium
  截实际页面（锚点截图在 headless shell 中空白，详情/局限场景
  改为同组件独立页渲染，脚本内注明）。三张：overview 1600x1100、
  bench detail 1600x1420、empty 1600x1000，逐张打开检查（修详情
  底部截断、去掉 smooth-scroll）。移动端 390x844 总览+详情、
  隐私页、错误页均打开检查，无溢出。
- 视频重做：四幕真实渲染场景（总览/详情/空状态/局限）+ 新字幕，
  30.0s、1920x1080、静音；抽帧 3/12/21/27s 打开检查通过。
- DESIGN.md 重写为 v4 B 方向规范（YAML tokens 与 CSS 对应，
  解析通过）；README 截图说明更新为真实浏览器渲染。
- 验证：build_demo 判定与 v1 一致（3 plateau / 1 数据不足 /
  2 进步）；test_analysis/test_adapter/test_pages 全过（空状态
  标题断言同步新排版）；py_compile 全过；index.html 无紫色/
  渐变/阴影。本地 app 实测 /、/?demo=1、/privacy、/healthz、
  /auth/logout 200，未知路径 404，/auth/login 302 跳 Hevy 授权，
  错误 state 回调 400。未对外发布、未部署、未建仓库。

## v8 B 版材料对齐 + 部署复核 + 计划（2026-12-13，Mill 认可 B 版面）

- Mill 认可方向 B 高级极简版面（"这个版面还不错哦"）。三张 B 版
  真实截图逐张打开复核：总览「Three lifts have stopped moving.」
  + 发丝线列表（1600x1100）、卧推详情大数字/事实表/Why/Next
  session（1600x1420）、空状态「Connected. No workouts yet.」
  （1600x1000，含 mill0910 用户名，公开提交前建议换通用账号重截，
  已标注在 README/清单/审核材料）。
- 材料一致性修正：README 补第三张截图、scopes 改为"已注册 5 个、
  当前只读 workouts、待裁剪"（旧文案误称全部使用）、截图脚本说明
  改为真实 Chromium 渲染、docs 索引更新；SUBMISSION.md 补截图/
  视频引用与 B 界面说明；SUBMISSION_CHECKLIST.md 更新 B 批准、
  真实截图、demo-video-b-minimal.mp4，并新增"只有 Mill 能填"
  隐私字段清单；DEMO_SCRIPT.md 去旧 card/landing 语言，同步
  「What the log cannot show.」与只读 workouts 表述。旧引用 grep
  无命中（demo-video-draft/card/landing/What this data/Scopes used）。
- 新增 docs/INTEGRATION_REVIEW.md：审核申请逐字段预填（应用身份、
  功能描述、scopes 注册 vs 实际使用对照表、数据处理、评审测试
  步骤、素材），[Mill] 标注身份/账号/银行字段；建议申请前把
  scopes 裁剪到 read-workout。
- 新增 docs/PLAN.md：2026-12-16 开赛、12-16→27 部署窗口、
  12-28→01-03 真实数据验证、01-04→10 集成审核、01-11→14 提交
  （硬截止 2027-01-17 15:59 北京时间）、01-15→20 社区奖连接数
  窗口（计到 2027-01-20 15:59 北京时间）、01-20 公布、奖金
  30 天内欧元国际转账。每步标注 [Mill] 隐私/账号项。
- 部署包复核：render.yaml YAML 解析通过；build 命令 py_compile
  四个运行时模块；app 读 PORT、COOKIE_SECURE=1 生效、/healthz
  健康检查；B 改版仅渲染层，路由/env 不变，DEPLOY.md 已记录。
- 验证：test_analysis/test_adapter/test_pages 全过，py_compile
  全过；本地以部署同款命令 PORT=3199 COOKIE_SECURE=1 启动冒烟：
  /、/?demo=1、/privacy、/healthz、/auth/logout 200，未知路径
  404，/auth/login 302 跳 Hevy 授权（client_id/redirect/state
  正确），错误 state 回调 400，首页含 B 版结论句。secret grep
  仅 README 占位符，无真实凭据。未对外发布、未部署、未建仓库、
  未提交。

## v9 — 去淡字（2026-12-13，Mill 反馈）

- Mill 明确不喜欢淡淡的浅灰字体，要求层级靠字体族/字重/字号
  区分、文字保持深色可读。build_demo.py 三个文字层级 token
  改深：secondary #6E6E73→#2E3440、muted #86868B→#333A45、
  faint #A1A1A6→#3D4654；meta/status/判定/事实标签/图表标签/
  置信度/页脚改等宽字体（--mono）区分，正文 300 细字重改 400，
  图表端点标注改深色等宽，进步百分比加深至 #2F5D8A，
  not_enough_data 线色改 #3D4654。修 Connect Hevy 按钮文字被
  .bar-right>a 深色覆盖的问题（黑底白字恢复）。
- index.html 重建；三张截图与四幕视频场景真实 Chromium 重渲染，
  演示视频重做（demo-video-draft.mp4 与 demo-video-b-minimal.mp4
  同步，30.0s 1920×1080）；逐张打开检查：meta/判定/标签均为
  深色等宽，清晰可读，无淡字。
- 验证：test_analysis/test_adapter/test_pages 全过，py_compile
  全过，index.html 与 build_demo.py 旧淡灰色值 grep 零命中。
  DESIGN.md tokens 与说明同步更新。未对外发布。

## v10 开赛日复核（2026-12-16）

- 官方规则页与开发者站复读：截止/类别/评审/10 账号上限均无变化；
  开发者站 intake 现明确要求 live link + repo + 三张截图，
  repo 与截图已齐，live link 待 Vercel 部署（Mill 2026-12-15
  暂停手机验证，未重试）。
- Hevy 真实接口 structure-only 复查：HTTP 200，mill0910 仍
  0 条训练，内层字段映射仍未被真实数据验证。
- 验证：test_analysis/test_adapter/test_pages 全过；
  test_session 在装有 cryptography 的 venv 中全过（系统 python
  缺该依赖，requirements.txt 已声明）；py_compile 全过；
  本地冒烟 /、/?demo=1、/privacy、/healthz 均 200。
- docs/SUBMISSION_CHECKLIST.md 同步现状（Render→Vercel、
  repo 已完成、部署暂停标注），RULES_AND_DATES.md 追加复核。
