# EasyTier for Home Assistant

<p align="center"><img src="custom_components/easytier/brand/icon.png" alt="EasyTier" width="96"></p>

只读监控 EasyTier 节点：本机节点、peer、路由、延迟、流量、NAT 类型和 connector 状态。  
纯 Python 实现，无第三方 Python 依赖，不写入 EasyTier 配置，也不创建 button / switch / select 实体。

![EasyTier topology panel sample](docs/topology-panel.png)

## 功能

- 本机节点设备 + peer 子设备
- Online、延迟、丢包、收发流量、NAT 类型、路由开销 / 路径延迟、连接类型、隧道类型
- 侧边栏拓扑面板：`/easytier-topology`
- 每 30 秒本地轮询，节点离线时实体变为 unavailable，Online binary_sensor 显示为 `off`
- 已在 EasyTier `v2.6.4` 上验证

## 安装

### HACS

在 HACS / Marketplace 中添加仓库：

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

## 前置条件

- Home Assistant `2026.11.0` 或更高版本
- EasyTier standalone RPC portal 已开启，并且 Home Assistant 能访问该端口
- 若启用了 `--rpc-portal-whitelist`，需要加入 Home Assistant 主机 IP / CIDR
- 不需要 `network_secret`
- RPC portal 可读取节点完整配置，请只放在可信网络中，不要暴露到公网

## 拓扑面板

集成加载后会自动注册侧边栏面板 **EasyTier 拓扑**，也可以从集成条目的配置入口打开。

面板会显示：

- 本机节点和所有 peer
- 直连 / 中继路由
- 路径延迟、连接延迟、丢包率、隧道类型
- Connector 状态

## 许可证

MIT
