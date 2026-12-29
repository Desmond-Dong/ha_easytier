# EasyTier Integration for Home Assistant

<p align="center"><img src="custom_components/easytier/brand/icon.png" alt="EasyTier" width="96"></p>

只读监控 EasyTier 节点：本机节点、peer、路由、延迟、流量、NAT 类型、connector 和网络服务状态。<br>
纯 Python 实现，无第三方 Python 依赖，不写入 EasyTier 配置，也不创建 button / switch / select 实体。

| 拓扑 | 流量 |
| :---: | :---: |
| [![拓扑](docs/topology-panel.png)](docs/topology-panel.png) | [![流量](docs/topology-traffic.png)](docs/topology-traffic.png) |
| **路由与转发** | **网络与 ACL** |
| [![路由与转发](docs/topology-routing.png)](docs/topology-routing.png) | [![网络与 ACL](docs/topology-networks.png)](docs/topology-networks.png) |

## 功能

- **本机节点设备**
  - 在线 binary_sensor
  - 汇总：Peer 数、路由数、直连 / 中继 Peer 数、连接数、总收发流量 / 包数、平均延迟、平均路径延迟
  - 节点信息：主机名、版本、虚拟 IPv4、NAT 类型、公网 IP、网络名、实例名、接口 IPv4 / IPv6、节点 ID、实例 ID、监听地址、代理 CIDR
  - Connector：总数、已连接数
- **Peer 子设备**（每个 peer 一个子设备）
  - 在线 binary_sensor
  - 延迟、路径延迟、丢包率、路由开销、下一跳
  - 收发流量 / 包数、连接方式（直连 / 中继）、隧道类型、连接数
  - 虚拟 IPv4、版本、NAT 类型、节点 ID
- **拓扑面板**（侧边栏 **EasyTier 拓扑**，可在集成条目的配置里开关）
  - 4 个标签页：**拓扑**、**流量**、**路由与转发**、**网络与 ACL**
  - 拓扑：节点图（本机节点、peer 直连 / 中继、connector）和 Details（选中节点 / peer / connector 的详细信息，含 STUN、公网 IPv4 / IPv6、鉴权与连接明细）
  - 流量：节点总收发 / 自身 / 转发 / 控制面流量与包数、各 peer 与各实例流量、刷新间速率，可展开全部统计指标
  - 路由与转发：Routes 路由表、Connectors、映射监听、端口转发、TCP 代理
  - 网络与 ACL：公网 IPv6 前缀 / 租约、外部网络、VPN 门户、ACL 规则计数、连接跟踪、全局计数、白名单端口
  - 每 30 秒自动刷新；节点离线时保留上次数据并提示
  - 多个配置条目可切换，支持 `?config_entry=<entry_id>`
- **只读**：不写 EasyTier 配置；不暴露 `NodeInfo.config`、`network_secret`、VPN `client_config`、连接 noise 公钥、`network_secret_digest` 或受信任凭据公钥；诊断信息已脱敏
- 每 30 秒轮询；节点离线时实体变为 unavailable，Online binary_sensor 为 `off`；peer 消失后实体变为 unavailable 但保留，恢复后 ID 不变
- 已在 EasyTier `v2.6.4` 上验证

## 安装

### Marketplace

[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=Desmond-Dong&repository=ha_easytier&category=integration)

或在 **设置 → Marketplace → 添加仓库** 中填入：

`https://github.com/Desmond-Dong/ha_easytier`

然后安装 **EasyTier**。

### 手动安装

把 `custom_components/easytier` 复制到 Home Assistant 配置目录，重启 Home Assistant。

## 配置

1. **设置 → 设备与服务 → 添加集成**
2. 搜索并选择 **EasyTier**
3. 填写 EasyTier 节点的 RPC portal 地址

| 参数 | 必填 | 默认值 | 说明 |
|---|---:|---:|---|
| Host | 是 | – | EasyTier 节点 IP / 主机名 |
| Port | 否 | `15888` | RPC portal 端口 |

集成条目的 **配置**（齿轮）可修改节点地址（Host / Port）并开关侧边栏拓扑面板。

## 前置条件

- Home Assistant `2026.11.0` 或更高版本
- EasyTier standalone RPC portal 已开启，并且 Home Assistant 能访问该端口
- 若启用了 `--rpc-portal-whitelist`，需要加入 Home Assistant 主机 IP / CIDR
- 不需要 `network_secret`
- RPC portal 可读取节点完整配置，请只放在可信网络中，不要暴露到公网

## 许可证

MIT
