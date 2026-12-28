# oixCloud Helper

把 oixCloud 节点接入 Surge，或使用 OpenSurge GUI 构建 DHCP/DNS 全屋网关<br>Connect oixCloud nodes to Surge, or build a DHCP/DNS gateway with the OpenSurge GUI

**[中文](#中文) · [English](#english)**

## 中文

### 选择部署方式

| 场景 | 文档 |
|---|---|
| 在当前 Mac 使用 Surge | 继续阅读本页，或查看[图文指南](https://docs.dler.io/other/surge.html#downloads) |
| 使用 Homebrew 安装与管理服务 | [Homebrew 安装](docs/configuration.md#homebrew-安装) |
| 使用 OpenSurge GUI 与 DHCP/DNS 接管 | [OpenSurge 接入指南](docs/opensurge.md) |
| 部署到 Linux、NAS 或家用服务器 | [Docker 部署](docs/docker.md) |
| 保留现有 Surge 配置或自定义规则 | [配置参考](docs/configuration.md) |
| 安装或连接失败 | [排错](docs/troubleshooting.md) · [升级后 `/list` 返回 503](docs/troubleshooting.md#升级后本机订阅返回-503) |

### macOS 快速开始

准备：
- Surge for Mac
- 可用的 oixCloud 账户，支持 Access Token、邮箱密码或 Google 登录
- macOS 12 或更高版本

**v0.1.6 或更早版本请先[按原安装方式升级](#更新)** · [首次打开被拦截](docs/troubleshooting.md#首次打开被拦截)

1. [下载启动器 ZIP](https://github.com/pickrui/oixcloud-external-proxy-program/archive/refs/heads/main.zip) 并解压

2. 双击 `启动 oixCloud.command`，默认安装到 `~/.local/bin`，无需管理员权限，旧版系统命令的更新方式见[手动安装](docs/configuration.md#手动安装)

   选择「常驻启动」可在登录 Mac 后自动运行，关闭终端后也会继续运行；仅临时使用可选择「临时启动」

3. 左键点按菜单栏 oixCloud 图标，在控制面板中点「登录」，若菜单显示「正在启动…」，请稍后再点按图标，也可直接从菜单退出

   选择 Access Token 或邮箱密码登录，已注册的账号也可通过窗口中的「使用 Google 登录」在浏览器里完成登录，助手会在获取节点时自动登记这台设备

4. 使用网站账户的团队成员先在「账户」选择团队席位，使用团队 Token 的成员无需另选套餐<br>等节点加载后，点「接入 › 接入 Surge」

   Surge 首次要求安装时确认，然后开启 `Set as System Proxy`

默认使用本地多端口映射，在 Surge 的 oixCloud 策略组中选择节点并确认能正常访问网络；仅看到菜单栏图标不代表已经连接成功
- 左键点按图标查看流量趋势、连接和映射，实线表示下载，虚线表示上传，右键或按住 Control 点按打开原菜单；在「节点」中搜索或开启「仅收藏」，用上下键选择，按回车切换节点（单端口）或复制地址（多端口）
- 在「设置」中开启「菜单栏显示网速」，上方为上传、下方为下载，空闲时自动隐藏；「活动」中的会话流量是估算值，不代表套餐用量，暂停刷新不影响代理和流量统计
- 「异常」分开显示协议和错误码，不计入明确的策略拒绝和主动取消；相同异常在 10 秒内合并，最多保留 32 组，不含访问地址

macOS 12、13 自动使用 legacy 通用版，该版本尚未经过充分实机测试；macOS 11 不再受支持，构建工具链已不支持该部署目标

### OpenSurge 全屋网关

OpenSurge 可提供 Web GUI、mihomo TUN、DHCP/DNS、设备策略和流量观察，本助手继续负责 oixCloud 账户、节点与本地出站

1. 右键点按菜单栏图标，选择「客户端接入 › 导出 OpenSurge 配置」
2. 在 OpenSurge 的「来源」页面导入 Finder 中选中的 `OpenSurge.yaml`
3. 在 OpenSurge 的「网络设置」中选择局域网 DHCP 接管、旁路由或独立下游 LAN

局域网 DHCP 接管不会自动修改路由器，必须按 OpenSurge 恢复状态机人工关闭和恢复路由器 DHCP，禁止同时运行两个 DHCP 服务器

详细步骤、运行边界与排错见 [OpenSurge 接入与 DHCP/DNS 接管](docs/opensurge.md)

### 更新

**从 v0.1.6 或更早版本升级**　自 v0.1.7 起，Helper 改用项目自签名证书，未经 Apple 公证，旧版「检查更新」和旧启动器无法验证新签名<br>请先退出旧程序，**不要点「注销」**，保留原配置和设备标识，按原安装方式[手动迁移一次](docs/troubleshooting.md#从旧版迁移)，若令牌只保存在旧钥匙串，需要重新登录

- **启动器（含终端运行）**　[重新下载](https://github.com/pickrui/oixcloud-external-proxy-program/archive/refs/heads/main.zip)并解压，双击新版 `启动 oixCloud.command`，选择原启动方式，按提示选「备份并继续」，旧应用将移入 `~/Applications` 下的备份文件夹，新命令会在检查更新时安装完整应用，请按提示重启
- **直接安装应用或独立命令**　从[发布页](https://github.com/pickrui/oixcloud-external-proxy-program/releases/latest)下载对应应用 ZIP，解压后替换原应用，只用独立命令的用户请替换对应架构的命令文件
- **[Homebrew](docs/configuration.md#homebrew-安装)**　v0.1.10 起右键点按菜单栏图标，选「工具 › 检查更新」，确认「立即更新」<br>若已在终端升级，选「立即重启」，更早版本请先按[终端更新步骤](docs/configuration.md#从终端更新)升级
- **启动器和手动安装的后续更新**　选择「工具 › 检查更新」，已发现新版时直接点「更新…」，按提示安装<br>若显示「已安装 v…，点击重启」，先保存修改并完成登录或结算，再点该项，遇到校验错误请先[按安装方式排查](docs/troubleshooting.md#更新失败)

Docker 使用 `latest`，更新命令见 [Docker 部署](docs/docker.md)

### 常用操作

| 需求 | 入口 |
|---|---|
| 使用管理员发放的团队 Token，无需注册即可查看席位状态、共享流量和本人用量（今日和本月用量按 UTC+8 统计，跨日或跨月刷新失败时隐藏过期数据）；已注册成员可按团队名称切换套餐 | 账户；团队席位失效后不会自动切回个人套餐，详见[团队订阅与 Surge 规则](docs/configuration.md#团队订阅与-surge-规则) |
| 在命令行选择团队 | 单独运行 `--teams` 查看席位，启动 `--serve` 或 `--port` 时添加 `--team-member-id <id>` |
| 管理节点和固定端口 | 右键点按菜单栏图标，选择「打开管理窗口」 |
| 充值、购买和查看已购套餐 | [管理窗口 › 商店](docs/configuration.md#商店和充值) |
| 切换中文或英文 | 设置 › 语言 |
| 切换接入模式 | 从「接入」页的下拉菜单选择，或使用「设置」›「接入模式」；使用 Surge 时，切换后请重新接入 |
| 选择节点 | 默认多端口映射模式在 Surge 策略组选择；单端口模式在助手「节点」菜单选择 |
| 更新节点或同步新规则 | 节点 › 更新节点；修改规则后点「客户端接入」›「接入 Surge」 |
| 个人套餐选项 | 节点 › 节点筛选…；客户端接入 › 精简规则、MITM 证书（macOS 14+） |
| 节点更新后自动同步（默认关闭） | 首次手动接入后，选择「客户端接入 › 节点更新后自动接入 Surge」 |
| 导出 OpenSurge profile | 客户端接入 › 导出 OpenSurge 配置 |
| 检查运行状态 | [工具 › 诊断…](docs/troubleshooting.md#macos-连接诊断)；若 Mac 解锁后仍连不上节点，请在退出前运行诊断 |
| 更新程序 | [按安装方式更新](#更新) · [已安装但未重启](docs/troubleshooting.md#homebrew-重启没有生效) |
| 管理开机启动 | 启动器或手动安装：设置 › 开机启动；Homebrew：参照 [Homebrew 服务命令](docs/configuration.md#homebrew-安装) |
| 移除启动器安装的自动启动项 | 重新运行 `启动 oixCloud.command`，选择「卸载自动启动」 |

- [Homebrew、配置、接入模式和局域网访问](docs/configuration.md)
- [OpenSurge GUI 与 DHCP/DNS 接管](docs/opensurge.md)
- [Docker 部署与更新](docs/docker.md)
- [常见问题与日志](docs/troubleshooting.md)
- [Surge 官方手册](https://manual.nssurge.com/)

### 许可

专有软件，详见 [NOTICE](NOTICE)

第三方许可证见 [ThirdPartyNotices](ThirdPartyNotices/THIRD-PARTY-NOTICES.txt)

---

## English

### Choose a deployment

| Scenario | Guide |
|---|---|
| Use Surge on this Mac | Read on or see the [illustrated guide](https://docs.dler.io/en/other/surge.html#downloads) |
| Install and manage the service with Homebrew | [Homebrew installation](docs/configuration.md#homebrew-installation) |
| Use the OpenSurge GUI and DHCP/DNS takeover | [OpenSurge integration](docs/opensurge.md#english) |
| Run on Linux, a NAS, or a home server | [Docker deployment](docs/docker.md#english) |
| Keep an existing Surge profile or add custom rules | [Configuration](docs/configuration.md#english) |
| Fix installation or connection problems | [Troubleshooting](docs/troubleshooting.md#english) · [`/list` returns 503 after an upgrade](docs/troubleshooting.md#local-subscription-returns-503-after-an-upgrade) |

### macOS quick start

Requirements:
- Surge for Mac
- An active oixCloud account; Access Token, email/password, and Google sign-in are supported
- macOS 12 or later

**On v0.1.6 or earlier? [Migrate first](#updates)** · [If macOS blocks the first launch](docs/troubleshooting.md#if-macos-blocks-the-first-launch)

1. [Download the launcher ZIP](https://github.com/pickrui/oixcloud-external-proxy-program/archive/refs/heads/main.zip) and extract it.

2. Double-click `启动 oixCloud.command`. It installs in `~/.local/bin` without administrator privileges. See [manual installation](docs/configuration.md#manual-installation) to update a system-wide command.

   Choose 常驻启动 (persistent startup) to run at login and keep running after Terminal closes, or 临时启动 for temporary use

3. Click the oixCloud menu bar icon, then click "Sign in" in the panel. If the menu shows “Starting…”, try again in a moment or quit from the menu

   Sign in with an Access Token or your email and password. If you already have an account and see “Sign in with Google”, you can sign in through your browser. Helper registers this device automatically when it loads nodes.

4. If you joined a team with a website account, choose your seat under **Account**. A team token already selects the seat. Once the nodes load, choose **Setup › Apply in Surge**.

   Confirm installation if Surge asks, then enable `Set as System Proxy`

Local multi-port mapping is the default. Select a node in an oixCloud policy group in Surge and check network access. The menu bar icon alone does not confirm a working connection
- Click the icon for active connections, node mappings, and a traffic chart. The solid line shows downloads and the dashed line shows uploads. Right-click or Control-click for the original menu. In Nodes, search or select Favorites only, use the arrow keys, then press Return to switch nodes (single port) or copy an address (multiple ports)
- Activity estimates traffic for the current session, not your plan usage. Pausing the display does not stop proxying or traffic statistics. The Issues tab lists protocols and error codes separately and excludes explicit policy denials and cancellations

macOS 12 and 13 use the universal legacy build, which has not been fully tested on physical hardware. macOS 11 is no longer supported: the build toolchain no longer targets it

### OpenSurge whole-home gateway

OpenSurge provides the Web GUI, mihomo TUN, DHCP/DNS, device policies, and traffic visibility. This helper continues to own the oixCloud account, nodes, and local egress

1. Right-click the menu bar icon and choose "Client Setup > Export OpenSurge config"
2. Import the selected `OpenSurge.yaml` from OpenSurge's Sources page
3. Choose DHCP takeover, manual same-LAN gateway, or an isolated downstream LAN in OpenSurge Network Settings

DHCP takeover never changes the router automatically. Follow the OpenSurge recovery state machine to disable and restore router DHCP manually, and never run two DHCP servers on one LAN

See [OpenSurge integration and DHCP/DNS takeover](docs/opensurge.md#english) for setup, operating boundaries, and troubleshooting

### Updates

**Upgrading from v0.1.6 or earlier** — Starting with v0.1.7, Helper is self-signed and has not been notarized by Apple. The old updater and launcher cannot verify the new signature.<br>Quit Helper. **Do not choose “Sign out”.** Keep your settings and device ID. [Migrate once](docs/troubleshooting.md#migrating-from-older-versions) using your original installation method. If your token was stored only in the old Keychain, sign in again.

- **Launcher (including Terminal)** [Download and extract the new launcher](https://github.com/pickrui/oixcloud-external-proxy-program/archive/refs/heads/main.zip). Double-click `启动 oixCloud.command`, select your usual mode and choose “备份并继续” (Back up and continue) if prompted. Your old app moves to a backup folder in `~/Applications`. The command installs the full app during its update check. Restart when prompted.
- **Direct app or standalone installation** Download the matching [release](https://github.com/pickrui/oixcloud-external-proxy-program/releases/latest). Extract the app ZIP and replace the old app. If you only use the command, replace it with the new executable for your architecture.
- **[Homebrew](docs/configuration.md#homebrew-installation)** From v0.1.10, right-click the menu bar icon, choose **Tools › Check for updates** and select **Update now**. If you already upgraded in Terminal, select **Restart now**. On earlier versions, first upgrade in Terminal using the linked instructions.
- **Subsequent launcher and manual updates** Choose **Tools › Check for updates** or **Update…** if a new version is already listed. Follow the prompts. If you see **Installed v… — click to restart**, save edits and finish signing in or checking out before clicking it. For verification errors, [check your installation method](docs/troubleshooting.md#update-failure).

Docker uses `latest`; see [Docker deployment](docs/docker.md#english) for update commands

### Common tasks

| Task | Menu |
|---|---|
| Use a team token without registering to view seat status, shared traffic and your own usage. Daily and monthly usage follow UTC+8. If a refresh fails at the start of a new day or month, expired figures stay hidden until the next successful refresh. Registered members can switch plans by team name | Account. If a team seat becomes unavailable, Helper does not automatically switch to your personal plan. See [Team subscriptions and Surge rules](docs/configuration.md#team-subscriptions-and-surge-rules) |
| Select a team from the command line | Run `--teams` separately to list seats. Add `--team-member-id <id>` when starting with `--serve` or `--port` |
| Manage nodes and fixed ports | Right-click the menu bar icon and select Open management window |
| Top up, buy a plan or review purchases | [Management window > Store](docs/configuration.md#store-and-top-ups) |
| Change the UI language | Settings > Language |
| Change connection mode | Use the **Setup** drop-down or **Settings › Mode**, then reapply in Surge |
| Select a node | In Surge policy groups for the default port-mapping mode; in the helper’s Nodes menu for single-port mode |
| Refresh nodes or apply new rules | Nodes > Refresh nodes; after changing rules, use Client Setup > Apply in Surge |
| Personal plan options | Nodes > Node Filter…; Client Setup > Lean rules or MITM certificate (macOS 14+) |
| Reapply after node updates (off by default) | After applying manually once, select **Client Setup › Automatically reapply Surge after node updates** |
| Export an OpenSurge profile | Client Setup > Export OpenSurge config |
| Check runtime status | Tools > Diagnostics… If you still cannot connect after unlocking your Mac, run diagnostics before quitting. |
| Update Helper | [Update by installation method](#updates) · [Homebrew restart help](docs/troubleshooting.md#homebrew-restart-has-no-effect) |
| Manage startup at login | Launcher/manual install: Settings > Start at login; Homebrew: see [service commands](docs/configuration.md#homebrew-installation) |
| Remove the launcher’s login item | Run `启动 oixCloud.command` and choose 卸载自动启动 (Remove Autostart) |

- [Homebrew, configuration, connection modes, and LAN access](docs/configuration.md#english)
- [OpenSurge GUI and DHCP/DNS takeover](docs/opensurge.md#english)
- [Docker deployment and updates](docs/docker.md#english)
- [Common issues and logs](docs/troubleshooting.md#english)
- [Surge manual](https://manual.nssurge.com/)

### License

Proprietary software; see [NOTICE](NOTICE). Third-party licenses are in [ThirdPartyNotices](ThirdPartyNotices/THIRD-PARTY-NOTICES.txt)
