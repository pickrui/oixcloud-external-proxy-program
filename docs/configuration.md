# 配置参考 / Configuration

[中文](#中文) · [English](#english)

## 中文

### 协议版本与传输选择

v0.0.43 起支持新版加密传输协议；请先更新服务端，再刷新助手订阅，原有 ECH 密钥和证书可继续使用

传输省略时使用 TCP，`auto` 允许 HTTP/3 与 TCP 竞速，`h3` 仅使用 HTTP/3；v6 要求 Identity v2、ECH 和证书验证，不接受旧身份版本或 Legacy 回退

TCP TLS 握手被对端重置或关闭时，约 300 毫秒后换新连接重试一次；重试发生在代理鉴权和业务数据发送前，计入原有拨号时限，不重放已发送的请求，证书错误、TLS 告警、超时和取消不触发此重试，HTTP/3 保持原有行为

### Homebrew 安装

通过 Homebrew tap 安装：

```bash
brew tap pickrui/oixcloud-external-proxy-program https://github.com/pickrui/oixcloud-external-proxy-program
brew install oixcloud-external-proxy-program
```

安装后也可使用命令别名 `oixcloud-helper`

**使用服务还是手动运行？** 首次使用服务前，先退出手动启动的 Helper，曾用启动器安装常驻启动的用户，请先在启动器中选择「卸载自动启动」

服务使用默认配置路径，需要自定义配置时，改用 `oixcloud-helper --tray --config /绝对路径/config.json` 手动启动，避免同时运行两个实例

使用默认配置时，用以下命令启动 Homebrew 服务

```bash
brew services start oixcloud-external-proxy-program
```

停止后台服务：

```bash
brew services stop oixcloud-external-proxy-program
```

#### 从菜单更新 Homebrew 版本

1. 右键点按菜单栏图标，选择「工具 › 检查更新」<br>从 Helper v0.1.10 起，只有主动检查时才会刷新 Homebrew 索引，检查可发现版本号相同的配方修订
2. 核对版本，点「立即更新」交给 Homebrew 安装，或选「稍后」，如果 Homebrew 已经装好新版，点「立即重启」即可<br>确认后请等待验证完成，安装期间不能取消
3. Helper 会验证安装位置、签名和版本，空闲时会自动重启<br>若需等待，先完成登录或结算，保存固定端口和节点筛选修改，离开商店，再点「工具 › 已安装 v…，点击重启」
4. 重启后在「工具」查看当前版本，并测试一个节点<br>原来使用服务的继续使用原启动项，手动运行的保留端口和配置路径<br>遇到[更新失败](troubleshooting.md#更新失败)或[重启后仍在运行旧版](troubleshooting.md#homebrew-重启没有生效)时，请先核对安装来源

#### 从终端更新

从早于 v0.1.10 的 Helper 升级，或需要在终端更新时，依次运行

```bash
brew update
brew upgrade oixcloud-external-proxy-program
```

升级成功后，支持菜单更新的版本可重新「检查更新」并选「立即重启」，较早的版本按原启动方式重启

- **Homebrew 服务**　运行 `brew services restart oixcloud-external-proxy-program`
- **手动启动**　退出 Helper，用原命令和配置路径重新打开，`brew services` 只管理 Homebrew 服务

### 手动安装

`启动 oixCloud.command` 已包含下载、签名校验、安装和启动流程，通常无需手动安装

在下载并解压的仓库目录中，通过命令行安装并临时启动：

```bash
OIX_LAUNCH_MODE=temporary zsh "./启动 oixCloud.command"
```

启动器会选择匹配系统与架构的产物并执行校验；macOS 12、13 使用 legacy 通用版，macOS 14 及以上按架构选择，macOS 11 不受支持

默认安装到 `~/.local/bin`，无需管理员权限，不会修改 shell 配置或覆盖旧的系统命令，重新选择「常驻启动」会让原登录项使用新路径

如果终端找不到命令或仍在运行旧版，请在本页示例中使用完整路径

```bash
"$HOME/.local/bin/oixcloud-external-proxy-program" --tray
```

旧脚本或 Surge 配置如果固定使用 `/usr/local/bin`，可改为用户命令的绝对路径，或在解压目录中运行以下命令更新系统版，仅在目录不可写时请求管理员权限，Homebrew 用户请用 `brew upgrade oixcloud-external-proxy-program`

```bash
OIX_INSTALL_SCOPE=system zsh "./启动 oixCloud.command"
```

从 v0.1.5 起，个人账户用 `~/.local/bin` 下的独立命令运行 `--serve --mode single` 时，生成的 Surge 配置默认使用该命令的完整路径

如果在 `config.json` 中指定了 `helperPath`，则优先使用该路径，删除此项即可恢复默认行为

### 账户配置

在菜单栏「登录…」选择 Access Token 或邮箱密码登录；窗口提供「使用 Google 登录」时，也可通过浏览器登录，Google 登录仅限已注册账号

配置文件位于：

```text
~/.config/oixcloud-external-proxy-program/config.json
```

最小配置：

```json
{ "accessToken": "你的 Access Token" }
```

获取节点时，Helper 会自动登记当前设备，在 macOS 登录窗口使用邮箱和密码登录后，Helper 保存换取的令牌

Docker 的配置文件以只读方式挂载，Helper 不会把其中的密码改写成令牌

macOS 新版将登录令牌和设备密钥保存在 `~/Library/Application Support/oixCloud Helper/Credentials`，目录权限为 `0700`，文件权限为 `0600`，同一用户下的其他进程也可能读取，请勿分享或同步该目录

macOS 按配置文件的实际路径区分登录，保存的配置用 `accessTokenStored` 标记已存储的令牌，手写的 `accessToken` 优先<br>首次从旧版迁移可能需要重新登录，旧钥匙串项会保留

### 商店和充值

右键点按菜单栏图标，选择「打开管理窗口」›「商店」

- 在「套餐」中选购，选择计费周期和支付方式，按需填写优惠码，再点「查看报价」核对金额，此时取消不会产生订单
- 在「充值」中选择或输入金额，选择支付方式，点「确认金额」核对后再决定是否提交，关闭窗口不会取消已创建的订单
- 如付款结果不明，请先核对余额、「已购」和网页充值记录，避免重复付款，「已购」中的激活和更换选项取决于订单状态

商店使用个人账户结算，选择团队席位也一样，仅使用团队令牌登录时不提供商店

### 管理窗口和固定端口

在「固定端口」保存并应用启用的监听后，Helper 只保留这些映射，请核对客户端使用的端口，必要时更新订阅或重新接入 Surge

「仅固定端口」下停用所有项目会显示「映射已停用」<br>在「设置 › 固定端口…」启用需要的监听，或切回「自动映射」，再点「保存并应用」，核对实际端口后重新接入 Surge 或导出配置<br>切回自动映射时会停用并保留固定项

只编辑已停用的端口并保存，不会中断当前映射

「概览」可查看最近的节点和端口变化，若 Surge 隐藏了代理地址和端口，Helper 会核对选中的配置文件与运行中的策略，实际运行端口仍需在 Surge 中确认

### 界面语言

默认跟随系统，菜单栏「设置 › 语言」可选中文、English 或跟随系统，选择会保存并立即生效

配置文件的 `"language": "zh"` 或 `"language": "en"` 可固定语言，`"auto"` 或省略该字段则跟随系统

环境变量 `OIXCLOUD_LANG=zh` 或 `OIXCLOUD_LANG=en` 优先于配置，适用于命令行与 Docker；修改容器环境后需重建容器

### 接入模式

以下端口适用于 macOS 菜单栏模式

| 模式 | 节点选择位置 | 本地端口 |
|---|---|---|
| `map`，默认 | Surge 策略组 | 从 `7200` 起，每个节点一个端口 |
| `single` | 菜单栏「节点」 | 默认 `7100` |

修改模式后重新点「客户端接入 › 接入 Surge」

在命令行使用 `--single --serve` 时，指定 `teamMemberID` 或 `--team-member-id` 的根配置 `/` 使用端口映射，其余情况使用 Surge `external`

`/list`、`/clash`、`/opensurge` 仍使用端口映射，单独提供一个代理监听请用 `--port`

```json
{
  "proxyMode": "map",
  "mapBasePort": 7200
}
```

固定节点端口：

```json
{
  "proxyMode": "map",
  "listeners": [
    { "name": "香港", "port": 7801, "node": "香港 01" },
    { "name": "日本", "type": "socks5", "port": 7802, "node": "日本 01" }
  ]
}
```

`type` 可选 `mixed`、`socks5`、`http`，默认 `mixed`

### 常用连接设置

| 设置 | 用途 |
|---|---|
| 接入模式 | 切换 `map` 与 `single` |
| 节点 › 节点筛选… | 按线路、地区和名称选择下发的节点，面板支持筛选时显示 |
| 客户端接入 › 精简规则 | 仅保留基础规则 |
| 允许局域网访问 | 让同一网络设备访问本机服务 |

上述设置变更后重新接入 Surge

### macOS 指定出站网卡

也可在「设置」›「网络出口」选择网卡，保存并重启 Helper，选「自动选择」可恢复自动路由

同时使用有线、Wi-Fi 或 VPN 时，可运行 `networksetup -listallhardwareports` 查看对应的 `Device` 名称，在配置根对象加入 `"outboundInterface": "en5"`（将 `en5` 换成实际网卡名），保存并重启 Helper

指定后，节点连接和节点 DNS 使用该网卡；网卡不可用时不会改走其他出口，本机回环和链路本地地址仍按本地路由处理；此项不改变系统代理或浏览器路由；移除字段或设为 `null` 即恢复自动选择；Linux 容器请保持默认

### MITM 证书

macOS 14 及以上可在「客户端接入 › MITM 证书」启用账户证书，默认关闭；账户尚无证书时可按提示创建，然后重新接入 Surge

也可在配置中设置 `"mitm": true`；证书只用于用户模块添加的主机名，上游证书校验保持开启；仍需在 Surge 或系统中信任账户证书

官网「规则管理 › MITM 证书」提供「下载证书」；下载的是不含私钥的 `.cer` 证书，可核对页面上的 SHA-256 指纹后按设备说明安装并信任

通过局域网读取包含证书的配置须通过局域网鉴权；仅在可信设备和网络上开启此功能

### 节点筛选

Helper 默认每 24 小时在后台更新节点，也可从「节点 › 更新节点」立即刷新

macOS 可在「设置 › 节点自动更新」修改间隔，保存后立即生效

也可在配置文件中将 `nodeRefreshMinutes` 设为 15–1440 之间的整数（分钟），修改后重启 Helper

程序拉取节点时只请求 `nodes=auto`，由面板决定下发哪些节点：

- 未设置筛选时节点来自「智能优选」
- 设置筛选后按筛选下发

在「节点 › 节点筛选…」中点按线路或地区，可在「不筛选 → 仅保留 → 排除」之间切换，也可填写名称包含 / 名称排除，例如 `香港|日本`、`测试|维护`

读取过筛选后，菜单项显示「节点筛选 · 智能优选」或「节点筛选 · 已自定义 · 保留 N / M 个节点」

窗口会预览保留的节点数量和列表，预览未完成、失败或自定义筛选保留 0 个节点时无法保存；「恢复默认」先清空草稿，点击保存后回到「智能优选」，当前没有节点也可清除旧筛选

保存后程序自动刷新节点和本地映射端口，重新接入 Surge 即可使用新的节点

筛选保存在账户上并跟随登录令牌：使用同一账号或同一 Access Token 登录本程序的设备共用一份筛选，包括 Docker 部署；也可在网页用户中心修改

旧版的「海外网络环境」「应急模式」「可选项参数」及配置项 `oixParams` 已移除，旧配置中的该字段会被忽略

### 团队订阅与 Surge 规则

在 macOS 上打开菜单栏里的 Helper，查看「接入」页的「生成规则」

| 显示内容 | 登录方式 | 规则来源 |
|---|---|---|
| 团队基础规则 | 用个人账户登录，在「账户」中选择团队席位 | Helper 生成基础规则，默认让自身进程和三个私网网段直连，其余流量由 `FINAL,Proxy` 交给 `Proxy` 策略组 |
| 团队订阅 | 使用管理员单独发放的团队 Token 登录 | 由团队订阅下发，具体规则以订阅内容为准 |

使用团队席位时，更新节点会刷新可用节点，不会导入个人套餐的分流规则

- **补充几条规则**　在 [`custom.conf`](#自定义-surge-配置) 的 `[Rule]` 段添加规则，再点「接入 Surge」，直接编辑托管配置的改动会在刷新时被覆盖
- **保留整套分流规则**　使用 `map` 模式，按[保留现有 Surge 配置](#保留现有-surge-配置)在自己的配置中引用 `/list`，并保留 Helper 进程直连规则

如果显示「团队订阅」且规则与预期不符，请反馈 Helper 版本和「生成规则」的显示内容，切勿公开 Token 或订阅链接

### 保留现有 Surge 配置

不使用「接入 Surge」时，保持 Helper 为 `map` 模式，在现有配置的 `[Proxy Group]` 段中添加本地节点列表：

```ini
[Proxy Group]
香港 = select, policy-path=http://127.0.0.1:6172/list, policy-regex-filter="香港|HK", update-interval=600
Premium = select, policy-path=http://127.0.0.1:6172/list, policy-regex-filter="Premium", update-interval=600
自动选择 = url-test, policy-path=http://127.0.0.1:6172/list, url=http://cp.cloudflare.com/generate_204, interval=600, update-interval=600
```

菜单栏「客户端接入 › 复制本机节点列表 URL」可复制实际地址；修改过本机服务端口时，以复制的地址替换示例；把需要代理的原有规则指向这些策略组即可，不需要替换整份配置

`/list` 只提供节点，不会给现有配置补充直连规则；请把以下规则放在 `[Rule]` 顶部，早于可能命中的代理规则和 `FINAL`，避免 Helper 的出站连接再次进入自己的本地代理：

```ini
[Rule]
PROCESS-NAME,oixcloud-helper,DIRECT
PROCESS-NAME,oixcloud-external-proxy-program,DIRECT
```

这两条分别覆盖正式应用包和独立命令；重命名程序时须使用实际可执行文件名，也可在 Surge 请求详情中核对完整进程路径后改用路径规则；通过「接入 Surge」生成的配置已自动加入实际路径规则

「设置为系统代理」和「增强模式」可以同时开启，前者接管遵循系统代理设置的应用，后者补充接管其他连接；Helper 不要求日常关闭任一开关；上述进程规则用于 Surge 规则模式，`skip-proxy` 不能代替增强模式下的直连规则

保留原配置中已验证可用的 DNS 设置，确保 DNS 上游本身可达，不要让 DNS 上游依赖尚未连通的 Helper 节点；进程规则不参与 DNS 查询阶段的匹配，也不会把 fake IP 变成真实地址；不应靠给所有域名添加 `always-real-ip` 或跳过证书校验来处理解析故障；遇到 DNS 失败请保留诊断阶段和错误码，参见[排查指南](troubleshooting.md)

Helper 默认每 24 小时更新节点；「节点 › 更新节点」可立即刷新；示例中的 `update-interval=600` 是 Surge 每 10 分钟重新读取本地列表，`interval=600` 是自动选择组的测速周期，两者都不会把 Helper 的后台更新周期改成 10 分钟；Helper 更新节点后，在 Surge 刷新外部策略组才能立即取得新的名称和端口；不要手工推算映射端口；测速 URL 应返回预期的 HTTP 响应，`/health` 只表示本地服务状态，不能证明节点能访问外网

Surge 参数说明：[外部策略列表](https://manual.nssurge.com/policy-groups/policy-including.html)、[进程规则](https://manual.nssurge.com/rules/process.html)、[流量接管](https://manual.nssurge.com/getting-started/how-surge-works.html)、[增强模式](https://manual.nssurge.com/features/enhanced-mode.html)

### 自定义 Surge 配置

文件位置：

```text
~/.config/oixcloud-external-proxy-program/custom.conf
```

使用 UTF-8 编码，文件不得超过 4 MiB

`--config` 不改变此路径，需要另选文件时用 `OIXCLOUD_CUSTOM_CONFIG` 指定，官方 Docker 镜像使用 `/config/custom.conf`

裸行和 `[Rule]` 内容插入规则段顶部，其他段追加到对应段末尾：

```ini
IP-CIDR,192.168.0.0/16,DIRECT,no-resolve

[Proxy Group]
流媒体 = select, Auto - UrlTest, 香港 01, 日本 01, Direct

[Rule]
DOMAIN-SUFFIX,netflix.com,流媒体
DOMAIN-SUFFIX,mycompany.com,DIRECT
DOMAIN-KEYWORD,tracker,REJECT
```

直接修改 Surge 内的 oixCloud 托管配置会在刷新时被覆盖

### 局域网访问

默认仅监听 `127.0.0.1`

**切换前先记录固定端口的绑定地址**，开启或关闭「允许局域网访问」都会清除各项自定义绑定，包括已停用的固定监听

先在「设置 › 局域网访问鉴权…」设置专用凭据，再开启「允许局域网访问」

访问范围和鉴权变更在重启后生效，若提示「原监听设置仍在使用」，旧端口及鉴权仍有效，按[原启动方式重启](troubleshooting.md#重启菜单栏程序)后再核对

仅在可信网络使用以下地址，不要分享含凭据的链接

```text
http://用户名:密码@本机IP:6172/
http://用户名:密码@本机IP:6172/list
```

从命令行启动前请先在配置中设置 `lanAuth`，监听所有网卡不会自动启用鉴权

```bash
oixcloud-external-proxy-program --serve --mode map --listen 0.0.0.0:6172 --bind 0.0.0.0
```

这些 URL 使用 HTTP，鉴权凭据仅做 Base64 编码而非加密，必须由防火墙限制在可信局域网内，禁止直接暴露公网

### 命令行

先验证配置和预期监听，以下示例使用默认配置，指定配置文件时给检查和启动命令加上同一个 `--config` 路径

```bash
oixcloud-external-proxy-program --check-config
oixcloud-external-proxy-program --diagnose-config --serve --mode map --listen 127.0.0.1:6172
```

`--check-config` 只做离线检查，`--diagnose-config` 短暂试绑定后释放端口<br>两者成功返回 `0`，配置错误或诊断发现监听不可用时返回 `2`

检查通过后，确认没有菜单栏实例占用端口，再启动映射服务

```bash
oixcloud-external-proxy-program --serve --mode map --listen 127.0.0.1:6172
```

`--help` 列出选项，`--version` 显示运行该命令的文件版本

运行服务或菜单栏的同一系统用户可执行 `oixcloud-external-proxy-program --action status`，将 `status` 换成 `ready` 检查是否就绪，`wait-ready 30` 最多等待 30 秒，`refresh` 请求更新节点，收到 `accepted` 后可再查询状态

单独用 `--port` 启动时不提供这些操作

macOS 菜单栏运行时，`--action manager` 打开管理窗口，`--action store` 打开商店，应用包也支持 `oixcloud-helper://nodes` 等页面链接，详见管理窗口的「快捷指令」

### 停止自动启动

Homebrew 服务请运行 `brew services stop oixcloud-external-proxy-program`

启动器或手动安装的版本可关闭菜单栏「设置 › 开机启动」；也可重新运行 `启动 oixCloud.command` 并选择「卸载自动启动」

仅针对启动器或助手创建的独立启动项，也可手动运行：

```bash
launchctl bootout "gui/$(id -u)/com.oixcloud.external-proxy-program.tray"
rm -f ~/Library/LaunchAgents/com.oixcloud.external-proxy-program.tray.plist
```

## English

### Protocol version and transport selection

The newer encrypted transport protocol is supported from v0.0.43. Update the server before refreshing the helper subscription; existing ECH keys and certificates remain usable.

The default transport is TCP. `auto` races HTTP/3 with TCP, while `h3` uses HTTP/3 only. v6 requires Identity v2, ECH and certificate verification; older identity versions and legacy fallback are rejected.

If the peer resets or closes a TCP connection during the TLS handshake, Helper retries once on a new connection after about 300 ms. The retry happens before proxy authentication or application data is sent and remains within the original dial deadline. Sent requests are never replayed. Certificate errors, TLS alerts, timeouts and cancellation do not trigger this retry; HTTP/3 behavior is unchanged.

### Homebrew installation

Install via Homebrew tap:

```bash
brew tap pickrui/oixcloud-external-proxy-program https://github.com/pickrui/oixcloud-external-proxy-program
brew install oixcloud-external-proxy-program
```

You can also use the shorthand command alias `oixcloud-helper`

**Service or manual launch?** Quit any manually started Helper before starting the service. If the launcher installed a login item, use its Remove Autostart option first. The service uses the default configuration path. For a custom configuration, run `oixcloud-helper --tray --config /absolute/path/config.json` manually and keep the service stopped.

Run the following command to start the service with the default configuration.

```bash
brew services start oixcloud-external-proxy-program
```

Stop the background service:

```bash
brew services stop oixcloud-external-proxy-program
```

#### Update Homebrew installations from the menu

1. Right-click the menu bar icon and choose **Tools › Check for updates**. From Helper v0.1.10, Helper refreshes the Homebrew index only when you request a check. It can detect formula revisions with the same app version.
2. Review the version and select **Update now** or **Later**. If Homebrew has already installed the update, select **Restart now**. Wait for verification to finish. Installation cannot be canceled once confirmed.
3. Helper verifies the installation path, signature and version, then restarts when idle. If the restart is deferred, finish signing in or checking out, save fixed port and node filter edits, leave the Store and choose **Tools › Installed v… — click to restart**.
4. Check the version under **Tools** and test a node. A service keeps its existing job. A manual launch keeps its port and configuration path. See [Update failure](troubleshooting.md#update-failure) or [Homebrew restart has no effect](troubleshooting.md#homebrew-restart-has-no-effect) if needed.

#### Update in Terminal

For Helper versions before v0.1.10 or a command-line update, run these commands in order.

```bash
brew update
brew upgrade oixcloud-external-proxy-program
```

After a successful upgrade, use **Check for updates › Restart now** if available. For older versions, use the original launch method.

- **Homebrew service** — Run `brew services restart oixcloud-external-proxy-program`.
- **Manual launch** — Quit Helper and reopen it with the same command and configuration path. `brew services` controls only Homebrew services.

### Manual installation

`启动 oixCloud.command` already handles download, signature verification, installation, and startup

From the downloaded and extracted repository directory, install and start temporarily from the command line:

```bash
OIX_LAUNCH_MODE=temporary zsh "./启动 oixCloud.command"
```

The launcher selects and verifies the build for the OS and architecture: universal legacy on macOS 12/13, architecture-specific on macOS 14 or later; macOS 11 is unsupported

The launcher installs in `~/.local/bin` without administrator privileges. It leaves your shell settings and any system-wide command unchanged. Select persistent startup again to point the existing login item to the new path.

If Terminal cannot find the command or still runs an older copy, use the full path in the examples on this page.

```bash
"$HOME/.local/bin/oixcloud-external-proxy-program" --tray
```

If old scripts or Surge profiles use `/usr/local/bin`, change them to the absolute path of the user command or run the following from the extracted folder to update the system copy. The launcher requests administrator privileges only if it cannot write to that directory. Homebrew users should use `brew upgrade oixcloud-external-proxy-program`.

```bash
OIX_INSTALL_SCOPE=system zsh "./启动 oixCloud.command"
```

Starting with v0.1.5, if you run the standalone command from `~/.local/bin` with `--serve --mode single` on a personal account, the generated Surge profile uses that command’s full path by default.

An explicit `helperPath` in `config.json` takes precedence. Remove it to restore the default.

### Account configuration

Open "Sign in…" in the menu bar to use an Access Token or email and password. When "Sign in with Google" is available, you can also sign in through your browser; registered accounts only

The configuration file is:

```text
~/.config/oixcloud-external-proxy-program/config.json
```

Minimal configuration:

```json
{ "accessToken": "your Access Token" }
```

Helper registers this device when it loads nodes. When you sign in with email and password in the macOS window, Helper saves the resulting token. Docker mounts the configuration read-only. Helper leaves the credentials in that file unchanged.

On macOS, new sign-ins and device keys are stored in `~/Library/Application Support/oixCloud Helper/Credentials` with directory mode `0700` and file mode `0600`. Other processes running as your user may read these files. Do not share or sync this directory.

On macOS, each resolved configuration path has its own sign-in. The saved configuration uses the `accessTokenStored` marker. A manually supplied `accessToken` takes precedence. You may need to sign in again after migrating. Existing Keychain items are preserved.

### Store and top-ups

Right-click the menu bar icon, choose Open management window and select Store.

- In Plans, choose a billing period and payment method. Enter a coupon code if you have one, then select Review price. Cancelling at this point creates no order.
- In Top up, select or enter an amount and choose a payment method. Select Review top-up to check the total before submitting. Closing the window leaves any existing order open.
- If a payment result is unclear, check your balance, Purchases and the top-up history on the website before trying again. Activation and plan changes depend on the order status.

The store bills your personal account even when you select a team seat. Signing in with a team token alone does not provide store access.

### Management window and fixed ports

When you apply fixed ports, Helper keeps only the enabled mappings. Check the ports used by your clients and refresh subscriptions or reapply in Surge as needed. Switching back to automatic mapping assigns a port to each node and keeps your fixed ports disabled for later use. Editing a disabled port leaves active mappings unchanged.

With **Fixed only**, disabling every listener shows **Mappings paused**. Go to **Settings › Fixed ports…**, enable the listeners you need or choose **Automatic**, then select **Save and apply**. Check the live ports before reapplying in Surge or exporting a profile.

Overview shows recent changes to nodes and ports. If Surge hides the endpoints, Helper checks the selected file and active policies. Verify the live ports in Surge.

### Interface language

The interface follows the system by default. Choose 中文, English, or Follow system under Settings > Language; the selection is saved and takes effect immediately

Set `"language": "zh"` or `"language": "en"` in the config to pin a language; use `"auto"` or omit the field to follow the system

`OIXCLOUD_LANG=zh` or `OIXCLOUD_LANG=en` overrides the config for CLI and Docker use; recreate a container after changing its environment

### Connection modes

These ports apply to the macOS menu bar app.

| Mode | Pick nodes in | Local ports |
|---|---|---|
| `map`, default | Surge policy groups | One port per node from `7200` |
| `single` | Menu bar "Nodes" | `7100` by default |

After changing modes, choose **Client Setup › Apply in Surge** again.

With `--single --serve`, the root profile `/` uses port mappings when `teamMemberID` or `--team-member-id` selects a seat. Otherwise it uses Surge `external`. The `/list`, `/clash` and `/opensurge` endpoints still use port mappings. Use `--port` to run a standalone proxy listener.

```json
{
  "proxyMode": "map",
  "mapBasePort": 7200
}
```

Fixed node ports:

```json
{
  "proxyMode": "map",
  "listeners": [
    { "name": "Hong Kong", "port": 7801, "node": "香港 01" },
    { "name": "Japan", "type": "socks5", "port": 7802, "node": "日本 01" }
  ]
}
```

`type` can be `mixed`, `socks5`, or `http`; the default is `mixed`

### Common connection settings

| Setting | Purpose |
|---|---|
| Connection Mode | Switch between `map` and `single` |
| Nodes > Node Filter… | Choose nodes by line, region, and name when the panel supports filtering |
| Client Setup > Lean rules | Keep only basic rules |
| Allow LAN access | Serve other devices on the same network |

Reconnect Surge after changing these settings

### Select an outbound interface on macOS

You can select an interface in Settings > Network egress, then save and restart Helper. Choose Automatic to restore automatic routing.

If Ethernet, Wi-Fi, or a VPN is active, run `networksetup -listallhardwareports` to find the device name. Add `"outboundInterface": "en5"` to the root of the config, substitute the actual device name, then save and restart Helper.

Node connections and node DNS use that interface without falling back to another uplink. Loopback and link-local addresses stay local. This does not change the system proxy or browser routes. Remove the field or set it to `null` for automatic selection; leave it unset or null on Linux.

### MITM certificate

On macOS 14+, enable Client Setup > MITM certificate to include the account's CA. It is off by default. If the account has no CA, follow the prompt to create one, then apply the profile in Surge again

The configuration equivalent is `"mitm": true`. The CA is used only for hostnames added by the user's modules, and upstream certificate verification stays enabled. The CA must still be trusted in Surge or the system

On the website, Rule Management > MITM Certificate > Download Certificate provides a `.cer` file without the private key. Compare its SHA-256 fingerprint with the page, then follow the device instructions to install and trust it

LAN clients need LAN authentication to read a profile containing the CA. Enable this only on trusted devices and networks

### Node Filter

The helper refreshes nodes every 24 hours by default. For an immediate refresh, choose Nodes > Refresh nodes

On macOS, change the interval in Settings > Refresh nodes every. Changes take effect when saved. You can also set `nodeRefreshMinutes` to an integer from 15 to 1440 in the configuration file and restart the helper.

The helper requests nodes with `nodes=auto` and lets the panel decide which nodes to send:

- Without a filter, nodes come from Smart Selection
- With a filter, the panel sends the nodes the filter keeps

In "Nodes > Node Filter…", click a line or region to cycle Any → Only → Exclude, and optionally fill in Name contains / Name excludes. Node names are in Chinese, so use patterns such as `香港|日本` or `测试|维护`

Once the filter has been read, the menu item shows "Node Filter · Smart Selection" or "Node Filter · Customized · N of M nodes kept"

The window previews how many nodes are kept and which ones. Saving is unavailable while the preview is pending or failed, or when a custom filter keeps no nodes. Restore Default clears the draft; click Save to return to Smart Selection, even when no nodes are currently available

After saving, the helper refreshes its nodes and local mapped ports; reconnect Surge to use the new nodes

The filter is saved to your account and follows the sign-in token: every device signed in to this app with the same account or Access Token shares it, Docker deployments included. It can also be edited in the web user center

The older Overseas Network Environment, Emergency Mode, and Optional Parameters settings and the `oixParams` config field have been removed; existing configs keep working and the field is ignored

### Team subscriptions and Surge rules

On macOS, open Helper from the menu bar and check **Setup → Rules to apply**.

| Label | How you signed in | Where the rules come from |
|---|---|---|
| Team base rules | You signed in with your personal account and selected a team seat under Account. | Helper routes its own process and three private network ranges directly. `FINAL,Proxy` sends all other traffic to the `Proxy` group. |
| Team subscription | You signed in with a standalone team token issued by an administrator. | The team subscription supplies the rules. The exact list depends on the subscription. |

When you select a team seat, refreshing nodes updates the available nodes without importing your personal plan’s routing rules.

- **Add a few rules.** Put them in the `[Rule]` section of [`custom.conf`](#custom-surge-configuration), then choose **Apply in Surge**. A refresh overwrites direct edits to the managed profile.
- **Keep your full rule set.** Use `map` mode and [reference `/list` in your existing Surge profile](#keep-an-existing-surge-profile). Keep the direct rules for Helper processes.

If you see **Team subscription** and the rules look wrong, report your Helper version and the label under **Rules to apply**. Keep tokens and subscription URLs private.

### Keep an existing Surge profile

Keep Helper in `map` mode and add the local node list to the `[Proxy Group]` section of your existing profile:

```ini
[Proxy Group]
Hong Kong = select, policy-path=http://127.0.0.1:6172/list, policy-regex-filter="香港|HK", update-interval=600
Premium = select, policy-path=http://127.0.0.1:6172/list, policy-regex-filter="Premium", update-interval=600
Auto = url-test, policy-path=http://127.0.0.1:6172/list, url=http://cp.cloudflare.com/generate_204, interval=600, update-interval=600
```

Client Setup > Copy local node list URL copies the actual address. Replace the example URL if you changed the local service port. Point your existing proxy rules at these groups; you do not need to replace the whole profile

`/list` supplies policies only. It does not add bypass rules to your profile. Put these at the top of `[Rule]`, before matching proxy rules and `FINAL`, so Helper's outbound connections do not loop back through its own local proxy:

```ini
[Rule]
PROCESS-NAME,oixcloud-helper,DIRECT
PROCESS-NAME,oixcloud-external-proxy-program,DIRECT
```

These cover the official app bundle and standalone command respectively. If you rename the executable, use its actual filename, or inspect the full process path in Surge's request details and use a path rule. Profiles generated by Apply in Surge already include rules for the actual executable paths

Set as System Proxy and Enhanced Mode can both be enabled. The former handles apps that follow system proxy settings; the latter captures other connections. Helper does not require either to stay disabled. The process rules above apply in Surge's rule mode; `skip-proxy` does not replace a DIRECT rule under Enhanced Mode

Keep DNS settings that already work in your profile. DNS upstreams must be reachable without depending on a Helper node that has not connected yet. Process rules do not match at the DNS-query stage or turn fake IPs into real addresses. Do not work around resolution failures by adding every domain to `always-real-ip` or disabling certificate verification. Retain the diagnostic stage and error code and see [Troubleshooting](troubleshooting.md)

Helper refreshes nodes every 24 hours by default; Nodes > Refresh nodes updates them immediately. In the example, `update-interval=600` makes Surge reread the local list every 10 minutes, while `interval=600` controls the automatic group's testing interval. Neither changes Helper's background refresh schedule. Refresh the external policy group in Surge after updating Helper's nodes to pick up new names and ports immediately; do not calculate mapped ports manually. Test URLs should return the expected HTTP response. `/health` reports local service status, not Internet connectivity through a node

Surge references: [external policies](https://manual.nssurge.com/policy-groups/policy-including.html), [process rules](https://manual.nssurge.com/rules/process.html), [traffic capture](https://manual.nssurge.com/getting-started/how-surge-works.html), and [Enhanced Mode](https://manual.nssurge.com/features/enhanced-mode.html)

### Custom Surge configuration

File location:

```text
~/.config/oixcloud-external-proxy-program/custom.conf
```

Use UTF-8 and keep the file at or below 4 MiB. The `--config` flag leaves this path unchanged. Use `OIXCLOUD_CUSTOM_CONFIG` to override it. The official Docker image uses `/config/custom.conf`.

Bare lines and `[Rule]` entries are inserted at the top of the rule section; other sections are appended to their matching sections:

```ini
IP-CIDR,192.168.0.0/16,DIRECT,no-resolve

[Proxy Group]
Streaming = select, Auto - UrlTest, 香港 01, 日本 01, Direct

[Rule]
DOMAIN-SUFFIX,netflix.com,Streaming
DOMAIN-SUFFIX,mycompany.com,DIRECT
DOMAIN-KEYWORD,tracker,REJECT
```

Direct edits to the managed oixCloud profile in Surge are overwritten on refresh

### LAN access

The default bind address is `127.0.0.1`

**Record individual binding addresses first.** Turning **Allow LAN access** on or off clears custom bindings on both enabled and disabled fixed listeners.

Set dedicated credentials under **Settings › LAN authentication…**, then enable LAN access. If Helper still uses its original listener settings, the previous ports and credentials remain active. [Restart Helper](troubleshooting.md#restart-the-menu-bar-app) and verify access. Use these URLs on trusted networks only and keep credential-bearing links private.

```text
http://username:password@this-Mac-IP:6172/
http://username:password@this-Mac-IP:6172/list
```

Configure `lanAuth` before starting from the command line. Binding to all interfaces does not enable authentication.

```bash
oixcloud-external-proxy-program --serve --mode map --listen 0.0.0.0:6172 --bind 0.0.0.0
```

These URLs use HTTP, so authentication credentials are Base64-encoded rather than encrypted; restrict access to a trusted LAN with a firewall and never expose it directly to the Internet

### CLI

Check the configuration and intended listeners before startup. These examples use the default configuration. For a custom file, supply the same `--config` path to each command.

```bash
oixcloud-external-proxy-program --check-config
oixcloud-external-proxy-program --diagnose-config --serve --mode map --listen 127.0.0.1:6172
```

`--check-config` validates offline. `--diagnose-config` briefly binds and releases the ports. Both return `0` on success and `2` for invalid configuration or an unavailable listener found by diagnostics. Once the checks pass, make sure the menu bar app is stopped and start the mapping service.

```bash
oixcloud-external-proxy-program --serve --mode map --listen 127.0.0.1:6172
```

Use `--help` to list options and `--version` for the version of that executable.

As the user running the service or menu bar app, run `oixcloud-external-proxy-program --action status`. Replace `status` with `ready` to check readiness, `wait-ready 30` to wait up to 30 seconds, or `refresh` to request a node update. Check the status again after receiving `accepted`. These actions are unavailable in standalone `--port` mode.

With the macOS menu bar app running, `--action manager` opens the management window and `--action store` opens the store. The app bundle also supports page links such as `oixcloud-helper://nodes`. See Shortcuts in the management window.

### Disable automatic startup

For a Homebrew service, run `brew services stop oixcloud-external-proxy-program`

For launcher/manual installations, turn off "Settings > Start at login", or run `启动 oixCloud.command` and choose 卸载自动启动 (Remove Autostart)

Manual alternative for the independent login item created by the launcher or helper:

```bash
launchctl bootout "gui/$(id -u)/com.oixcloud.external-proxy-program.tray"
rm -f ~/Library/LaunchAgents/com.oixcloud.external-proxy-program.tray.plist
```
