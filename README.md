# EasyTier for Home Assistant

<p align="center"><img src="custom_components/easytier/brand/icon.png" alt="EasyTier" width="128"></p>

监控 [EasyTier](https://github.com/EasyTier/EasyTier) 组网节点的 Home Assistant 自定义集成（custom integration）。
它通过纯 Python 直接连接 EasyTier 的 standalone RPC portal（默认 TCP 15888），只读获取节点、路由和 peer 连接信息，不修改任何 EasyTier 配置，也没有第三方 Python 依赖。

典型用途：在 Home Assistant 仪表盘和自动化中观察 EasyTier 节点是否在线、各 peer 的延迟 / 丢包 / 流量、直连或中继状态、NAT 类型和路由路径，并在节点离线或链路质量变差时发送通知。

## 支持的设备

- EasyTier 节点（standalone RPC portal，默认端口 15888）。
- 已在 EasyTier v2.6.4（`2.6.4-8428a89d`）上测试。
- 需要能通过 TCP 访问节点的 RPC portal。

## 不支持的设备

- 没有开启 RPC portal 或端口不可达的 EasyTier 节点。
- 需要写入、切换节点配置或控制 EasyTier 的场景（本集成是只读的）。
- 与 v2.6.4 RPC 协议字段不兼容的版本可能无法读取部分字段；缺失字段会尽量回退为空值或 `unknown`。

## 前置条件

1. **Home Assistant**：2026.11.0 或更高版本。
2. **EasyTier 节点**：已在 EasyTier v2.6.4（`2.6.4-8428a89d`）上验证；需要开启 standalone RPC portal，并确保 Home Assistant 主机可以通过 TCP 访问该端口（默认 `15888`）。
3. **RPC portal 监听地址**：如果 Home Assistant 与 EasyTier 不在同一台机器上，RPC portal 必须监听在 Home Assistant 可访问的地址上。EasyTier 中只写端口号（例如 `--rpc-portal 15888`）只监听 localhost；跨主机访问请显式绑定局域网或指定地址，例如 `--rpc-portal 0.0.0.0:15888` 或 `--rpc-portal <节点局域网IP>:15888`。
4. **RPC portal 白名单**：如果启用了 `--rpc-portal-whitelist`，必须把 Home Assistant 主机的 IP/CIDR 加入白名单，例如 `--rpc-portal-whitelist 192.168.1.10/32`（多个地址用逗号分隔）。EasyTier v2.6.4 的 RPC portal 只支持 IP 白名单，没有 token 鉴权；配置集成时也不需要填写 `network_secret`。
5. **安全提醒**：RPC portal 可以读取节点完整配置（包括 `network_secret`），请只在可信局域网内开放并配置白名单或防火墙，不要直接暴露到公网。本集成只执行只读 RPC 调用。

<!-- ha-marketplace:exclude-start -->
## 安装

### 通过 HACS / Marketplace

1. 在 Home Assistant 中打开 **HACS** 或 **Marketplace**。
2. 添加本仓库，搜索 **EasyTier** 并安装。
3. 首次安装后可直接在 **设置 → 设备与服务** 中添加集成；更新或移除后如果 Home Assistant 提示需要重启，请按提示重启。

### 手动安装

1. 复制 `custom_components/easytier` 到 Home Assistant 配置目录的 `custom_components/easytier`。
2. 重启 Home Assistant。
3. 进入 **设置 → 设备与服务 → 添加集成**，搜索 **EasyTier**。
<!-- ha-marketplace:exclude-end -->

## 配置

本集成通过 UI 配置，不需要编辑 `configuration.yaml`。

1. 进入 **设置 → 设备与服务**。
2. 点击 **添加集成**，搜索并选择 **EasyTier**。
3. 填写节点的 RPC portal 地址并提交。
4. 集成会连接节点、读取网络实例，并自动创建本机节点设备和当前存在的 peer 设备。

### 配置参数

| 字段 | 必填 | 默认值 | 说明 |
|---|---|---|---|
| 主机 (`host`) | 是 | – | Home Assistant 可访问的 EasyTier 节点 IP 地址或主机名。 |
| 端口 (`port`) | 否 | `15888` | EasyTier RPC portal 端口。 |

本集成不使用 token 或 `network_secret`：EasyTier v2.6.4 的 standalone RPC portal 没有 token 鉴权，只通过 IP 白名单限制访问，因此配置表单只包含 `host` 和 `port`。

## 配置选项

本集成没有 options flow，也没有需要调整的可选设置。轮询间隔固定为 30 秒，不作为配置项暴露。

### 拓扑图面板

集成加载后会注册一个只读的侧边栏面板 **EasyTier 拓扑**（路径 `/easytier-topology`），也可以在集成条目的 **配置**（Configure）入口打开（会携带当前配置条目的 `config_entry` 参数）。面板通过需要登录认证的 `/api/easytier/topology` 接口读取当前 coordinator 数据，显示：

- 本机节点和当前所有 peer，以及 peer 之间的直连 / 中继路由关系。
- 每条路由的路径延迟、连接延迟、丢包率、路由开销、下一跳和隧道类型。
- 每个 peer 的连接明细（隧道、地址、延迟、丢包、流量）。
- 本机配置的 connector 及连接状态。
- 多个 EasyTier 配置条目可以在面板顶部切换；节点不可用时显示上一次获取的拓扑并给出提示。

面板每 30 秒自动刷新，也可以手动点击刷新。面板只读取 coordinator 已经获取的数据，不会向 EasyTier 节点发送写入请求，也不会创建 button、switch 或 select 实体。面板只包含节点、peer、路由和 connector 的展示字段，不包含 `NodeInfo.config` 或 `network_secret`。

集成使用节点网络实例 UUID 作为配置条目的唯一 ID，因此同一节点换 IP 后不会重复创建条目。需要修改地址时，在集成条目菜单选择 **重新配置**（Reconfigure），它会验证新地址上的节点是否仍是同一个 EasyTier 节点。

## 支持的功能

### 设备模型

- 一个配置条目对应一个 EasyTier 节点。
- 本机节点是一个顶层 service 设备，可点击进入设备页面查看节点自身信息和跨 peer 聚合的全局组网信息。
- 每个 peer 是本机节点下的子设备（child device），在集成页面中缩进显示在本机设备下方；每个 peer 设备展示各自的链路指标，便于在仪表盘上同时查看全局和单节点状态。peer 版本仍通过 Version 传感器提供。
- peer 设备会在发现新 peer 时动态创建；peer 消失后，它的普通传感器会变为不可用（unavailable），实体注册表和历史记录保留，重新出现后自动恢复。peer 的 **Online** 是 connectivity binary_sensor，会保持可用并显示为 `off`，以便区分“peer 离线”和“实体不可用”。

本机节点设备使用配置条目 ID 生成稳定的设备标识，不依赖 EasyTier 的实例 UUID（该 UUID 可能在 EasyTier 重启后变化）。从旧版本升级时会自动合并重复的本机设备，并把 peer 子设备恢复到当前本机设备下。

### 本机节点设备

| 实体 | 平台 / 类型 | 说明 |
|---|---|---|
| Online | binary_sensor（connectivity） | 节点 RPC portal 是否可达。 |
| Peer count / Route count | sensor（measurement） | 当前 peer 数和路由数。 |
| Direct peers / Relayed peers | sensor（measurement） | 直连 / 中继 peer 数量；属性包含对应 peer 主机名列表。 |
| Total connections | sensor（measurement） | 所有 peer 的连接总数；属性包含每个 peer 的连接数。 |
| Total received traffic / Total sent traffic | B（data_size, total_increasing） | 所有 peer 的累计接收 / 发送流量；属性包含每个 peer 的流量。 |
| Average latency | ms（duration, measurement） | 所有 peer 的平均连接延迟；属性包含最小/最大延迟和每个 peer 的延迟。 |
| Connector count / Connected connectors | sensor（measurement） | 已配置 / 已连接的 connector 数量；Connector count 属性包含每个 connector 的 URL 和状态。 |
| Hostname | sensor（diagnostic） | 节点主机名。 |
| Version | sensor（diagnostic） | EasyTier 版本；属性包含 feature flags。 |
| Virtual IPv4 | sensor（diagnostic） | 节点虚拟网卡地址/前缀。 |
| NAT type | sensor（enum, diagnostic） | UDP NAT 类型；属性包含 TCP NAT 类型。 |
| Public IP | sensor（diagnostic） | 公网 IPv4；属性包含全部公网地址。 |
| Network name | sensor（diagnostic） | EasyTier 网络名称。 |
| Instance name | sensor（diagnostic） | 网络实例名称；属性包含配置来源和配置权限。 |
| Interface IPv4 | sensor（diagnostic） | 物理网卡 IPv4 地址。 |
| Interface IPv6 | sensor（diagnostic） | 物理网卡 IPv6 地址；属性包含公网 IPv6 和 IPv6 前缀。 |
| Node ID | sensor（diagnostic） | 节点 peer_id。 |
| Instance ID | sensor（diagnostic） | 网络实例 UUID。 |
| Listen addresses | sensor（diagnostic） | 监听地址列表。 |
| Proxy CIDRs | sensor（diagnostic） | 代理网段列表。 |
| Total received packets / Total sent packets | sensor（diagnostic） | 所有 peer 的累计接收 / 发送包数。 |
| Average path latency | ms（duration, diagnostic） | 所有 peer 的平均路由路径延迟；属性包含最小/最大路径延迟和每个 peer 的路径延迟。 |

### 每个 peer 设备

主要实体：

| 实体 | 单位 / 类型 | 说明 |
|---|---|---|
| Online | binary_sensor（connectivity） | peer 当前是否出现在 peer 列表中。 |
| Latency | ms（duration） | 当前连接延迟。 |
| Packet loss | % | 当前连接丢包率。 |
| Received traffic / Sent traffic | B（data_size, total_increasing） | 累计接收 / 发送字节数。 |
| Connection | enum | 直连（direct）或中继（relayed）。 |
| Tunnel | enum | 隧道类型（TCP / UDP / WebSocket / QUIC / KCP / 其他）。 |

诊断实体：

| 实体 | 说明 |
|---|---|
| Virtual IPv4 | 虚拟 IP/前缀；属性包含 IPv6、公网 IPv6、代理网段和实例 ID。 |
| Version | peer EasyTier 版本；属性包含 feature flags。 |
| NAT type | UDP NAT 类型；属性包含 TCP NAT 类型和公网地址。 |
| Route cost | 路由开销；属性包含 latency-first 路由开销。 |
| Path latency | 路由路径延迟（ms）；属性包含 latency-first 路径延迟。 |
| Next hop | 下一跳是直连还是中继；属性包含下一跳 hostname、peer_id 以及 latency-first 下一跳。 |
| Node ID | peer_id。 |
| Connections | 连接数；属性包含默认连接、直连连接、认证等级、身份类型，以及每条连接的隧道、地址、延迟、丢包、流量和包数明细。 |
| Received packets / Sent packets | 累计接收 / 发送包数。 |

### 触发器、条件与动作

本集成是只读的，不提供触发器、条件或动作（actions），也不提供 button、switch、select 等控制实体。自动化可以直接使用上述 sensor 和 binary_sensor。

## EasyTier automation examples

下面示例展示如何使用 EasyTier 的 sensor 和 binary_sensor 创建自动化。请在 **设置 → 自动化与场景** 中创建自动化；把示例中的实体 ID 替换为实际生成的 ID。

### Automation: 节点离线时发送通知

节点 RPC portal 持续无法访问时发送持久通知。

- **Trigger**：EasyTier 节点的 Online binary_sensor 变为 `off`，并持续 2 分钟。
- **Action**：发送持久通知。

<details>
<summary>YAML example for the node offline automation</summary>

```yaml
alias: EasyTier node offline
triggers:
  - trigger: state
    entity_id: binary_sensor.example_node_online
    to: "off"
    for:
      minutes: 2
actions:
  - action: notify.persistent_notification
    data:
      title: EasyTier 节点离线
      message: EasyTier 节点的 RPC portal 已超过 2 分钟无法访问。
```
</details>

### Automation: peer 延迟持续偏高时发送通知

某个 peer 的延迟连续 5 分钟高于 100 ms 时发送持久通知。

- **Trigger**：peer 的 Latency sensor 数值高于 100，并持续 5 分钟。
- **Action**：发送持久通知。

<details>
<summary>YAML example for the high latency automation</summary>

```yaml
alias: EasyTier peer latency high
triggers:
  - trigger: numeric_state
    entity_id: sensor.example_peer_latency
    above: 100
    for:
      minutes: 5
actions:
  - action: notify.persistent_notification
    data:
      title: EasyTier 链路延迟偏高
      message: 某 peer 的延迟已连续 5 分钟高于 100 ms。
```
</details>

## 数据更新

- 集成采用本地轮询（local polling），固定每 30 秒刷新一次；轮询间隔不作为配置项暴露。
- 每次刷新建立一条到 RPC portal 的 TCP 连接，依次读取节点信息、peer 列表和路由列表，然后关闭连接。
- 连接和 RPC 超时时间为 5 秒。
- 节点不可达时，节点和 peer 的普通传感器变为 unavailable，节点和 peer 的 Online connectivity binary_sensor 保持可用并显示为 `off`；恢复后自动恢复。
- peer 或路由读取失败时，会保留上一轮数据并只记录一次警告，恢复后记录恢复日志。
- 动态发现新 peer 时会自动添加对应实体；peer 消失后，其实体保留，普通传感器为 unavailable，Online binary_sensor 为 `off`。

## 已知限制

- EasyTier RPC portal 使用 IP 白名单限制客户端，v2.6.4 没有 token 鉴权；本集成只做只读调用，不提供任何写入或控制能力。
- 侧边栏拓扑图面板需要 Home Assistant 的 `frontend`、`http` 和 `panel_custom` 组件；这些是 Home Assistant 自带组件，集成会在加载时自动依赖它们。若前端资源注册失败，集成本身仍可正常使用，日志中会记录 warning。
- 节点配置中的 `config` 字段包含 `network_secret`，集成只在解析网络名称时读取它，不会保存它，也不会把它放入实体属性、日志或 diagnostics；diagnostics 会对 `config`、`network_secret`、`network_name` 等字段脱敏。
- 一个节点存在多个网络实例时，只监控第一个实例，并记录一次 warning。
- 节点没有提供 Web 管理页面，因此设备信息中不设置 `configuration_url`。
- 不同 EasyTier 版本的 RPC 字段可能变化；本实现针对 v2.6.4 验证，缺失字段会尽量回退。
- 仅支持 Home Assistant 2026.11.0 及以上版本（配置流使用 Home Assistant 的 Probatio 校验库）。

## 故障排除

<details>
<summary>添加集成时提示 “Failed to connect to the EasyTier RPC portal.”</summary>

### 现象

配置表单提交后显示无法连接。

#### 原因

Home Assistant 无法通过 TCP 访问节点的 RPC portal，或者节点没有运行。

#### 解决方法

1. 确认 EasyTier 节点正在运行。
2. 确认节点的 RPC portal 已开启，端口通常是 `15888`。
3. 如果 Home Assistant 与 EasyTier 不在同一台机器上，确认 RPC portal 监听在 HA 可访问的地址（例如 `--rpc-portal 0.0.0.0:15888` 或节点局域网 IP），而不是只监听 localhost。
4. 如果配置了 `--rpc-portal-whitelist`，确认已加入 Home Assistant 主机的 IP/CIDR。
5. 在 Home Assistant 所在主机上测试到节点 IP 和端口的 TCP 连通性。
6. 检查防火墙、ACL 或端口转发是否允许访问。
</details>

<details>
<summary>节点在线但没有任何 peer 实体</summary>

### 现象

本机节点设备已创建，但没有出现 peer 设备。

#### 原因

当前 EasyTier 网络里没有其他在线 peer，或者 peer 列表读取失败。

#### 解决方法

1. 确认其他 EasyTier 节点已加入同一网络并在线。
2. 查看 Home Assistant 日志中是否有 `failed to refresh peers/routes` 警告。
3. 等待下一次 30 秒轮询；新 peer 出现后会自动创建设备和实体。
</details>

<details>
<summary>peer 实体显示 unavailable</summary>

### 现象

某个 peer 的实体变成不可用。

#### 原因

该 peer 已从 EasyTier 的 peer 列表中消失，或者节点暂时不可达。

#### 解决方法

1. 检查该 peer 节点是否在线、网络是否连通。
2. 如果只是节点 RPC 暂时不可达，等待轮询恢复后实体会自动恢复。
3. 如果 peer 确实已离开网络，普通传感器保留为 unavailable 是预期行为；peer 的 Online binary_sensor 会显示为 `off`，重新加入后会自动恢复。
</details>

<details>
<summary>NAT type 显示 unknown</summary>

### 现象

节点或 peer 的 NAT type 为 `Unknown`。

#### 原因

节点没有返回有效的 STUN NAT 类型，或 EasyTier 版本使用了未知的枚举值。

#### 解决方法

1. 确认节点能正常完成 EasyTier 的 NAT 探测。
2. 确认 EasyTier 版本与集成测试版本（v2.6.4）兼容。
3. 如果其他功能正常，未知 NAT 类型不影响基本监控。
</details>

<details>
<summary>升级后提示需要更新的 Home Assistant 版本</summary>

### 现象

HACS 或 Marketplace 提示当前 Home Assistant 版本过低。

#### 原因

本集成要求 Home Assistant 2026.11.0 或更高版本。

#### 解决方法

先升级 Home Assistant Core，再安装或更新本集成。
</details>

## 社区说明

- 本集成由社区维护，不是 Home Assistant 官方集成。
- 已在 EasyTier v2.6.4 上验证；Home Assistant 2026.12.3 上的基础版本验收通过，当前版本待部署验证，其他兼容版本欢迎反馈。
- 问题反馈与功能请求请使用 GitHub issue tracker：<https://github.com/Desmond-Dong/ha_easytier/issues>。

## 移除集成

1. 进入 **设置 → 设备与服务**。
2. 找到 **EasyTier** 集成条目，打开菜单并选择 **删除**。
3. 确认删除。该操作会移除集成创建的节点设备、peer 设备和实体。
4. 如果需要彻底清理，可删除 `custom_components/easytier` 文件夹并重启 Home Assistant。

移除集成不需要在 EasyTier 节点上做任何清理，因为集成从未修改节点配置。

<!-- ha-marketplace:exclude-start -->
## 开发与测试

- 开发计划与协议说明：`PLAN.md`
- 验收记录：`ACCEPTANCE-129.md`
- 本地校验：Python 语法编译、JSON 校验，以及针对测试 EasyTier 节点的只读解析测试。
- 部署到测试或生产 Home Assistant 前需要明确确认；不要未经批准部署到生产环境。
<!-- ha-marketplace:exclude-end -->
