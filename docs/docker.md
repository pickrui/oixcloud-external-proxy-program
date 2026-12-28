# Docker 部署 / Docker deployment

[中文](#中文) · [English](#english)

## 中文

适用于 Linux 主机、NAS 和家用服务器，支持 `linux/amd64` 与 `linux/arm64`

### 准备

需要 Docker Engine 和 Docker Compose

下载仓库后进入目录：

```bash
git clone https://github.com/pickrui/oixcloud-external-proxy-program.git
cd oixcloud-external-proxy-program
cp config.example.json config.json
touch custom.conf
chmod 600 config.json
chmod 644 custom.conf
```

编辑 `config.json`：

- 替换 `accessToken`
- 替换 `lanAuth.username` 和 `lanAuth.password`
- 不需要鉴权时删除整个 `lanAuth`

Compose 使用 UID/GID `10001:10001`；原生 Linux 上，配置文件设为 `600` 且属于当前宿主用户时，容器通常无法读取；编辑完成后保留宿主所有者，允许容器组读取：

```bash
sudo chgrp 10001 config.json
chmod 640 config.json
```

NAS ACL、rootless Docker 或用户命名空间映射可能使用不同的权限规则，以下离线校验必须能读取配置

### 启动

```bash
docker compose run --rm --no-deps helper --config /config/config.json --check-config
```

启动后，助手在首次获取节点时自动登记这台设备，更新时请保留 `oixcloud-data` 卷以继续使用同一设备身份

```bash
docker compose up -d
docker compose ps
```

健康状态应显示 `healthy`；它只证明本地 HTTP 健康端点可响应，不验证账户登录、节点或远端代理出口

### 接入 Surge

同一局域网设备使用 Docker 主机 IP：

```text
完整配置    http://用户名:密码@Docker主机IP:6172/
节点列表    http://用户名:密码@Docker主机IP:6172/list
Clash       http://用户名:密码@Docker主机IP:6172/clash
```

未配置 `lanAuth` 时删除 URL 中的 `用户名:密码@`

### Clash / Mihomo UDP 转发

仅映射 SOCKS5 的 TCP 端口还不够，UDP 需要单独的端口范围和客户端可达的地址

TCP 用于 SOCKS5 握手和保持 UDP ASSOCIATE 关联，客户端把 UDP 数据发到服务端在握手回复中返回的地址与端口，见 [RFC 1928](https://www.rfc-editor.org/rfc/rfc1928#section-6)

协议不要求 TCP 与 UDP 使用不同数字端口；本程序当前为每个关联分配独立 UDP 端口，以区分并发客户端和关联生命周期，因此不能只把 TCP 映射后缀改成 `/udp`

`udpPortRange` 管理这些关联端口，不是远端网站或 DNS 的目标端口；同一监听地址的可用范围耗尽时，新关联会失败

在现有 `config.json` 中加入以下字段，将示例 IP 改为 Docker 主机的局域网 IPv4 地址：

```json
{
  "udpPortRange": { "start": 10000, "end": 10099 },
  "udpAdvertiseAddress": "192.168.1.10"
}
```

新版 `compose.yaml` 已映射 `10000-10099:10000-10099/udp`，自定义部署也需按相同端口号映射，并允许客户端通过防火墙访问

配置上述地址与端口范围后，远程 `/clash` 自动为 SOCKS5 / mixed 节点声明 `udp: true`，无需额外设置 override；HTTP 节点不会声明 UDP

更新配置后重新创建容器并刷新 provider；修改端口范围时须同时修改配置、Compose 和防火墙，NAT 需要保持 TCP 与 UDP 来源地址一致

### 节点筛选

容器没有菜单栏界面，拉取节点时由面板按账户保存的节点筛选或「智能优选」下发节点

筛选跟随登录令牌：在 macOS 菜单栏「节点 › 节点筛选…」或网页用户中心修改后，使用同一账号或同一 Access Token 的容器会在客户端下次更新配置或节点列表时下发新的节点（节点结果最多缓存 30 秒），无需重启容器

旧配置中的 `oixParams` 不再生效，`--check-config` 会提示该字段已停用

### 订阅流量与到期信息

`/clash` 仅在本机回环直连或通过 LAN 认证时，才会在 GET / HEAD 响应的 `Subscription-Userinfo` 中返回上传、下载、总流量和到期时间

通过 Docker 主机端口访问时，如需查看这些信息，请配置 `lanAuth` 并在订阅请求中提供用户名和密码；未启用认证时，局域网客户端仍可获取节点 YAML，但看不到用量和到期时间

更新后在 Clash / Mihomo 客户端刷新 provider，支持该信息的客户端可读取并展示用量与到期时间；缺失、无效或过期的数据不会伪造为零值，账户切换与退出后不会继续返回旧账户信息

### 更新

使用默认用户 `10001:10001` 时，保留原来的 `oixcloud-data` 卷即可

**自定义过容器用户的旧版部署**请先[检查数据目录](#只读文件系统与数据卷)，确认设备身份和端口映射已保存在持久卷中再重建容器

Compose 固定使用 `latest`，以后无需修改版本号：

```bash
docker compose pull
docker compose up -d
```

### 日志与状态

先检查容器和 HTTP 服务，再查看同一实例的就绪状态

```bash
docker compose ps
curl http://127.0.0.1:6172/health
docker compose exec helper oixcloud-external-proxy-program --action wait-ready 30
docker compose exec helper oixcloud-external-proxy-program --action status
docker compose logs --tail=200 helper
```

- `/health` 免鉴权，返回 `ok` 只说明 HTTP 服务存活<br>`wait-ready 30` 最多等 30 秒，状态就绪后再通过一个实际映射端口测试代理连接
- `--action status` 查看版本、刷新结果和映射数量<br>非回环监听下，HTTP `/status` 未配置 `lanAuth` 时返回 403，配置后缺少凭据或密码错误时返回 401<br>只把宿主机端口绑定到回环地址不会改变容器内的监听方式
- 更新节点可运行 `docker compose exec helper oixcloud-external-proxy-program --action refresh`<br>`accepted` 只表示已受理，稍后用 `status` 确认 `nodeRefreshResult` 为 `ok` 且 `lastSuccessAt` 已更新，再刷新下游客户端

#### 通过网页管理

`/manage` 显示流量、连接和端口映射，默认只允许容器内回环访问，宿主机经映射端口连接也可能被视为远程

若需在可信局域网访问，先配置 `lanAuth`、限制端口来源，再在 Compose 的 `command` 中加入 `--web-lan` 并重建容器，访问 `http://<主机局域网地址>:6172/manage` 时使用实际 IP 地址，管理页只接受 IP 或 `localhost`<br>页面使用 HTTP，请勿暴露到公网

「更新节点」与命令行共用刷新限制，正在刷新或距上次受理不足 10 秒时，网页请求返回 HTTP 429，命令行返回 `busy`

「暂停刷新」只暂停页面轮询，后台仍会定时更新节点

### 只读文件系统与数据卷

从 v0.1.8 起，官方镜像默认将设备身份、节点缓存和端口映射保存在 `/data`，即使自定义了运行用户也一样

可保留 `read_only: true` 和两个配置文件的 `:ro` 挂载，请确保运行用户能读写持久卷 `oixcloud-data:/data`，`/tmp` 不能替代这个卷

如果日志同时出现 `local control socket unavailable` 和 `The volume is read only`，或提示设备数据目录权限不足，请在部署目录检查实际运行用户和挂载

```bash
docker compose exec helper sh -c 'id; echo "HOME=$HOME"; getent passwd "$(id -u)" | cut -d: -f6; ls -ldn /data /data/.config /data/.config/oixcloud-external-proxy-program'
docker inspect "$(docker compose ps -q helper)" --format '{{range .Mounts}}{{println .Destination .RW}}{{end}}'
```

- 确认输出包含 `/data true`，并检查运行用户能否在 `/data` 和已有的状态子目录中读写和创建文件，首次启动失败时，部分子目录可能还未创建
- 官方配置使用 `10001:10001` 和 `HOME=/data`，在 v0.1.7 及更早版本中，自定义 UID 可能让程序改用 `getent` 查到的主目录，例如 `/home/ubuntu` 或 `/root`
- **重建前**，如果旧数据在 `/data` 之外，先用 `docker compose stop helper` 停止服务并保留旧容器，私下备份旧主目录中的 Helper 数据，包括隐藏文件和端口映射，再按原相对路径迁移到可写的持久卷，核对文件属主和权限，避免覆盖已有数据或公开备份
- 继续使用 v0.1.7 或更早的镜像时，如果自定义 UID 对应的主目录指向其他位置，请在迁移后将 Compose 的 `user` 恢复为 `"10001:10001"`，确认该用户能读取配置并读写原数据卷，单独重建容器不会改变用户设置
- 保留原卷，不要执行 `docker compose down -v`，确认数据已持久化后运行 `docker compose up -d --force-recreate helper`，再用 `--action status` 检查状态并确认节点可用

### 文件与端口

| 项目 | 用途 |
|---|---|
| `config.json` | 账户与运行配置，只读挂载 |
| `custom.conf` | 自定义 Surge 配置，只读挂载 |
| `oixcloud-data` | 身份密钥与节点缓存 |
| `6172/tcp` | 配置、节点列表和健康检查 |
| `7200-7399/tcp` | 默认节点映射端口 |
| `10000-10099/udp` | 配置范围内的 SOCKS5 UDP 转发端口 |

只修改宿主机配置端口时，调整映射左侧，例如 `8172:6172/tcp`，客户端和宿主机健康检查地址改用 `8172`

若修改容器内端口，还需同步调整 `command` 的 `--listen`、映射右侧和镜像健康检查使用的环境变量 `OIXCLOUD_SERVE_PORT`<br>Compose 显式传入的 `--listen` 优先于配置文件中的 `servePort`

Compose 默认发布 200 个节点 TCP 端口，但端口范围是否足够应以 `/list` 或导出的 Surge 配置中的实际端口为准，不能只看当前节点数；Helper 会保留现有节点的端口，重启时恢复已保存的分配；已占用端口会被跳过，旧版本在节点变更后也可能留下较高的分配

如果部分节点报 `Connection refused`，先检查这些节点的端口是否都在 Compose 发布的范围内；例如已分配到 `7304-7315`，旧版 `7200-7299` 映射无法访问，需要将 `compose.yaml` 中的 TCP 映射改为：

```yaml
      - "7200-7399:7200-7399/tcp"
```

如果实际端口更高、修改过 `mapBasePort` 或使用范围外的固定端口，继续调整映射以覆盖实际端口，并同步放行宿主机防火墙；修改后在部署目录重建容器：

```sh
docker compose up -d --force-recreate helper
```

仅执行 `docker compose restart` 不会更新端口映射；保留现有 `oixcloud-data` 卷和配置，无需清空节点状态

镜像以非 root 用户运行，根文件系统只读，并移除所有 Linux capabilities

这些 URL 使用 HTTP，HTTP Basic 仅做 Base64 编码而非加密，必须由防火墙限制在可信局域网内，禁止直接暴露公网

### 停止

```bash
docker compose down
```

同时删除持久数据：

```bash
docker compose down -v
```

## English

Use this deployment on a Linux host, NAS, or home server; both `linux/amd64` and `linux/arm64` are supported

### Prepare

Docker Engine and Docker Compose are required

Clone the repository and enter its directory:

```bash
git clone https://github.com/pickrui/oixcloud-external-proxy-program.git
cd oixcloud-external-proxy-program
cp config.example.json config.json
touch custom.conf
chmod 600 config.json
chmod 644 custom.conf
```

Edit `config.json`:

- Replace `accessToken`
- Replace `lanAuth.username` and `lanAuth.password`
- Remove the entire `lanAuth` object when authentication is not needed

Compose runs as UID/GID `10001:10001`. On native Linux, a `600` file owned by the host user will normally be unreadable to the container. After editing, keep the host owner and grant the container group read access:

```bash
sudo chgrp 10001 config.json
chmod 640 config.json
```

NAS ACLs, rootless Docker, or user-namespace mappings can require different permissions; the offline check below must be able to read the configuration

### Start

```bash
docker compose run --rm --no-deps helper --config /config/config.json --check-config
```

Helper registers this device automatically the first time it fetches nodes. Keep the `oixcloud-data` volume when updating to retain the same device identity.

```bash
docker compose up -d
docker compose ps
```

The health status should become `healthy`; this checks the local HTTP health endpoint, not account sign-in, nodes, or upstream proxy connectivity

### Connect Surge

Use the Docker host IP from devices on the same LAN:

```text
Full profile  http://username:password@Docker-host-IP:6172/
Node list     http://username:password@Docker-host-IP:6172/list
Clash         http://username:password@Docker-host-IP:6172/clash
```

Remove `username:password@` when `lanAuth` is not configured

### Clash / Mihomo UDP relay

The TCP connection negotiates SOCKS5 UDP ASSOCIATE and keeps the association alive; the client sends UDP packets to the address and port returned by the server, as described in [RFC 1928](https://www.rfc-editor.org/rfc/rfc1928#section-6)

The protocol permits the same numeric port for TCP and UDP. This helper currently allocates a separate UDP port per association to distinguish concurrent clients and association lifetimes, so copying the TCP mappings with a `/udp` suffix is insufficient. `udpPortRange` covers relay associations, not destination ports such as DNS; new associations fail when the range is exhausted on that listening address

Publishing a SOCKS5 TCP port does not publish its UDP relay. Add these fields to the existing `config.json`, replacing the address with the Docker host's reachable LAN IPv4 address:

```json
{
  "udpPortRange": { "start": 10000, "end": 10099 },
  "udpAdvertiseAddress": "192.168.1.10"
}
```

The current Compose file maps `10000-10099:10000-10099/udp`. Custom deployments must publish the same port numbers and allow client access through the firewall

Remote `/clash` output automatically advertises `udp: true` for SOCKS5 / mixed nodes when the address and port range above are configured. No provider override is needed; HTTP nodes do not advertise UDP

Recreate the container and refresh the provider after changing the configuration. Keep the configured range, published ports, and firewall in sync; NAT must preserve matching TCP and UDP client source addresses

### Node Filter

The container has no menu bar UI. The panel sends nodes according to the account’s saved node filter or Smart Selection

The filter follows the sign-in token. After it is changed from "Nodes > Node Filter…" in the macOS menu bar or in the web user center, a container using the same account or Access Token serves the new nodes the next time a client updates its config or node list (node results are cached for up to 30 seconds); no restart is needed

`oixParams` in older configs no longer has any effect, and `--check-config` reports it as retired

### Subscription usage and expiry

`/clash` includes upload, download, total quota, and expiry in the `Subscription-Userinfo` header for GET and HEAD requests only over a direct loopback connection or after successful LAN authentication.

To see these details through a published Docker port, configure `lanAuth` and include the username and password in your subscription request. With authentication disabled, LAN clients can still fetch the node YAML but will not receive usage or expiry details.

Refresh the provider after updating the helper. Compatible Clash / Mihomo clients can read and display this metadata. Missing, invalid, or expired values are omitted rather than replaced with zeros, and account switches or logout prevent old account metadata from being returned

### Update

If you use the default user `10001:10001`, keep the original `oixcloud-data` volume.

**If you changed the container user on an older installation**, [check the data directory](#read-only-filesystem-and-data-volume) before recreating the container. Make sure your device identity and port assignments are on persistent storage.

Compose uses `latest`, so no version edit is required:

```bash
docker compose pull
docker compose up -d
```

### Logs and status

Check the container and HTTP service, then check whether Helper is ready.

```bash
docker compose ps
curl http://127.0.0.1:6172/health
docker compose exec helper oixcloud-external-proxy-program --action wait-ready 30
docker compose exec helper oixcloud-external-proxy-program --action status
docker compose logs --tail=200 helper
```

- The unauthenticated `/health` endpoint returns `ok` when HTTP is up. `wait-ready 30` waits up to 30 seconds for readiness. Then test a proxy connection through an actual mapped port.
- Use `--action status` to check the running version, refresh result and mapping count. On a non-loopback listener, HTTP `/status` returns 403 without `lanAuth`, or 401 for missing or incorrect credentials when authentication is configured. Publishing only to host loopback leaves the container listener unchanged.
- Run `docker compose exec helper oixcloud-external-proxy-program --action refresh` to request a node refresh. The reply `accepted` acknowledges the request. Check `status` for an `ok` value in `nodeRefreshResult` and a newer `lastSuccessAt` before refreshing downstream clients.

#### Manage Helper in a browser

The Linux dashboard at `/manage` shows traffic, connections and port mappings. By default, only loopback connections inside the container are allowed. Connections through a published host port may count as remote. On a trusted LAN, set `lanAuth`, restrict access to the port, add `--web-lan` to the Compose `command` list and recreate the container. Open `http://<host-LAN-IP>:6172/manage` with the actual IP address. Only IP addresses and `localhost` are accepted as hostnames. The dashboard uses plain HTTP. Keep it off the public internet.

**Refresh nodes** shares a limit with the CLI. When a refresh is running or the previous request was accepted less than 10 seconds ago, the web request returns HTTP 429 and the CLI returns `busy`. **Pause updates** pauses page polling only. Scheduled node refreshes continue.

### Read-only filesystem and data volume

Starting with v0.1.8, the official image stores the device identity, cached nodes and port assignments in `/data` by default, even when you change the container user.

Keep `read_only: true` and both `:ro` configuration mounts. Make sure the container user can read and write the persistent `oixcloud-data:/data` volume. Files in `/tmp` cannot replace that volume.

If the logs show both `local control socket unavailable` and `The volume is read only`, or report device storage access denied, run these checks from the deployment directory.

```bash
docker compose exec helper sh -c 'id; echo "HOME=$HOME"; getent passwd "$(id -u)" | cut -d: -f6; ls -ldn /data /data/.config /data/.config/oixcloud-external-proxy-program'
docker inspect "$(docker compose ps -q helper)" --format '{{range .Mounts}}{{println .Destination .RW}}{{end}}'
```

- Look for `/data true`. Check that the container user can read, write and create files in `/data` and its existing state directories. Some directories may still be missing after a failed first start.
- The supplied configuration uses `10001:10001` and `HOME=/data`. On v0.1.7 and earlier, a custom UID can cause Helper to use the home directory reported by `getent`, such as `/home/ubuntu` or `/root`.
- **Before recreating the container**, if the old data is outside `/data`, run `docker compose stop helper` and keep the old container. Privately back up Helper’s data from the previous home directory, including hidden files and port assignments. Migrate it to the writable volume using the same relative paths. Check ownership and permissions. Avoid overwriting existing data or sharing the backup.
- If you are staying on v0.1.7 or earlier and the custom UID points to another home directory, restore `user: "10001:10001"` in Compose after migration. Check that this user can read the configuration and read and write the original volume. Recreating the container alone keeps the existing user setting.
- Keep the original volume. Avoid `docker compose down -v`. Once the data is on persistent storage, run `docker compose up -d --force-recreate helper`, check `--action status` and confirm that nodes are available.

### Files and ports

| Item | Purpose |
|---|---|
| `config.json` | Account and runtime configuration, mounted read-only |
| `custom.conf` | Custom Surge configuration, mounted read-only |
| `oixcloud-data` | Identity keys and node cache |
| `6172/tcp` | Profiles, node lists, and health checks |
| `7200-7399/tcp` | Default mapped node ports |
| `10000-10099/udp` | Configured SOCKS5 UDP relay ports |

To change only the host configuration port, edit the left side, for example `8172:6172/tcp`, and use port `8172` for clients and host-side checks. Changing the container port also requires updating `--listen` under `command`, the right side of the mapping and the image health check variable `OIXCLOUD_SERVE_PORT`. The explicit `--listen` takes precedence over `servePort` in the configuration file.

Compose publishes 200 node TCP ports by default. Check the actual ports in `/list` or the exported Surge profile rather than relying on the current node count. Helper keeps existing node assignments and restores saved ports at startup. Occupied ports are skipped, and older versions can retain higher assignments after node changes

If some nodes report `Connection refused`, check whether their actual ports are published by Compose. For example, ports `7304-7315` are outside the old `7200-7299` mapping. Change the TCP mapping in `compose.yaml` to:

```yaml
      - "7200-7399:7200-7399/tcp"
```

Extend or adjust this mapping further if the actual ports are higher, `mapBasePort` has changed, or fixed listeners use other ports. Allow the same ports through the host firewall. Then recreate the container from the deployment directory:

```sh
docker compose up -d --force-recreate helper
```

`docker compose restart` does not update published ports. Keep the existing `oixcloud-data` volume and configuration; clearing node state is unnecessary

The image runs as a non-root user with a read-only root filesystem and no Linux capabilities

These URLs use HTTP, so HTTP Basic credentials are Base64-encoded rather than encrypted; restrict access to a trusted LAN with a firewall and never expose the service directly to the Internet

### Stop

```bash
docker compose down
```

Also delete persistent data:

```bash
docker compose down -v
```
