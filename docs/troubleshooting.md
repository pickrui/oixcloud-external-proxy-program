# 排错 / Troubleshooting

[中文](#中文) · [English](#english)

## 中文

### 快速检查

先打开菜单栏「工具 › 诊断…」

诊断会检查账户、节点、监听端口和 Surge 状态

菜单顶部会显示最近操作的进度或结果；失败提示说明出错阶段、原因和处理建议

HTTP 407 表示网络代理要求鉴权，请检查系统代理凭据；HTTP 403 也可能是网络拦截，先尝试备用网络；仅在提示登录失效时重新登录

提示「配置已写入，Surge 未自动切换」时，在 Surge 手动选择 oixCloud 配置并重载

自 v0.0.61 起，本地 Surge 配置复用最近取得的远端模板，减少重复等待；手动刷新节点同时清除模板缓存，注销也会清除缓存；「接入 Surge」直接访问本机配置服务，所有重试共用 60 秒等待预算；首次生成仍可能需要等待面板和订阅响应

### 常见问题

| 现象 | 处理 |
|---|---|
| 旧版无法更新或首次打开被拦截 | [从旧版迁移](#从旧版迁移) · [首次打开被拦截](#首次打开被拦截) |
| 看不到菜单栏图标 | 在本机图形会话运行 `oixcloud-external-proxy-program --tray`，并检查菜单栏是否隐藏了图标 |
| 提示未登录 | 打开「登录…」，使用 Access Token、邮箱密码或窗口提供的 Google 登录 |
| 切换团队后 Surge 规则变少 | 在「接入」页查看「生成规则」，对照[团队基础规则与团队订阅](configuration.md#团队订阅与-surge-规则) |
| Surge 没有流量 | 确认已接入 Surge、已选择节点，并开启 `Set as System Proxy` |
| 修改设置后没有变化 | 本地端口、局域网访问和鉴权在 [Helper 重启](#重启菜单栏程序)后生效<br>显示「重启后关闭」时旧监听可能仍然开放，确认新设置后再重新接入 Surge |
| 提示已有实例 | 托盘和 `--serve` 不能同时运行，停止其中一个 |
| Docker 返回 `401` | 检查 URL 和 `config.json` 中的 `lanAuth` 是否一致 |
| Docker 提示 `The volume is read only` 或设备数据目录权限不足 | 保留只读根文件系统，检查 [`/data` 挂载和运行用户](docker.md#只读文件系统与数据卷) |
| Docker 状态不健康 | 运行 `docker compose logs -f`，再检查 `curl http://127.0.0.1:6172/health` |

### 升级后本机订阅返回 503

先查看 `/list` 的响应正文和 `X-Oix-Error-Reason` 响应头，旧版可能只显示 `config unavailable`

请保留原配置、状态目录和数据卷，无需安装 OpenSurge

| 原因码 | 下一步 |
|---|---|
| `port_map_migration_pending` | 确认原设备已登记且能连接面板，再刷新订阅 |
| `port_map_unavailable` | 检查原设备密钥与缓存目录的读写权限 |
| `port_map_import_required` | 备份后按下方第 3 步导入旧映射<br>只适用于自动映射，配置中不能有 `listeners`，包括空数组 |

1. **先看登录和节点**：在菜单栏打开「工具 › 诊断…」，或在 Docker 中运行 `docker compose logs helper`；提示登录失效时用原账号重新登录，等节点加载后再刷新 `/list`
2. **要保留旧端口，不要先点「注销」**：注销会清除已保存的自动映射；也不要删除配置、状态目录或原 Docker 数据卷
3. **明确提示「需要导入旧版的端口映射」时**：先备份现有数据；从仍能提供原端口的旧版 Helper 在本机访问 `http://127.0.0.1:6172/clash`（端口按旧配置调整），保存为 `old-map.yaml`；在新版用原配置运行 `oixcloud-external-proxy-program --config <配置文件> --import-port-map old-map.yaml`，然后刷新 `/list` 核对节点和端口

使用官方 Compose 时，在原项目目录运行下面的导入命令，确保 UID 10001 能读取导出文件；不要在公开 issue 上传配置或 YAML，里面可能含有凭据

```sh
docker compose run --rm --no-deps -v "$PWD/old-map.yaml:/tmp/old-map.yaml:ro" helper \
  --config /config/config.json --bind 0.0.0.0 --import-port-map /tmp/old-map.yaml
```

### 手动创建的 Access Token 无法保存节点筛选

到网页「Access Token 管理」，将当前 Token 的「订阅配置」设为非主订阅地址，再返回 Helper 保存节点筛选

未绑定非主地址的 Token 不能自动创建客户端订阅；已绑定的 Token 可直接编辑对应地址，无需退出登录；若提示套餐不支持，请先在用户中心确认套餐

### 从旧版迁移

macOS 版从 v0.1.7 起改用项目自签名证书，v0.1.6 及更早版本的内置更新器和旧启动器无法验证新签名，请联网按原安装方式升级一次

右键点按菜单栏图标，选择「退出 oixCloud Helper」，**不要点「注销」**，否则会清除自动端口映射

保留原配置文件、设备标识和数据目录，自定义配置请沿用原路径

#### 使用启动器

1. [重新下载启动器 ZIP](https://github.com/pickrui/oixcloud-external-proxy-program/archive/refs/heads/main.zip) 并解压，双击新目录中的 `启动 oixCloud.command`，选择原来的「常驻启动」或「临时启动」
2. 检测到旧签名应用时，选「备份并继续」将旧应用移入 `~/Applications` 中的备份文件夹，若选择「保留旧应用」，只会启动新版命令，稍后可再次运行新版启动器完成迁移
3. 新版命令会在首次成功检查更新时安装完整应用，若「工具」菜单显示「已安装…，点击重启」，点按该项完成切换

启动器默认安装到 `~/.local/bin`，若 Surge 或脚本仍指定 `/usr/local/bin`，请按[手动安装](configuration.md#手动安装)更新原路径

#### 手动安装应用或独立命令

在苹果菜单「关于本机」查看系统和芯片，从[最新发行页](https://github.com/pickrui/oixcloud-external-proxy-program/releases/latest)选择对应文件

| 系统和芯片 | 应用 ZIP | 独立命令 |
|---|---|---|
| macOS 12–13 | `oixcloud-helper-legacy.zip` | `oixcloud-external-proxy-program-legacy` |
| macOS 14+ · Apple 芯片 | `oixcloud-helper-arm64.zip` | `oixcloud-external-proxy-program-arm64` |
| macOS 14+ · Intel | `oixcloud-helper-amd64.zip` | `oixcloud-external-proxy-program-amd64` |

在下载目录运行 `shasum -a 256 oixcloud-helper-arm64.zip`，将文件名换成实际下载的文件，与同一发行页 `SHA256SUMS` 中对应的摘要核对，**仅在一致时继续**

- 应用用户解压 ZIP，替换原来的 `oixCloud Helper.app` 并重新打开
- 只用独立命令时，替换原命令并保留文件名和执行权限，按原方式启动

#### 使用 Homebrew

在终端依次执行 `brew update` 和 `brew upgrade oixcloud-external-proxy-program`，使用 Homebrew 服务时再执行 `brew services restart oixcloud-external-proxy-program`，手动启动时按原方式重新打开即可，无需运行启动器

#### 升级后检查

- 右键点按菜单栏图标，在「工具」中确认版本为 v0.1.7 或更高，独立命令用户可加 `--version` 查看
- 令牌只保存在旧钥匙串时，请用原账户[重新登录](configuration.md#账户配置)，核对团队席位、节点和端口，映射端口变化时请重新「接入 Surge」

### 首次打开被拦截

Helper 使用项目自签名证书，未经 Apple 公证，请先看清警告中的文件名和原因

**提示「已损坏」「将损坏你的电脑」、检测到恶意软件或签名、清单、摘要校验失败时，请停止操作，不要强行打开**，保留原安装，从官方渠道重新下载，若仍然报错，请反馈文件名、版本和警告原文

仅当 macOS 提示「无法验证开发者」或「Apple 无法检查是否包含恶意软件」时，按以下步骤处理

1. 确认文件来自[本仓库的启动器 ZIP](https://github.com/pickrui/oixcloud-external-proxy-program/archive/refs/heads/main.zip) 或[官方发行页](https://github.com/pickrui/oixcloud-external-proxy-program/releases/latest)，且未经修改，来源不明请勿打开
   - 手动下载的发行文件请先[核对摘要](#手动安装应用或独立命令)，启动器 ZIP 不在发行校验表中
2. 双击 `启动 oixCloud.command` 或 `oixCloud Helper.app`，关闭警告，在一小时内打开相应设置
   - **macOS 13 及以上**　「系统设置 › 隐私与安全性」，向下滚动到「安全性」
   - **macOS 12**　「系统偏好设置 › 安全性与隐私 › 通用」
3. 核对文件名，只对刚确认过的文件点「仍要打开」，按提示验证身份，再点「打开」

若没有「仍要打开」，再次尝试打开文件后立即查看设置，受管理的 Mac 可能需要联系管理员

无需安装根证书、关闭 Gatekeeper 或移除隔离标记，详见 [Apple 官方说明](https://support.apple.com/zh-cn/102445)

如果仅缺少执行权限，确认脚本来源后在解压目录运行 `chmod +x "启动 oixCloud.command"`，再双击启动，若提示安装目录不可写，请检查 `~/.local/bin` 的权限，不要用管理员身份运行整个脚本

### 常驻启动提示添加启动项失败

重新下载仓库中的 `启动 oixCloud.command` 再选择常驻启动，仅更新程序二进制不会更新这个脚本

新版脚本会先生成并校验临时 plist，再原子替换本程序的启动项，避免直接覆盖只读旧文件导致权限错误；写入失败时保留原配置和正在运行的服务

如果仍提示 `permission denied`，请检查目录权限并反馈以下输出，可先隐藏用户名：

```bash
ls -ldOe "$HOME/Library/LaunchAgents" "$HOME/Library/LaunchAgents/com.oixcloud.external-proxy-program.tray.plist"
```

不要通过 `sudo` 运行整个启动脚本，也不要递归修改 `Library` 下其他文件的权限

### 启动项存在，但常驻程序没有运行

新版脚本会在加载前重新启用本程序的启动项，检查菜单栏日志是否可写，并检查加载、启动命令的返回值；只有连续两次检测到同一个存活进程才提示启动成功

如果进程启动后立即退出，脚本会记录运行状态和最近退出码，而不是仅凭启动项存在就提示成功；这项检查不代表账号登录或代理连接已经就绪

重新下载当前启动脚本后复测，如仍失败，请提供以下状态输出，以及启动脚本日志和菜单栏日志中对应时间的错误行，先隐藏账号、凭据与用户名：

```bash
launchctl print "gui/$(id -u)/com.oixcloud.external-proxy-program.tray" | awk '/^[[:space:]]*(state|pid|last exit code|last terminating signal) = /'
```

如果日志显示路径不可写，检查 `~/Library/Logs/oixcloud/` 及其中 `com.oixcloud.external-proxy-program.tray.log` 的权限；不要通过 `sudo` 运行整个启动脚本

### 更新失败

v0.1.6 或更早版本请先[从旧版迁移](#从旧版迁移)，其余版本先按安装方式排查

#### Homebrew 更新失败

- **索引或版本信息读取失败**　检查网络和安装来源，用安装 Helper 的那套 Homebrew 运行 `brew update`，再核对[安装版本与服务](#homebrew-重启没有生效)<br>提示已锁定版本时，先确认是否需要保留锁定
- **版本信息已变化**　重新选择「工具 › 检查更新」，确认新的目标版本，若 Homebrew 已完成安装，选择「立即重启」
- **安装路径、签名或版本校验失败**　保留当前进程，检查 Homebrew 的安装目录和链接<br>磁盘上的版本可能已经改变，Helper 不会替 Homebrew 回滚，修复安装后重新检查更新，校验通过前不要强制重启服务

从 v0.1.10 之前的 Homebrew 版本升级，请按[终端更新步骤](configuration.md#从终端更新)操作

#### 启动器或手动安装

- **检查版本失败**　检查网络后重新选择「工具 › 检查更新」
- **下载或安装失败**　先按错误提示排查，再点更新窗口或弹窗里的「重试」，已关闭窗口时选「工具 › 更新…」
- **已取消下载**　在「工具」选择「已取消更新，重新下载…」

内置更新器会验证同一版本的 `SHA256SUMS` 和 `SHA256SUMS.sig`、文件摘要、固定签名证书及版本号<br>校验失败时保留原安装，检查下载来源，不要降低系统安全设置，启动器用户还可重新运行新版 `启动 oixCloud.command`

若 GitHub API 匿名配额耗尽或 API 暂不可用，当前启动脚本会改从官方发布页读取稳定版本，并下载同一版本的 `SHA256SUMS`；二进制仍需通过摘要、固定证书和版本号校验，不需要在脚本中填写 GitHub Token

发布页或校验清单也无法获取时，脚本保留原有本地缓存/已安装命令的回退行为；首次安装且没有本地程序时会明确失败

### 日志

| 日志 | 路径 |
|---|---|
| 启动器或助手启动项 | `~/Library/Logs/oixcloud/com.oixcloud.external-proxy-program.tray.log` |
| Homebrew 服务 | `$(brew --prefix)/var/log/oixcloud-external-proxy-program.log` |
| 手动命令行启动 | 当前终端的标准输出与错误输出 |
| 启动脚本 | 脚本同目录的 `oixcloud-external-proxy-program.log` |
| Surge 拉起的节点进程 | Surge 日志中搜索 `oixcloud-external-proxy-program` |
| macOS 崩溃报告 | `~/Library/Logs/DiagnosticReports/` |

反馈问题时附上：

```bash
oixcloud-external-proxy-program --version
```

不要公开 Access Token、邮箱密码或局域网鉴权密码

### macOS 连接诊断

macOS「诊断…」还会显示 IPv4 / IPv6 出口选择、面板取节点耗时和本机服务状态，并检测运行中的节点连接

单节点模式检测当前节点，逐节点模式按端口顺序抽检最多 5 个映射，最多同时检测 3 个；不需要先选中「当前节点」

报告分别记录新 DNS 查询、隧道建立（含 TLS/ECH）、首次 HTTP 往返的耗时和失败类别，再通过映射实际使用的 SOCKS5 或 HTTP 端口完成一次代理请求，区分端口未监听、代理协商失败、超时及 HTTP 错误响应

窗口会显示检查进度，完成后可拷贝报告

连接测试使用 `http://cp.cloudflare.com/generate_204`，仅完整的 HTTP 204 响应视为成功

节点检测使用独立 DNS 缓存和新的代理流，TCP 不复用旧隧道，HTTP/3 可能复用既有 QUIC 会话；不切换节点或修改 Surge 配置

本机代理测试沿用当前监听协议和鉴权设置

面板取节点可能使用缓存，报告中的耗时不等同于实时网络延迟

HTTP 抽检不覆盖 UDP、所有节点或所有网站；测试目标失败本身不能确认节点全部故障

若节点检测成功而本机代理失败，应检查监听与映射；两者成功但 Surge 仍全红，应核对 Surge 当前配置、端口和测试 URL，并提供发生时间及同期 `[Network]` 日志

只排查某个节点时，可在「节点」页右键选择「检测此节点」或「检测此端口」，再查看该行的「查看连接」或「查看异常」<br>单端口模式检测其他节点时会跳过本机代理测试

### 网络与 DNS 诊断

从 v0.0.46 开始，main 和 Legacy 会将网络失败写入 `[Network]` 日志

- `stage=select`：出口选择失败，查看 `reason` 和 `route`
- `stage=bind`：网卡查询或绑定失败，查看 `operation`、`errno` 和 `route`
- `stage=query`：DNS 解析过程失败，查看 `operation`、错误码及 `elapsed_ms`

当前 macOS 主版、Legacy 和 Linux 共用托管节点解析流程，日志用 `oix DNS` 标识服务，`transport=dot` 和 `transport=doh` 表示加密查询

恢复时可并行尝试 `transport=plain`，即 TCP 1053，**此路径的查询有签名，但未经加密**，网络路径上可见节点域名和设备 DNS 标识，即使加密查询最终成功，也可能已经发出此请求<br>使用该路径得到的地址最多缓存 30 秒，过期后不会给新请求复用

`operation=bootstrap` 指解析 DNS 服务器自身的地址，`connect` 指建立 TCP 连接，`handshake` 指 TLS 握手，`lookup` 指整次查询超时

某一路失败时，先核对其他路径和实际连接结果

macOS「工具 › 诊断…」报告的 `managed_dns` 行记录进程内统计，查看 `last_path` 和 `last_elapsed_ms` 了解最近完成的查询<br>原服务器加密路径为 `named_encrypted`，恢复地址加密路径为 `recovered_encrypted`，使用 TCP 1053 结果时为 `domestic_tcp`，没有可报告路径时为 `none`

缓存命中单独计数，`recovery_remaining_seconds` 是恢复地址记录的剩余有效期

保持出现问题时的 Surge 系统代理、增强模式与配置，复现一次失败，并附上版本、失败时间及附近完整的 `[Network]` 和 DNS 错误日志

菜单栏日志通常为 `~/Library/Logs/oixcloud/com.oixcloud.external-proxy-program.tray.log`，Homebrew 服务日志为 `$(brew --prefix)/var/log/oixcloud-external-proxy-program.log`；Docker 使用 `docker compose logs --tail=200`，由 Surge 拉起时查看对应进程日志

新增诊断省略签名查询名、凭据和实际节点地址；分享其他日志时仍需检查并遮盖 Access Token、密码和私人节点信息，保留阶段、错误码及路由状态

### 订阅响应格式异常

当前版本会自动尝试备用域名，并在每次请求结束后释放会话；格式异常本身不能证明网络被劫持

若持续失败，请提供发生时间与附近的 `[Panel] endpoint=managed_config` 日志，日志使用固定原因码、域名序号、网络路径、HTTP 状态、响应类型、字节数和耗时，不包含 token、URL、正文或节点信息

域名序号按 `apiDomains` 配置顺序，从 1 开始；0 表示整条直连或代理路径超时

### Homebrew 重启没有生效

在「工具」中核对正在运行的版本<br>`--version` 只显示所选磁盘文件的版本，`--action status` 可查询当前用户的运行实例

若显示「已安装 v…，点击重启」，先完成登录、编辑或结算，再点该项，相同版本的配方修订可能只在 Homebrew 中显示后缀，例如 `_1`

使用安装 Helper 的那套 Homebrew 核对路径、版本和服务状态

```bash
brew --prefix
brew list --versions oixcloud-external-proxy-program
brew services info oixcloud-external-proxy-program
launchctl list | awk '$3 == "sh.brew.oixcloud-external-proxy-program" || $3 == "homebrew.mxcl.oixcloud-external-proxy-program" || $3 == "com.oixcloud.external-proxy-program.tray"'
```

Homebrew 新版对应 `sh.brew.oixcloud-external-proxy-program`，旧版对应 `homebrew.mxcl.oixcloud-external-proxy-program`；启动器和旧版菜单栏创建的独立启动项对应 `com.oixcloud.external-proxy-program.tray`

如果运行的是独立启动项或手动副本，`brew services restart` 无法重启它

决定改用 Homebrew 服务时，先确认安装可用，退出手动副本，按需用启动器的「卸载自动启动」移除原登录项，再运行以下命令

```bash
brew update
brew upgrade oixcloud-external-proxy-program
brew services restart oixcloud-external-proxy-program
```

不要用 `sudo brew services` 运行菜单栏程序；检查 `$(brew --prefix)/var/log/oixcloud-external-proxy-program.log` 中是否仍提示已有实例或端口被占用

### 文件与文件夹权限中出现多个同名项目

同名权限项本身不能证明有多个 Helper 同时运行；先核对是否曾从 Homebrew、启动器及不同下载目录运行程序，并固定使用一种安装方式

更新不会自动清除系统已保存的权限项，不需要为此重置所有应用的隐私权限；若固定安装方式后仍不断新增，请反馈 macOS 版本、Helper 版本、安装方式及程序路径，路径中的用户名可隐藏

### 重启菜单栏程序

已通过 Homebrew 服务启动且安装校验正常时，可执行 `brew services restart oixcloud-external-proxy-program`，手动运行的程序请退出后按原方式重新打开

更新校验失败时先[排查安装](#更新失败)，避免强制停止仍可用的进程

以下命令仅适用于已加载的独立启动项：

```bash
launchctl kickstart -k "gui/$(id -u)/com.oixcloud.external-proxy-program.tray"
```

### 重新安装

启动器安装的版本可重新运行 `启动 oixCloud.command`，脚本会检查版本并按需更新或安装

Homebrew 安装请运行 `brew reinstall oixcloud-external-proxy-program`；由 Homebrew 服务运行时，完成后再运行 `brew services restart oixcloud-external-proxy-program`

macOS 12、13 使用 legacy 通用版，该版本尚未经过充分实机测试；macOS 11 不再受支持

legacy 版 v0.0.31–v0.0.52 启动时可能弹出「需要代理认证」，指向 127.0.0.1 的随机端口；该端口是 Helper 内部的直连服务，点「以后」不影响使用；v0.0.53 起不再弹出

## English

### Quick check

Open "Tools > Diagnostics…" from the menu bar first

Diagnostics checks the account, nodes, listeners, and Surge status

The top of the menu shows the latest action's progress or result; failures explain the step, cause, and suggested next action

HTTP 407 means the network proxy requires authentication: check its credentials. HTTP 403 can also come from network filtering, so try another network first; sign in again when the helper reports an expired sign-in

If the helper says the config was written but Surge did not switch, select the oixCloud profile in Surge and reload it

From v0.0.61, local Surge profiles reuse the last valid remote template to avoid repeated waits. Refreshing nodes manually or signing out clears this cache. Apply in Surge reads directly from the local config service, with one 60-second budget shared by all retries. The first profile may still need to wait for the panel and subscription

### Common issues

| Symptom | Action |
|---|---|
| Cannot update or open Helper | [Migrate from older versions](#migrating-from-older-versions) · [First launch blocked](#if-macos-blocks-the-first-launch) |
| No menu bar icon | Run `oixcloud-external-proxy-program --tray` in a local graphical session and check whether the menu bar hid the icon |
| Logged out | Open "Sign in…" and use an Access Token, email/password, or Google sign-in when offered |
| Fewer Surge rules after switching to a team | Check Setup → Rules to apply and compare [Team base rules and Team subscription](configuration.md#team-subscriptions-and-surge-rules) |
| No traffic in Surge | Confirm the profile is connected, a node is selected, and `Set as System Proxy` is enabled |
| Settings did not change | Local port, LAN access and authentication changes take effect after [restarting Helper](#restart-the-menu-bar-app). An **off after restart** label means the old listener may still be active. Verify settings before reapplying in Surge. |
| Another instance is running | The tray and `--serve` cannot run together; stop one of them |
| Docker returns `401` | Match the URL credentials with `lanAuth` in `config.json` |
| Docker reports `The volume is read only` or device storage access denied | Keep the root filesystem read-only and check [the `/data` mount and container user](docker.md#read-only-filesystem-and-data-volume) |
| Docker is unhealthy | Run `docker compose logs -f`, then check `curl http://127.0.0.1:6172/health` |

### Local subscription returns 503 after an upgrade

Check the response body and the `X-Oix-Error-Reason` header from `/list`. Older versions may only show `config unavailable`. Keep the original configuration, state directory and data volume. OpenSurge is optional.

| Reason | Next step |
|---|---|
| `port_map_migration_pending` | Confirm that the original device is registered and can reach the panel, then refresh the subscription. |
| `port_map_unavailable` | Check access to the original device key and the cache directory. |
| `port_map_import_required` | Back up your data and follow step 3 below. Import requires automatic mapping with no `listeners` field, even an empty array. |

1. **Check sign-in and nodes first**: open **Tools > Diagnostics…** on macOS, or run `docker compose logs helper` on Docker. If sign-in has expired, sign in again with the same account, wait for nodes to load, and refresh `/list`.
2. **To keep the old ports, do not sign out first**: signing out clears saved automatic port assignments. Keep the configuration, state directory, and original Docker volume.
3. **If the message explicitly asks you to import old port assignments**, back up the existing data. From an old Helper that still serves the original ports, open `http://127.0.0.1:6172/clash` locally (use its configured port) and save it as `old-map.yaml`. Run `oixcloud-external-proxy-program --config <config-file> --import-port-map old-map.yaml` with the new Helper and the original config, then refresh `/list` and check the node ports.

With the official Compose deployment, run this import from the original project directory. UID 10001 must be able to read the export. Do not upload the config or YAML to a public issue: they may contain credentials.

```sh
docker compose run --rm --no-deps -v "$PWD/old-map.yaml:/tmp/old-map.yaml:ro" helper \
  --config /config/config.json --bind 0.0.0.0 --import-port-map /tmp/old-map.yaml
```

### Cannot save node filters with a manually created Access Token

On the website, open Access Token Management and set the current token's Subscription Configuration to a non-primary subscription URL, then return to the Helper and save the node filter

An unbound token cannot automatically create a client subscription. A bound token can edit its subscription without signing out. If the message says your plan does not support node filters, check your plan in the user center

### Migrating from older versions

Helper for macOS switched to a self-signed certificate in v0.1.7. The updater and launcher from v0.1.6 or earlier cannot verify it. Connect to the internet and upgrade once using your original installation method.

Right-click the menu bar icon and choose “Quit oixCloud Helper”. **Do not choose “Sign out”.** Signing out clears automatic port assignments. Keep your configuration, device ID and data directory. Keep the same path for custom configuration files.

#### Using the launcher

1. [Download a fresh launcher ZIP](https://github.com/pickrui/oixcloud-external-proxy-program/archive/refs/heads/main.zip) and extract it. Double-click `启动 oixCloud.command` in the new folder. Select your usual mode, 常驻启动 (persistent) or 临时启动 (temporary).
2. If the old signed app is detected, choose “备份并继续” (Back up and continue) to move it to a backup folder in `~/Applications`. Choosing “保留旧应用” (Keep old app) starts only the new command. Run the new launcher again later to finish migrating.
3. The command installs the full app on its first successful update check. If Tools shows “Installed … — click to restart”, click it to finish switching.

The launcher installs in `~/.local/bin` by default. If Surge or a script still points to `/usr/local/bin`, follow [Manual installation](configuration.md#manual-installation) to update that path.

#### Manually installed app or standalone command

Check your system and chip in Apple menu > About This Mac. Choose the matching file from the [latest release](https://github.com/pickrui/oixcloud-external-proxy-program/releases/latest).

| System and chip | App ZIP | Standalone command |
|---|---|---|
| macOS 12–13 | `oixcloud-helper-legacy.zip` | `oixcloud-external-proxy-program-legacy` |
| macOS 14+ · Apple silicon | `oixcloud-helper-arm64.zip` | `oixcloud-external-proxy-program-arm64` |
| macOS 14+ · Intel | `oixcloud-helper-amd64.zip` | `oixcloud-external-proxy-program-amd64` |

Run `shasum -a 256 oixcloud-helper-arm64.zip` in the download folder using the actual filename. Compare the result with the entry in `SHA256SUMS` from the same release. **Continue only if they match.**

- For the app, extract the ZIP, replace the original `oixCloud Helper.app` and reopen it.
- For the standalone command, replace the executable, keeping its name and execute permissions. Start it as usual.

#### Using Homebrew

Run `brew update`, then `brew upgrade oixcloud-external-proxy-program`. If you use Homebrew services, run `brew services restart oixcloud-external-proxy-program`. Otherwise reopen Helper as usual. You do not need the launcher.

#### After upgrading

- Right-click the menu bar icon and check that Tools shows v0.1.7 or later. For standalone commands, use `--version`.
- If your token was stored only in the old Keychain, [sign in again](configuration.md#account-configuration) with the same account. Check your team seat, nodes and ports. If the mapped ports changed, choose “Apply in Surge” again.

### If macOS blocks the first launch

Helper is self-signed and has not been notarized by Apple. Check the filename and the reason in the alert.

**Stop if macOS says the file is damaged, will damage your computer or contains malware, or if a signature, manifest or checksum check fails. Do not force the file open.** Keep your existing installation and download a fresh copy from the official source. If the warning persists, report the filename, version and exact warning.

Use these steps only if macOS cannot verify the developer or Apple cannot check the file for malicious software.

1. Confirm that the file came from [this repository’s launcher ZIP](https://github.com/pickrui/oixcloud-external-proxy-program/archive/refs/heads/main.zip) or the [official release page](https://github.com/pickrui/oixcloud-external-proxy-program/releases/latest) and has not been modified. Do not open it if you are unsure.
   - [Verify the checksum](#manually-installed-app-or-standalone-command) for manually downloaded release files. The launcher ZIP is not listed in the release checksums.
2. Double-click `启动 oixCloud.command` or `oixCloud Helper.app`, dismiss the alert and open the appropriate settings within an hour.
   - **macOS 13 or later** — Go to System Settings > Privacy & Security and scroll down to Security.
   - **macOS 12** — Go to System Preferences > Security & Privacy > General.
3. Check the filename. Click **Open Anyway** only for the file you verified. Authenticate if prompted, then click **Open**.

If **Open Anyway** is missing, try opening the file again and check the settings immediately. On a managed Mac, contact your administrator if this option is restricted.

Leave Gatekeeper and quarantine flags in place. No root certificate is required. See [Apple’s guidance](https://support.apple.com/en-us/102445).

If only the executable permission is missing, confirm the source and run `chmod +x "启动 oixCloud.command"` in the extracted folder, then double-click the launcher. If it cannot write to the install directory, check permissions on `~/.local/bin`. Do not run the entire launcher as an administrator.

### Persistent startup cannot add the login item

Download the current `启动 oixCloud.command` from this repository and select persistent startup again; updating the binary alone does not update this launcher

The launcher validates a temporary plist and atomically replaces its own launch agent, including a read-only old plist. A failed write preserves the existing configuration and running service

If `permission denied` remains, inspect the directory permissions and include this output in the issue, with your username redacted if preferred:

```bash
ls -ldOe "$HOME/Library/LaunchAgents" "$HOME/Library/LaunchAgents/com.oixcloud.external-proxy-program.tray.plist"
```

Do not run the entire launcher with `sudo` or recursively change permissions on unrelated files in `Library`

### Login item exists but the persistent process is not running

The current launcher re-enables its own service before loading it, checks that the tray log is writable, and checks load/start command results. Startup is reported only after two samples show the same live process

A process that exits immediately produces a service state and last exit code instead of a success notification. A running process does not imply that account login or upstream connectivity is ready

Download the current launcher and retry. If it still fails, include this output and the relevant error lines at that time from the launcher and tray logs, with account data, credentials, and usernames redacted:

```bash
launchctl print "gui/$(id -u)/com.oixcloud.external-proxy-program.tray" | awk '/^[[:space:]]*(state|pid|last exit code|last terminating signal) = /'
```

For an unwritable log, inspect `~/Library/Logs/oixcloud/` and its `com.oixcloud.external-proxy-program.tray.log`. Do not run the entire launcher with `sudo`

### Update failure

For v0.1.6 or earlier, [migrate first](#migrating-from-older-versions). For newer versions, follow the steps for your installation.

#### Homebrew update failure

- **Index or version information unavailable** — Check connectivity and the installation source. Run `brew update` with the Homebrew installation that owns Helper, then [check versions and services](#homebrew-restart-has-no-effect). If the formula is pinned, confirm whether you need to keep the pin.
- **Version information changed** — Choose **Tools › Check for updates** again and review the new target. If Homebrew already installed it, choose **Restart now**.
- **Path, signature or version check failed** — Keep the running process and check the Homebrew installation directory and links. The version on disk may already have changed. Helper does not roll back a Homebrew upgrade. Repair the installation and check again before restarting the service.

For Homebrew installations of Helper older than v0.1.10, [update in Terminal](configuration.md#update-in-terminal).

#### Launcher or manual installation

- **Version check failed** — Check your connection and choose **Tools › Check for updates** again.
- **Download or installation failed** — Resolve the reported issue and click **Retry** in the update window or alert. If you closed it, choose **Tools › Update…**.
- **Download cancelled** — Choose **Tools › Update cancelled — download again…**.

The built-in updater checks the matching `SHA256SUMS` and `SHA256SUMS.sig`, file digest, pinned signing certificate and exact version. If verification fails, keep the existing installation, check the source and leave security settings unchanged. Launcher users can also run the latest `启动 oixCloud.command` again.

If the GitHub API is rate-limited or unavailable, the current launcher reads the stable tag from the official release page and downloads that tag's `SHA256SUMS`. The binary must still pass checksum, pinned certificate, and exact-version verification; no GitHub token is needed in the launcher

If the release page or checksum manifest is also unavailable, the existing local-cache/installed-command fallback remains. A first installation without a local binary fails explicitly

### Logs

| Log | Path |
|---|---|
| Launcher/helper login item | `~/Library/Logs/oixcloud/com.oixcloud.external-proxy-program.tray.log` |
| Homebrew service | `$(brew --prefix)/var/log/oixcloud-external-proxy-program.log` |
| Manual CLI launch | Standard output and error in the current terminal |
| Launcher | `oixcloud-external-proxy-program.log` beside the launcher |
| Node processes started by Surge | Search for `oixcloud-external-proxy-program` in Surge logs |
| macOS crash reports | `~/Library/Logs/DiagnosticReports/` |

Include this output when reporting an issue:

```bash
oixcloud-external-proxy-program --version
```

Never publish an Access Token, email password, or LAN authentication password

### macOS connection diagnostics

Tools > Diagnostics… reports IPv4/IPv6 egress selection, node-fetch timing and local service status, and probes active node connections

Single-port mode tests the current node. Port-mapping mode samples up to five active mappings in port order, with up to three concurrent probes; no current-node selection is needed

Each sample measures a fresh DNS query, tunnel establishment including TLS/ECH, and the first HTTP round trip, then sends a request through the actual SOCKS5 or HTTP listener using its current authentication settings

The window shows progress and lets you copy the completed report. Only a complete HTTP 204 response from `http://cp.cloudflare.com/generate_204` counts as success

Probes use an independent DNS cache and fresh proxy streams. TCP does not reuse an old tunnel; HTTP/3 may reuse an existing QUIC session. The helper does not switch nodes or change the Surge profile

Node fetching may use cached results, so its timing is not a live latency measurement. HTTP samples do not test UDP, every node, or every website; one failed test target does not establish that all nodes are down

If node probes pass but the local proxy fails, inspect listeners and mappings. If both pass while Surge stays red, check its active profile, ports and test URL, and include the failure time and matching `[Network]` logs

To isolate one issue, right-click a row in **Nodes** and choose **Test node** or **Test port**. Use **View connections** or **View issues** for that row. In single-port mode, testing a node other than the active one skips the local proxy check.

### Network and DNS diagnostics

Starting with v0.0.46, both main and Legacy emit network failures with a `[Network]` prefix

- `stage=select`: egress selection failed; inspect `reason` and `route`
- `stage=bind`: interface lookup or binding failed; inspect `operation`, `errno`, and `route`
- `stage=query`: DNS resolution failed; inspect `operation`, the error code, and `elapsed_ms`

Current macOS, Legacy and Linux builds share managed node resolution. Logs identify the resolver as `oix DNS`. The transports `dot` and `doh` are encrypted. Recovery may also try `transport=plain` over TCP 1053 in parallel. **This query is signed but travels in cleartext.** The network can see the node name and device DNS identifier even if an encrypted query ultimately succeeds. Helper caches results from that path for at most 30 seconds and never serves them to new requests after expiry.

The `operation` field identifies resolver address discovery (`bootstrap`), TCP connection setup (`connect`), TLS negotiation (`handshake`) or the overall deadline (`lookup`). If one attempt fails, check the other paths and the actual connection result.

On macOS, **Tools › Diagnostics…** includes process statistics on the `managed_dns` line. Check `last_path` and `last_elapsed_ms` for the latest completed lookup. The path can be `named_encrypted` for the original resolver, `recovered_encrypted` for an encrypted connection to a recovery address, `domestic_tcp` when the result uses TCP 1053, or `none` when no path is available. Cache hits are counted separately. The `recovery_remaining_seconds` field measures the remaining lifetime of the recovery address record.

Keep the Surge system proxy, enhanced mode, and configuration that reproduce the issue. Reproduce one failure and include the application, macOS, and Surge versions, the failure time, and surrounding `[Network]` and DNS error lines

The menu bar log is normally `~/Library/Logs/oixcloud/com.oixcloud.external-proxy-program.tray.log`. Homebrew services log to `$(brew --prefix)/var/log/oixcloud-external-proxy-program.log`. For Docker, run `docker compose logs --tail=200`; for processes started by Surge, check the corresponding process log

New diagnostics omit signed query names, credentials, and actual node addresses. Before sharing other logs, redact Access Tokens, passwords, and private node details while preserving stages, error codes, and route state

### Unexpected subscription response format

The helper automatically tries the backup domain and releases each request session when finished. An unexpected format alone does not establish network interception.

If failures persist, provide the time and nearby `[Panel] endpoint=managed_config` logs. They contain fixed reason codes, domain indexes, network routes, HTTP status, content type, byte counts and timing, without tokens, URLs, response bodies or node details.

Domain indexes follow the `apiDomains` configuration order, starting at 1; index 0 identifies a whole-route timeout.

### Homebrew restart has no effect

Check the running version under **Tools**. `--version` reports the file on disk. `--action status` queries your running instance. If **Installed v… — click to restart** appears, finish signing in, editing or checking out, then click it. A formula revision such as `_1` may only appear in Homebrew.

Use the Homebrew installation that owns Helper to check its prefix, version and service.

```bash
brew --prefix
brew list --versions oixcloud-external-proxy-program
brew services info oixcloud-external-proxy-program
launchctl list | awk '$3 == "sh.brew.oixcloud-external-proxy-program" || $3 == "homebrew.mxcl.oixcloud-external-proxy-program" || $3 == "com.oixcloud.external-proxy-program.tray"'
```

Current Homebrew uses `sh.brew.oixcloud-external-proxy-program`, while older versions use `homebrew.mxcl.oixcloud-external-proxy-program`; the launcher and older menu bar versions use the independent `com.oixcloud.external-proxy-program.tray` job

`brew services restart` cannot restart an independent job or a manually started copy. To switch to a Homebrew service, verify the installation first. Quit the manual copy and remove any launcher login item using Remove Autostart. Then run the following commands.

```bash
brew update
brew upgrade oixcloud-external-proxy-program
brew services restart oixcloud-external-proxy-program
```

Do not use `sudo brew services` for the menu bar app. Check `$(brew --prefix)/var/log/oixcloud-external-proxy-program.log` for another instance or an occupied port

### Duplicate entries in Files and Folders permissions

Identically named permission entries alone do not prove that multiple Helpers are running. Check whether the program has been run through Homebrew, the launcher, or different download directories, and keep one installation method

Updating does not automatically remove permissions already stored by macOS. There is no need to reset every app's privacy permissions. If new entries keep appearing with one installation method, report the macOS version, Helper version, installation method, and executable path; redact your username if needed

### Restart the menu bar app

If Helper runs as a verified Homebrew service, use `brew services restart oixcloud-external-proxy-program`. For a manual launch, quit and reopen it the same way. If verification failed, [check the installation](#update-failure) before stopping the working process.

The following command applies only to a loaded independent login item:

```bash
launchctl kickstart -k "gui/$(id -u)/com.oixcloud.external-proxy-program.tray"
```

### Reinstall

For launcher installations, run `启动 oixCloud.command` again to check the version and update or install as needed

For Homebrew installations, run `brew reinstall oixcloud-external-proxy-program`, followed by `brew services restart oixcloud-external-proxy-program` if managed as a Homebrew service

macOS 12 and 13 use the universal legacy build, which has not been fully tested on physical hardware. macOS 11 is no longer supported

Legacy v0.0.31–v0.0.52 may show "Proxy Authentication Required" for a random 127.0.0.1 port at launch. The port is Helper's internal direct service; choosing "Not Now" does not affect anything. The prompt no longer appears from v0.0.53
