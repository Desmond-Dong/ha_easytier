const REFRESH_MS = 30000;
const PANEL_TAG = "easytier-topology-panel";

const STRINGS = {
  en: {
    title: "EasyTier Topology",
    subtitle: "Read-only view of peers, routes, traffic, statistics, and network services",
    tab_topology: "Topology",
    tab_traffic: "Traffic",
    tab_routing: "Routing & forwarding",
    tab_networks: "Networks & ACL",
    auto_refresh: "Auto-refreshes every 30 seconds",
    refresh: "Refresh",
    refreshing: "Refreshing…",
    updated: "Updated",
    no_entries: "No loaded EasyTier entries were found.",
    entry: "Node",
    unavailable: "Unavailable",
    stale: "The EasyTier node is unavailable; showing the last known topology.",
    local_node: "Local node",
    peers: "Peers",
    direct: "Direct",
    relayed: "Relayed",
    avg_latency: "Avg latency",
    connectors: "Connectors",
    connector_summary: "Connected connectors",
    graph: "Topology graph",
    details: "Details",
    route_table: "Routes",
    connector_list: "Connectors",
    legend_direct: "Direct",
    legend_relayed: "Relayed route",
    legend_connector: "Connector",
    no_peers: "No peers reported.",
    no_connectors: "No connectors configured.",
    select_hint: "Click a node or connector to inspect its details.",
    hostname: "Hostname",
    peer_id: "Peer ID",
    instance: "Instance",
    version: "Version",
    virtual_ipv4: "Virtual IPv4",
    virtual_ipv6: "Virtual IPv6",
    interface_ipv4: "Interface IPv4",
    interface_ipv6: "Interface IPv6",
    public_ips: "Public IPs",
    nat_type: "NAT (UDP / TCP)",
    listen_addresses: "Listen addresses",
    proxy_cidrs: "Proxy CIDRs",
    features: "Features",
    connection: "Connection",
    latency: "Latency",
    path_latency: "Path latency",
    packet_loss: "Packet loss",
    tunnel: "Tunnel",
    next_hop: "Next hop",
    route_cost: "Route cost",
    connections: "Connections",
    status: "Status",
    url: "URL",
    local: "Local",
    direct_connection: "Direct connection",
    relayed_route: "Relayed route",
    no_route: "No route",
    connected: "Connected",
    disconnected: "Disconnected",
    connecting: "Connecting",
    unknown: "Unknown",
    rx: "Received",
    tx: "Sent",
    from: "From",
    to: "To",
    address: "Address",
    loading: "Loading topology…",
    error_loading: "Unable to load topology data.",
    retry: "Retry",
    ms: "ms",
    cost: "cost",
    none: "—",
    selected: "Selected",
    connector: "Connector",
    route_from_local: "From local node",
    relayed_via: "via",
    peer: "Peer",
    close: "Close",
    network_name: "Network",
    instance_id: "Instance ID",
    instance_source: "Instance source",
    config_permission: "Config permission",
    virtual_ipv6_prefix: "IPv6 prefix",
    public_ipv4: "Public IPv4",
    public_ipv6: "Public IPv6",
    tcp_ports: "TCP ports",
    udp_ports: "UDP ports",
    reported_listeners: "Reported listeners",
    stun_ports: "STUN port range",
    stun_updated: "STUN updated",
    is_client: "Client",
    secure_auth_level: "Secure auth level",
    peer_identity_type: "Identity type",
    connection_network: "Connection network",
    local_peer_id: "Local peer ID",
    local_address: "Local address",
    resolved_remote: "Resolved remote",
    default_connection: "Default connection",
    direct_connections: "Direct connections",
    latency_first_next_hop: "Latency-first next hop",
    latency_first_cost: "Latency-first cost",
    latency_first_path_latency: "Latency-first path latency",
    traffic: "Traffic usage",
    traffic_subtitle: "Node counters, per-peer and per-instance usage; rates are computed between refreshes",
    node_traffic: "Node traffic",
    peer_traffic: "Per-peer traffic",
    instance_traffic: "Per-instance traffic",
    traffic_rate_hint: "Rates appear after the next refresh.",
    total_rx: "Total received",
    total_tx: "Total sent",
    self_rx: "Self received",
    self_tx: "Self sent",
    forwarded: "Forwarded",
    control_rx: "Control received",
    control_tx: "Control sent",
    rx_rate: "RX rate",
    tx_rate: "TX rate",
    rx_packets: "RX packets",
    tx_packets: "TX packets",
    stats_metrics: "All statistics metrics",
    metric: "Metric",
    labels: "Labels",
    value: "Value",
    rate: "Rate",
    no_traffic: "No traffic statistics reported.",
    no_peer_traffic: "No peer traffic reported.",
    no_instance_traffic: "No per-instance traffic reported.",
    peer_traffic_note: "Selected peer connection counters",
    public_ipv6_subtitle: "Provider prefix and leases",
    provider_prefix: "Provider prefix",
    leases: "Leases",
    leased_address: "Leased address",
    valid_until: "Valid until",
    reused: "Reused",
    no_public_ipv6: "No public IPv6 information reported.",
    no_leases: "No leases.",
    foreign_networks: "Foreign networks",
    local_foreign_networks: "Local",
    global_foreign_networks: "Global",
    foreign_summary: "Summary",
    my_peer_id: "Local peer ID",
    network_count: "Networks",
    peer_count: "Peers",
    last_updated: "Last updated",
    no_foreign_networks: "No foreign networks reported.",
    network_services: "Network services",
    vpn_portal: "VPN portal",
    vpn_type: "VPN type",
    connected_clients: "Connected clients",
    no_vpn_portal: "VPN portal is not enabled.",
    mapped_listeners: "Mapped listeners",
    no_mapped_listeners: "No mapped listeners reported.",
    port_forwards: "Port forwards",
    bind_address: "Bind address",
    destination_address: "Destination",
    protocol: "Protocol",
    no_port_forwards: "No port forwards configured.",
    tcp_proxy: "TCP proxy",
    transport: "Transport",
    source_address: "Source",
    state: "State",
    started_at: "Started",
    no_tcp_proxy: "No active TCP proxy connections.",
    acl: "Access control (ACL)",
    acl_rules: "Rules",
    acl_conn_track: "Connection tracking",
    acl_global: "Global counters",
    acl_whitelist: "Whitelist ports",
    rule: "Rule",
    action: "Action",
    priority: "Priority",
    enabled: "Enabled",
    stateful: "Stateful",
    ports: "Ports",
    source_ips: "Source IPs",
    destination_ips: "Destination IPs",
    packet_count: "Packets",
    byte_count: "Bytes",
    created_at: "Created",
    last_seen: "Last seen",
    no_acl_stats: "No ACL statistics reported.",
    no_acl_rules: "No ACL rules reported.",
    no_acl_conn_track: "No tracked ACL connections.",
    no_acl_whitelist: "No whitelist ports configured.",
    yes: "Yes",
    no: "No",
  },
  zh: {
    title: "EasyTier 拓扑",
    subtitle: "只读查看 peer、路由、流量、统计和网络服务",
    tab_topology: "拓扑",
    tab_traffic: "流量",
    tab_routing: "路由与转发",
    tab_networks: "网络与 ACL",
    auto_refresh: "每 30 秒自动刷新",
    refresh: "刷新",
    refreshing: "正在刷新…",
    updated: "更新时间",
    no_entries: "没有已加载的 EasyTier 配置条目。",
    entry: "节点",
    unavailable: "不可用",
    stale: "EasyTier 节点当前不可用，正在显示上一次获取的拓扑。",
    local_node: "本机节点",
    peers: "Peers",
    direct: "直连",
    relayed: "中继",
    avg_latency: "平均延迟",
    connectors: "Connectors",
    connector_summary: "已连接 Connector",
    graph: "拓扑图",
    details: "详情",
    route_table: "路由",
    connector_list: "Connector 列表",
    legend_direct: "直连",
    legend_relayed: "中继路由",
    legend_connector: "Connector",
    no_peers: "当前没有 peer。",
    no_connectors: "当前没有配置 connector。",
    select_hint: "点击节点或 connector 查看详情。",
    hostname: "主机名",
    peer_id: "Peer ID",
    instance: "实例名称",
    version: "版本",
    virtual_ipv4: "虚拟 IPv4",
    virtual_ipv6: "虚拟 IPv6",
    interface_ipv4: "网卡 IPv4",
    interface_ipv6: "网卡 IPv6",
    public_ips: "公网 IP",
    nat_type: "NAT（UDP / TCP）",
    listen_addresses: "监听地址",
    proxy_cidrs: "代理网段",
    features: "Feature flags",
    connection: "连接方式",
    latency: "延迟",
    path_latency: "路径延迟",
    packet_loss: "丢包率",
    tunnel: "隧道",
    next_hop: "下一跳",
    route_cost: "路由开销",
    connections: "连接",
    status: "状态",
    url: "URL",
    local: "本机",
    direct_connection: "直连",
    relayed_route: "中继路由",
    no_route: "无路由",
    connected: "已连接",
    disconnected: "未连接",
    connecting: "连接中",
    unknown: "未知",
    rx: "接收",
    tx: "发送",
    from: "起点",
    to: "终点",
    address: "地址",
    loading: "正在加载拓扑…",
    error_loading: "无法加载拓扑数据。",
    retry: "重试",
    ms: "ms",
    cost: "开销",
    none: "—",
    selected: "已选择",
    connector: "Connector",
    route_from_local: "来自本机节点",
    relayed_via: "经由",
    peer: "Peer",
    close: "关闭",
    network_name: "网络名",
    instance_id: "实例 ID",
    instance_source: "实例来源",
    config_permission: "配置权限",
    virtual_ipv6_prefix: "IPv6 前缀",
    public_ipv4: "公网 IPv4",
    public_ipv6: "公网 IPv6",
    tcp_ports: "TCP 端口",
    udp_ports: "UDP 端口",
    reported_listeners: "上报监听地址",
    stun_ports: "STUN 端口范围",
    stun_updated: "STUN 更新时间",
    is_client: "客户端",
    secure_auth_level: "安全认证级别",
    peer_identity_type: "身份类型",
    connection_network: "连接网络",
    local_peer_id: "本端 Peer ID",
    local_address: "本地地址",
    resolved_remote: "解析后远端地址",
    default_connection: "默认连接",
    direct_connections: "直连连接 ID",
    latency_first_next_hop: "最低延迟下一跳",
    latency_first_cost: "最低延迟开销",
    latency_first_path_latency: "最低延迟路径延迟",
    traffic: "流量使用",
    traffic_subtitle: "节点计数、各 Peer 与各实例流量；速率按刷新间隔计算",
    node_traffic: "节点流量",
    peer_traffic: "各 Peer 流量",
    instance_traffic: "各实例流量",
    traffic_rate_hint: "速率将在下次刷新后显示。",
    total_rx: "总接收",
    total_tx: "总发送",
    self_rx: "本机接收",
    self_tx: "本机发送",
    forwarded: "转发",
    control_rx: "控制面接收",
    control_tx: "控制面发送",
    rx_rate: "接收速率",
    tx_rate: "发送速率",
    rx_packets: "接收包数",
    tx_packets: "发送包数",
    stats_metrics: "全部统计指标",
    metric: "指标",
    labels: "标签",
    value: "数值",
    rate: "速率",
    no_traffic: "未报告流量统计。",
    no_peer_traffic: "未报告 peer 流量。",
    no_instance_traffic: "未报告实例流量。",
    peer_traffic_note: "当前选中连接的计数",
    public_ipv6_subtitle: "分配前缀与租约",
    provider_prefix: "分配前缀",
    leases: "租约",
    leased_address: "租约地址",
    valid_until: "有效期至",
    reused: "复用",
    no_public_ipv6: "未报告公网 IPv6 信息。",
    no_leases: "无租约。",
    foreign_networks: "外部网络",
    local_foreign_networks: "本地",
    global_foreign_networks: "全局",
    foreign_summary: "汇总",
    my_peer_id: "本网络 Peer ID",
    network_count: "网络数",
    peer_count: "Peer 数",
    last_updated: "更新时间",
    no_foreign_networks: "未报告外部网络。",
    network_services: "网络服务",
    vpn_portal: "VPN 门户",
    vpn_type: "VPN 类型",
    connected_clients: "已连接客户端",
    no_vpn_portal: "未启用 VPN 门户。",
    mapped_listeners: "映射监听",
    no_mapped_listeners: "未报告映射监听。",
    port_forwards: "端口转发",
    bind_address: "监听地址",
    destination_address: "目标地址",
    protocol: "协议",
    no_port_forwards: "未配置端口转发。",
    tcp_proxy: "TCP 代理",
    transport: "传输",
    source_address: "源地址",
    state: "状态",
    started_at: "开始时间",
    no_tcp_proxy: "无活动 TCP 代理连接。",
    acl: "访问控制（ACL）",
    acl_rules: "规则",
    acl_conn_track: "连接跟踪",
    acl_global: "全局计数",
    acl_whitelist: "白名单端口",
    rule: "规则",
    action: "动作",
    priority: "优先级",
    enabled: "启用",
    stateful: "有状态",
    ports: "端口",
    source_ips: "源 IP",
    destination_ips: "目标 IP",
    packet_count: "包数",
    byte_count: "字节数",
    created_at: "创建时间",
    last_seen: "最近出现",
    no_acl_stats: "未报告 ACL 统计。",
    no_acl_rules: "未报告 ACL 规则。",
    no_acl_conn_track: "无 ACL 跟踪连接。",
    no_acl_whitelist: "未配置白名单端口。",
    yes: "是",
    no: "否",
  },
};

const NAT_LABELS = {
  en: {
    0: "Unknown",
    1: "Open internet",
    2: "No PAT",
    3: "Full cone",
    4: "Restricted",
    5: "Port restricted",
    6: "Symmetric",
    7: "Symmetric UDP firewall",
    8: "Symmetric easy inc",
    9: "Symmetric easy dec",
  },
  zh: {
    0: "未知",
    1: "公网",
    2: "无 PAT",
    3: "Full cone",
    4: "Restricted",
    5: "Port restricted",
    6: "Symmetric",
    7: "Symmetric UDP firewall",
    8: "Symmetric easy inc",
    9: "Symmetric easy dec",
  },
};

const CONNECTOR_STATUS = {
  0: { key: "connected", en: "Connected", zh: "已连接" },
  1: { key: "disconnected", en: "Disconnected", zh: "未连接" },
  2: { key: "connecting", en: "Connecting", zh: "连接中" },
};

const PERMISSION_LABELS = {
  en: { read_only: "Read-only", no_delete: "No delete", read_write: "Read/write" },
  zh: { read_only: "只读", no_delete: "禁止删除", read_write: "可读写" },
};

const CONFIG_SOURCE_LABELS = {
  en: { user: "User", webhook: "Webhook", unspecified: "Unspecified" },
  zh: { user: "用户", webhook: "Webhook", unspecified: "未指定" },
};

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (character) => {
    switch (character) {
      case "&":
        return "&amp;";
      case "<":
        return "&lt;";
      case ">":
        return "&gt;";
      case '"':
        return "&quot;";
      case "'":
        return "&#39;";
      default:
        return character;
    }
  });
}

function asArray(value) {
  return Array.isArray(value) ? value : [];
}

function hasValue(value) {
  return value !== null && value !== undefined && value !== "";
}

function truncate(value, maxLength = 22) {
  const text = String(value ?? "");
  if (text.length <= maxLength) {
    return text;
  }
  return `${text.slice(0, Math.max(1, maxLength - 1))}…`;
}

function formatLatency(value) {
  if (!hasValue(value)) {
    return "—";
  }
  const number = Number(value);
  if (!Number.isFinite(number)) {
    return "—";
  }
  const digits = number < 10 ? 2 : 1;
  return `${number.toFixed(digits).replace(/\.0+$/, "")} ms`;
}

function formatPercent(value) {
  if (!hasValue(value)) {
    return "—";
  }
  const number = Number(value);
  if (!Number.isFinite(number)) {
    return "—";
  }
  const percent = number * 100;
  return `${percent.toFixed(percent === 0 ? 0 : 2)}%`;
}

function formatBytes(value) {
  if (!hasValue(value)) {
    return "—";
  }
  let number = Number(value);
  if (!Number.isFinite(number)) {
    return "—";
  }
  const units = ["B", "KiB", "MiB", "GiB", "TiB"];
  let unitIndex = 0;
  while (number >= 1024 && unitIndex < units.length - 1) {
    number /= 1024;
    unitIndex += 1;
  }
  return `${number.toFixed(unitIndex === 0 ? 0 : 1)} ${units[unitIndex]}`;
}

function formatNumber(value, fallback = "—") {
  if (!hasValue(value)) {
    return fallback;
  }
  return String(value);
}

function listValue(value, separator = ", ") {
  const items = asArray(value).filter(hasValue);
  return items.length ? items.join(separator) : "—";
}

function formatByteRate(value) {
  if (!hasValue(value)) {
    return "—";
  }
  let number = Number(value);
  if (!Number.isFinite(number)) {
    return "—";
  }
  const units = ["B/s", "KiB/s", "MiB/s", "GiB/s", "TiB/s"];
  let unitIndex = 0;
  while (number >= 1024 && unitIndex < units.length - 1) {
    number /= 1024;
    unitIndex += 1;
  }
  const digits = unitIndex === 0 ? (number < 10 ? 1 : 0) : 1;
  return `${number.toFixed(digits)} ${units[unitIndex]}`;
}

function formatCountRate(value) {
  if (!hasValue(value)) {
    return "—";
  }
  const number = Number(value);
  if (!Number.isFinite(number)) {
    return "—";
  }
  return `${number.toFixed(number < 10 ? 2 : 1).replace(/\.0+$/, "")}/s`;
}

function formatTimestamp(value) {
  if (!hasValue(value)) {
    return "—";
  }
  const number = Number(value);
  if (!Number.isFinite(number) || number <= 0) {
    return "—";
  }
  const date = new Date(number * 1000);
  if (Number.isNaN(date.getTime())) {
    return String(value);
  }
  return date.toLocaleString([], {
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  });
}

function formatBool(value, t) {
  return value ? t("yes") : t("no");
}

function shortId(value, length = 8) {
  if (!hasValue(value)) {
    return "—";
  }
  const text = String(value);
  return text.length > length ? `${text.slice(0, length)}…` : text;
}

function isByteMetric(name) {
  return String(name || "").includes("bytes");
}

function formatMetricValue(name, value) {
  if (!hasValue(value)) {
    return "—";
  }
  return isByteMetric(name) ? formatBytes(value) : formatNumber(value);
}

function formatMetricRate(name, rate) {
  if (!hasValue(rate)) {
    return "—";
  }
  return isByteMetric(name) ? formatByteRate(rate) : formatCountRate(rate);
}

function metricTotal(entry, name) {
  let value = 0;
  let found = false;
  let rate = 0;
  let hasRate = false;
  for (const metric of asArray(entry.stats)) {
    if (metric.name !== name) {
      continue;
    }
    const number = Number(metric.value);
    if (Number.isFinite(number)) {
      value += number;
      found = true;
    }
    if (hasValue(metric.rate_per_second) && Number.isFinite(Number(metric.rate_per_second))) {
      rate += Number(metric.rate_per_second);
      hasRate = true;
    }
  }
  return { present: found, value: found ? value : null, rate: hasRate ? rate : null };
}

function sumMetricByLabel(entry, metricName, labelKey, labelValue, rateField = "value") {
  let total = 0;
  let found = false;
  for (const metric of asArray(entry.stats)) {
    if (metric.name !== metricName) {
      continue;
    }
    if (metric.labels?.[labelKey] !== labelValue) {
      continue;
    }
    const raw = rateField === "rate" ? metric.rate_per_second : metric.value;
    if (!hasValue(raw) || !Number.isFinite(Number(raw))) {
      continue;
    }
    total += Number(raw);
    found = true;
  }
  return found ? total : null;
}

function renderTable(headers, rows) {
  return `<div class="table-wrap">
    <table>
      <thead><tr>${headers.map((header) => `<th>${escapeHtml(header)}</th>`).join("")}</tr></thead>
      <tbody>${rows.join("")}</tbody>
    </table>
  </div>`;
}

function renderChips(items, emptyText, t) {
  const values = asArray(items).filter(hasValue);
  if (!values.length) {
    return `<div class="empty-inline">${escapeHtml(emptyText)}</div>`;
  }
  return `<div class="chip-list">${values
    .map((value) => `<span class="chip">${escapeHtml(value)}</span>`)
    .join("")}</div>`;
}

function connectorStatus(connector, t) {
  const entry = CONNECTOR_STATUS[connector?.status];
  if (!entry) {
    return connector?.status_label || t("unknown");
  }
  return entry[t.lang] || entry.en;
}

function connectorStatusKey(connector) {
  return CONNECTOR_STATUS[connector?.status]?.key || "unknown";
}

function natLabel(value, lang, t) {
  if (!hasValue(value)) {
    return t("unknown");
  }
  return NAT_LABELS[lang]?.[value] || NAT_LABELS.en[value] || String(value);
}

function shortConnectorUrl(url) {
  if (!url) {
    return "Connector";
  }
  try {
    const parsed = new URL(url);
    return parsed.host || parsed.pathname || url;
  } catch {
    return url;
  }
}

function averageLatency(peers) {
  const samples = peers
    .map((peer) => peer?.latency_ms)
    .filter((value) => hasValue(value) && Number.isFinite(Number(value)))
    .map(Number);
  if (!samples.length) {
    return null;
  }
  return samples.reduce((total, value) => total + value, 0) / samples.length;
}

function trimSegment(from, to, fromHalfWidth, fromHalfHeight, toHalfWidth, toHalfHeight) {
  const dx = to.x - from.x;
  const dy = to.y - from.y;
  if (dx === 0 && dy === 0) {
    return { start: from, end: to };
  }
  const startScale = Math.min(
    dx === 0 ? Infinity : fromHalfWidth / Math.abs(dx),
    dy === 0 ? Infinity : fromHalfHeight / Math.abs(dy),
  );
  const endScale = Math.min(
    dx === 0 ? Infinity : toHalfWidth / Math.abs(dx),
    dy === 0 ? Infinity : toHalfHeight / Math.abs(dy),
  );
  return {
    start: { x: from.x + dx * startScale, y: from.y + dy * startScale },
    end: { x: to.x - dx * endScale, y: to.y - dy * endScale },
  };
}

function buildGraph(entry, t, selected) {
  const peers = asArray(entry.peers);
  const connectors = asArray(entry.connectors);
  const width = Math.max(
    1080,
    820 + Math.max(0, peers.length - 5) * 80,
    200 + Math.max(0, connectors.length - 4) * 190,
  );
  const height = 720;
  const centerX = width / 2;
  const centerY = 325;
  const radiusX = Math.max(
    280,
    Math.min(width / 2 - 145, 380 + Math.max(0, peers.length - 5) * 24),
  );
  const radiusY = 205;
  const localPos = { x: centerX, y: centerY };
  const peerPositions = new Map();
  const peerById = new Map();

  peers.forEach((peer, index) => {
    peerById.set(peer.peer_id, peer);
    const count = peers.length;
    const angle = count === 1 ? 270 : 145 + (index * 250) / (count - 1);
    const radians = (angle * Math.PI) / 180;
    peerPositions.set(peer.peer_id, {
      x: centerX + Math.cos(radians) * radiusX,
      y: centerY + Math.sin(radians) * radiusY,
    });
  });

  const connectorSpacing =
    connectors.length > 1
      ? Math.min(190, (width - 190) / (connectors.length - 1))
      : 0;
  const connectorTotal = connectorSpacing * Math.max(0, connectors.length - 1);
  const connectorPositions = connectors.map((connector, index) => ({
    x: centerX - connectorTotal / 2 + index * connectorSpacing,
    y: 625,
    connector,
    index,
  }));

  const edges = [];
  for (const peer of peers) {
    const targetPos = peerPositions.get(peer.peer_id);
    if (!targetPos) {
      continue;
    }
    const nextHopId = peer.next_hop_peer_id;
    const hasPeerHop =
      nextHopId !== null &&
      nextHopId !== undefined &&
      nextHopId !== peer.peer_id &&
      peerPositions.has(nextHopId);
    const sourcePos = hasPeerHop ? peerPositions.get(nextHopId) : localPos;
    const relayed = hasPeerHop || peer.direct === false;
    const latency = peer.path_latency_ms ?? peer.latency_ms;
    const labelParts = [];
    if (hasValue(latency)) {
      labelParts.push(formatLatency(latency));
    }
    if (hasValue(peer.cost)) {
      labelParts.push(`${t("cost")} ${peer.cost}`);
    }
    edges.push({
      kind: "peer",
      id: peer.peer_id,
      className: relayed ? "relayed" : "direct",
      sourcePos,
      targetPos,
      label: labelParts.join(" · ") || (relayed ? t("relayed_route") : t("direct_connection")),
    });
  }

  for (const item of connectorPositions) {
    edges.push({
      kind: "connector",
      id: item.index,
      className: `connector ${connectorStatusKey(item.connector)}`,
      sourcePos: localPos,
      targetPos: { x: item.x, y: item.y },
      label: connectorStatus(item.connector, t),
    });
  }

  let svg = `<svg class="topology-svg" viewBox="0 0 ${width} ${height}" role="img" aria-label="${escapeHtml(t("graph"))}" xmlns="http://www.w3.org/2000/svg">`;
  svg += `<defs>
    <marker id="et-arrow-direct" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="var(--success-color, #43a047)"></path></marker>
    <marker id="et-arrow-relayed" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="var(--warning-color, #fb8c00)"></path></marker>
    <marker id="et-arrow-connector" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="var(--info-color, #1e88e5)"></path></marker>
  </defs>`;

  for (const edge of edges) {
    const sourceIsLocal = edge.sourcePos === localPos;
    const targetIsConnector = edge.kind === "connector";
    const segment = trimSegment(
      edge.sourcePos,
      edge.targetPos,
      sourceIsLocal ? 98 : edge.kind === "peer" ? 88 : 88,
      sourceIsLocal ? 44 : edge.kind === "peer" ? 38 : 29,
      targetIsConnector ? 88 : 88,
      targetIsConnector ? 29 : 38,
    );
    const middleX = (segment.start.x + segment.end.x) / 2;
    const middleY = (segment.start.y + segment.end.y) / 2;
    const markerClass = edge.className.split(" ")[0];
    const labelWidth = Math.max(42, edge.label.length * 6.4 + 14);
    svg += `<g class="edge-group ${edge.className}" data-select-kind="${escapeHtml(edge.kind)}" data-select-id="${escapeHtml(edge.id)}" tabindex="0" role="button" aria-label="${escapeHtml(edge.label)}">
      <line class="edge ${edge.className}" x1="${segment.start.x.toFixed(1)}" y1="${segment.start.y.toFixed(1)}" x2="${segment.end.x.toFixed(1)}" y2="${segment.end.y.toFixed(1)}" marker-end="url(#et-arrow-${markerClass})"></line>
      <rect class="edge-label-bg" x="${(middleX - labelWidth / 2).toFixed(1)}" y="${(middleY - 10).toFixed(1)}" width="${labelWidth.toFixed(1)}" height="20" rx="7"></rect>
      <text class="edge-label" x="${middleX.toFixed(1)}" y="${(middleY + 4).toFixed(1)}" text-anchor="middle">${escapeHtml(edge.label)}</text>
    </g>`;
  }

  const localSelected =
    selected.kind === "local" ? " selected" : "";
  const localTitle = truncate(entry.node?.hostname || t("local_node"), 19);
  const localSubtitle = [t("local_node"), entry.node?.version].filter(hasValue).join(" · ");
  const localMeta = [entry.node?.virtual_ipv4, entry.node?.instance_name]
    .filter(hasValue)
    .join(" · ") || t("none");
  svg += `<g class="node local${localSelected}" data-select-kind="local" data-select-id="local" tabindex="0" role="button" aria-label="${escapeHtml(t("local_node"))}">
    <title>${escapeHtml(entry.node?.hostname || t("local_node"))}</title>
    <rect class="node-box" x="${(localPos.x - 98).toFixed(1)}" y="${(localPos.y - 44).toFixed(1)}" width="196" height="88" rx="16"></rect>
    <text class="node-title" x="${(localPos.x - 80).toFixed(1)}" y="${(localPos.y - 16).toFixed(1)}">${escapeHtml(localTitle)}</text>
    <text class="node-sub" x="${(localPos.x - 80).toFixed(1)}" y="${(localPos.y + 5).toFixed(1)}">${escapeHtml(truncate(localSubtitle, 25))}</text>
    <text class="node-meta" x="${(localPos.x - 80).toFixed(1)}" y="${(localPos.y + 26).toFixed(1)}">${escapeHtml(truncate(localMeta, 27))}</text>
  </g>`;

  for (const peer of peers) {
    const pos = peerPositions.get(peer.peer_id);
    if (!pos) {
      continue;
    }
    const isSelected =
      selected.kind === "peer" && String(selected.id) === String(peer.peer_id);
    const title = truncate(peer.hostname || `Peer ${peer.peer_id}`, 18);
    const subtitle = peer.virtual_ipv4 || `#${peer.peer_id}`;
    const latency = peer.path_latency_ms ?? peer.latency_ms;
    const meta = [
      peer.direct ? t("direct") : t("relayed"),
      hasValue(latency) ? formatLatency(latency) : null,
    ]
      .filter(Boolean)
      .join(" · ");
    svg += `<g class="node peer${isSelected ? " selected" : ""}" data-select-kind="peer" data-select-id="${escapeHtml(peer.peer_id)}" tabindex="0" role="button" aria-label="${escapeHtml(peer.hostname || `Peer ${peer.peer_id}`)}">
      <title>${escapeHtml(peer.hostname || `Peer ${peer.peer_id}`)}</title>
      <rect class="node-box" x="${(pos.x - 88).toFixed(1)}" y="${(pos.y - 38).toFixed(1)}" width="176" height="76" rx="14"></rect>
      <circle class="node-dot ${peer.direct ? "direct" : "relayed"}" cx="${(pos.x - 72).toFixed(1)}" cy="${(pos.y - 17).toFixed(1)}" r="5"></circle>
      <text class="node-title" x="${(pos.x - 60).toFixed(1)}" y="${(pos.y - 12).toFixed(1)}">${escapeHtml(title)}</text>
      <text class="node-sub" x="${(pos.x - 72).toFixed(1)}" y="${(pos.y + 8).toFixed(1)}">${escapeHtml(truncate(subtitle, 22))}</text>
      <text class="node-meta" x="${(pos.x - 72).toFixed(1)}" y="${(pos.y + 26).toFixed(1)}">${escapeHtml(meta)}</text>
    </g>`;
  }

  for (const item of connectorPositions) {
    const isSelected =
      selected.kind === "connector" && String(selected.id) === String(item.index);
    const status = connectorStatus(item.connector, t);
    const url = shortConnectorUrl(item.connector?.url);
    const statusKey = connectorStatusKey(item.connector);
    svg += `<g class="node connector ${statusKey}${isSelected ? " selected" : ""}" data-select-kind="connector" data-select-id="${item.index}" tabindex="0" role="button" aria-label="${escapeHtml(`${t("connector")}: ${url}`)}">
      <title>${escapeHtml(item.connector?.url || t("connector"))}</title>
      <rect class="node-box" x="${(item.x - 88).toFixed(1)}" y="${(item.y - 29).toFixed(1)}" width="176" height="58" rx="14"></rect>
      <circle class="node-dot ${statusKey}" cx="${(item.x - 72).toFixed(1)}" cy="${(item.y - 8).toFixed(1)}" r="5"></circle>
      <text class="node-title" x="${(item.x - 60).toFixed(1)}" y="${(item.y - 3).toFixed(1)}">${escapeHtml(truncate(url, 18))}</text>
      <text class="node-meta" x="${(item.x - 72).toFixed(1)}" y="${(item.y + 16).toFixed(1)}">${escapeHtml(status)}</text>
    </g>`;
  }

  svg += "</svg>";
  return svg;
}

function kv(label, value) {
  if (!hasValue(value)) {
    return "";
  }
  return `<div class="kv"><dt>${escapeHtml(label)}</dt><dd>${value}</dd></div>`;
}

function renderConnections(peer, t) {
  const connections = asArray(peer.connections);
  if (!connections.length) {
    return "";
  }
  let html = `<h3>${escapeHtml(t("connections"))} <span class="count-badge">${connections.length}</span></h3>`;
  for (const [index, connection] of connections.entries()) {
    const status = connection.is_closed
      ? t("disconnected")
      : t("connected");
    html += `<div class="connection-item">
      <div class="connection-head">
        <span class="connection-title">#${index + 1} ${escapeHtml(connection.conn_id || t("none"))}</span>
        <span class="pill">${escapeHtml(connection.tunnel || t("unknown"))}</span>
        <span class="pill ${connection.is_closed ? "status-disconnected" : "status-connected"}">${escapeHtml(status)}</span>
      </div>
      <div class="connection-grid">
        ${kv(t("latency"), escapeHtml(formatLatency(connection.latency_ms)))}
        ${kv(t("packet_loss"), escapeHtml(formatPercent(connection.loss_rate)))}
        ${kv(t("connection_network"), escapeHtml(connection.network_name || t("none")))}
        ${kv(t("local_peer_id"), escapeHtml(formatNumber(connection.local_peer_id)))}
        ${kv(t("tunnel"), escapeHtml(connection.tunnel || t("unknown")))}
        ${kv(t("rx"), escapeHtml(`${formatBytes(connection.rx_bytes)} · ${formatByteRate(connection.rx_rate_bytes_per_second)}`))}
        ${kv(t("tx"), escapeHtml(`${formatBytes(connection.tx_bytes)} · ${formatByteRate(connection.tx_rate_bytes_per_second)}`))}
        ${kv(t("rx_packets"), escapeHtml(formatNumber(connection.rx_packets)))}
        ${kv(t("tx_packets"), escapeHtml(formatNumber(connection.tx_packets)))}
        ${kv(t("local_address"), escapeHtml(connection.local_addr || t("none")))}
        ${kv(t("address"), escapeHtml(connection.remote_addr || t("none")))}
        ${kv(t("resolved_remote"), escapeHtml(connection.resolved_remote_addr || t("none")))}
        ${kv(t("is_client"), escapeHtml(formatBool(connection.is_client, t)))}
        ${kv(t("secure_auth_level"), escapeHtml(formatNumber(connection.secure_auth_level)))}
        ${kv(t("peer_identity_type"), escapeHtml(formatNumber(connection.peer_identity_type)))}
        ${kv(t("features"), escapeHtml(listValue(connection.features)))}
      </div>
    </div>`;
  }
  return html;
}

function renderDetails(entry, selection, t, lang) {
  const peers = asArray(entry.peers);
  const connectors = asArray(entry.connectors);

  if (selection.kind === "peer") {
    const peer = peers.find((item) => String(item.peer_id) === String(selection.id));
    if (peer) {
      const nextHop = peer.next_hop_peer_id == null
        ? t("no_route")
        : peer.next_hop_peer_id === peer.peer_id
          ? `${t("direct")} (${peer.next_hop_hostname || peer.hostname || `#${peer.peer_id}`})`
          : `${peer.next_hop_hostname || `Peer ${peer.next_hop_peer_id}`} (#${peer.next_hop_peer_id})`;
      const latencyFirstHop = hasValue(peer.latency_first_next_hop_peer_id)
        ? `${peer.latency_first_next_hop_hostname || `Peer ${peer.latency_first_next_hop_peer_id}`} (#${peer.latency_first_next_hop_peer_id})`
        : null;
      const peerFeatures = Array.from(
        new Set([...asArray(peer.features), ...asArray(peer.feature_flags)]),
      );
      const rows = [
        kv(t("hostname"), escapeHtml(peer.hostname || t("none"))),
        kv(t("peer_id"), escapeHtml(formatNumber(peer.peer_id))),
        kv(t("connection"), escapeHtml(peer.direct ? t("direct") : t("relayed"))),
        kv(t("latency"), escapeHtml(formatLatency(peer.latency_ms))),
        kv(t("path_latency"), escapeHtml(formatLatency(peer.path_latency_ms))),
        kv(t("packet_loss"), escapeHtml(formatPercent(peer.loss_rate))),
        kv(t("tunnel"), escapeHtml(peer.tunnel || t("unknown"))),
        kv(t("next_hop"), escapeHtml(nextHop)),
        kv(t("route_cost"), escapeHtml(formatNumber(peer.cost))),
        kv(
          t("latency_first_next_hop"),
          latencyFirstHop ? escapeHtml(latencyFirstHop) : null,
        ),
        kv(
          t("latency_first_cost"),
          hasValue(peer.latency_first_cost)
            ? escapeHtml(formatNumber(peer.latency_first_cost))
            : null,
        ),
        kv(
          t("latency_first_path_latency"),
          hasValue(peer.latency_first_path_latency_ms)
            ? escapeHtml(formatLatency(peer.latency_first_path_latency_ms))
            : null,
        ),
        kv(t("virtual_ipv4"), escapeHtml(peer.virtual_ipv4 || t("none"))),
        kv(t("virtual_ipv6"), escapeHtml(peer.virtual_ipv6 || t("none"))),
        kv(
          t("virtual_ipv6_prefix"),
          peer.virtual_ipv6_prefix ? escapeHtml(peer.virtual_ipv6_prefix) : null,
        ),
        kv(t("instance_id"), escapeHtml(peer.inst_id || t("none"))),
        kv(
          t("nat_type"),
          escapeHtml(
            `${natLabel(peer.nat_udp, lang, t)} / ${natLabel(peer.nat_tcp, lang, t)}`,
          ),
        ),
        kv(t("public_ips"), escapeHtml(listValue(peer.public_ips))),
        kv(t("public_ipv6"), escapeHtml(peer.public_ipv6 || t("none"))),
        kv(t("proxy_cidrs"), escapeHtml(listValue(peer.proxy_cidrs))),
        kv(t("version"), escapeHtml(peer.version || t("none"))),
        kv(t("is_client"), escapeHtml(formatBool(peer.is_client, t))),
        kv(t("secure_auth_level"), escapeHtml(formatNumber(peer.secure_auth_level))),
        kv(t("peer_identity_type"), escapeHtml(formatNumber(peer.peer_identity_type))),
        kv(t("connections"), escapeHtml(formatNumber(peer.conn_count))),
        kv(
          t("default_connection"),
          peer.default_conn_id ? escapeHtml(peer.default_conn_id) : null,
        ),
        kv(
          t("direct_connections"),
          asArray(peer.direct_conn_ids).length
            ? escapeHtml(listValue(peer.direct_conn_ids))
            : null,
        ),
        kv(t("rx"), escapeHtml(`${formatBytes(peer.rx_bytes)} · ${formatByteRate(peer.rx_rate_bytes_per_second)}`)),
        kv(t("tx"), escapeHtml(`${formatBytes(peer.tx_bytes)} · ${formatByteRate(peer.tx_rate_bytes_per_second)}`)),
        kv(t("rx_packets"), escapeHtml(formatNumber(peer.rx_packets))),
        kv(t("tx_packets"), escapeHtml(formatNumber(peer.tx_packets))),
        kv(t("features"), escapeHtml(listValue(peerFeatures))),
      ].join("");
      return `<div class="details-head">
        <div>
          <div class="eyebrow">${escapeHtml(t("peer"))}</div>
          <h2>${escapeHtml(peer.hostname || `Peer ${peer.peer_id}`)}</h2>
        </div>
        <span class="pill ${peer.direct ? "status-connected" : "status-relayed"}">${escapeHtml(peer.direct ? t("direct") : t("relayed"))}</span>
      </div>
      <dl class="details-list">${rows}</dl>
      ${renderConnections(peer, t)}`;
    }
  }

  if (selection.kind === "connector") {
    const index = Number(selection.id);
    const connector = connectors[index];
    if (connector) {
      const status = connectorStatus(connector, t);
      const statusKey = connectorStatusKey(connector);
      const rows = [
        kv(t("url"), escapeHtml(connector.url || t("none"))),
        kv(t("status"), escapeHtml(status)),
        kv(t("connection"), escapeHtml(connector.connected ? t("connected") : t("disconnected"))),
      ].join("");
      return `<div class="details-head">
        <div>
          <div class="eyebrow">${escapeHtml(t("connector"))}</div>
          <h2>${escapeHtml(shortConnectorUrl(connector.url))}</h2>
        </div>
        <span class="pill status-${escapeHtml(statusKey)}">${escapeHtml(status)}</span>
      </div>
      <dl class="details-list">${rows}</dl>`;
    }
  }

  const node = entry.node || {};
  const permissionLabel = node.config_permission_label
    ? PERMISSION_LABELS[lang]?.[node.config_permission_label] ||
      PERMISSION_LABELS.en[node.config_permission_label] ||
      node.config_permission_label
    : null;
  const sourceLabel = node.instance_source_label
    ? CONFIG_SOURCE_LABELS[lang]?.[node.instance_source_label] ||
      CONFIG_SOURCE_LABELS.en[node.instance_source_label] ||
      node.instance_source_label
    : null;
  const stunPorts = Number(node.stun_min_port) > 0 || Number(node.stun_max_port) > 0
    ? `${formatNumber(node.stun_min_port, "—")} – ${formatNumber(node.stun_max_port, "—")}`
    : null;
  const rows = [
    kv(t("hostname"), escapeHtml(node.hostname || t("none"))),
    kv(t("peer_id"), escapeHtml(formatNumber(node.peer_id))),
    kv(t("network_name"), escapeHtml(node.network_name || t("none"))),
    kv(t("instance"), escapeHtml(node.instance_name || t("none"))),
    kv(t("instance_id"), escapeHtml(node.inst_id || t("none"))),
    kv(t("version"), escapeHtml(node.version || t("none"))),
    kv(t("virtual_ipv4"), escapeHtml(node.virtual_ipv4 || t("none"))),
    kv(t("virtual_ipv6"), escapeHtml(node.virtual_ipv6 || t("none"))),
    kv(
      t("virtual_ipv6_prefix"),
      node.virtual_ipv6_prefix ? escapeHtml(node.virtual_ipv6_prefix) : null,
    ),
    kv(t("interface_ipv4"), escapeHtml(listValue(node.interface_ipv4s))),
    kv(t("interface_ipv6"), escapeHtml(listValue(node.interface_ipv6s))),
    kv(t("public_ipv4"), escapeHtml(node.ip_list_public_ipv4 || t("none"))),
    kv(t("public_ips"), escapeHtml(listValue(node.public_ips))),
    kv(
      t("public_ipv6"),
      escapeHtml(node.ip_list_public_ipv6 || node.virtual_ipv6 || t("none")),
    ),
    kv(
      t("nat_type"),
      escapeHtml(
        `${natLabel(node.nat_udp, lang, t)} / ${natLabel(node.nat_tcp, lang, t)}`,
      ),
    ),
    kv(t("stun_ports"), stunPorts ? escapeHtml(stunPorts) : null),
    kv(
      t("stun_updated"),
      hasValue(node.stun_last_update_time) && node.stun_last_update_time > 0
        ? escapeHtml(formatTimestamp(node.stun_last_update_time))
        : null,
    ),
    kv(t("listen_addresses"), escapeHtml(listValue(node.listeners))),
    kv(
      t("reported_listeners"),
      asArray(node.ip_list_listeners).length
        ? escapeHtml(listValue(node.ip_list_listeners))
        : null,
    ),
    kv(t("proxy_cidrs"), escapeHtml(listValue(node.proxy_cidrs))),
    kv(t("features"), escapeHtml(listValue(node.feature_flags))),
    kv(t("instance_source"), sourceLabel ? escapeHtml(sourceLabel) : null),
    kv(t("config_permission"), permissionLabel ? escapeHtml(permissionLabel) : null),
  ].join("");
  return `<div class="details-head">
    <div>
      <div class="eyebrow">${escapeHtml(t("local_node"))}</div>
      <h2>${escapeHtml(node.hostname || t("local_node"))}</h2>
    </div>
    <span class="pill status-connected">${escapeHtml(t("local_node"))}</span>
  </div>
  <dl class="details-list">${rows}</dl>
  <p class="hint">${escapeHtml(t("select_hint"))}</p>`;
}

function renderRouteTable(entry, t) {
  const peers = asArray(entry.peers);
  const peerById = new Map(peers.map((peer) => [peer.peer_id, peer]));
  const routes = asArray(entry.routes);
  const routeRows = routes.length
    ? routes
    : peers.map((peer) => ({
        peer_id: peer.peer_id,
        hostname: peer.hostname,
        next_hop_peer_id: peer.next_hop_peer_id,
        next_hop_hostname: peer.next_hop_hostname,
        cost: peer.cost,
        path_latency_ms: peer.path_latency_ms,
        virtual_ipv4: peer.virtual_ipv4,
      }));
  if (!routeRows.length) {
    return `<div class="empty-inline">${escapeHtml(t("no_peers"))}</div>`;
  }
  const rows = routeRows
    .slice()
    .sort((a, b) => Number(a.peer_id) - Number(b.peer_id))
    .map((route) => {
      const peer = peerById.get(route.peer_id);
      const direct =
        route.next_hop_peer_id != null &&
        (route.next_hop_peer_id === route.peer_id || route.next_hop_peer_id === 0);
      const connectionLabel = peer
        ? peer.direct
          ? t("direct")
          : t("relayed")
        : t("no_route");
      const nextHop =
        route.next_hop_peer_id == null
          ? t("no_route")
          : direct
            ? t("direct")
            : `${route.next_hop_hostname || `Peer ${route.next_hop_peer_id}`} (#${route.next_hop_peer_id})`;
      const title = route.hostname || peer?.hostname || `Peer ${route.peer_id}`;
      const virtualIp = route.virtual_ipv4 || peer?.virtual_ipv4;
      const extras = [
        virtualIp ? virtualIp : null,
        route.virtual_ipv6 ? `IPv6 ${route.virtual_ipv6}` : null,
        route.version ? `v${route.version}` : null,
        route.inst_id ? `inst ${route.inst_id}` : null,
        route.nat_udp || route.nat_tcp
          ? `${natLabel(route.nat_udp, t.lang, t)} / ${natLabel(route.nat_tcp, t.lang, t)}`
          : null,
        asArray(route.public_ips).length
          ? `public ${route.public_ips.join(", ")}`
          : null,
        route.public_ipv6 ? `public IPv6 ${route.public_ipv6}` : null,
        asArray(route.proxy_cidrs).length
          ? `proxy ${route.proxy_cidrs.join(", ")}`
          : null,
        asArray(route.feature_flags).length
          ? `features ${route.feature_flags.join(", ")}`
          : null,
        hasValue(route.latency_first_next_hop_peer_id)
          ? `LF hop #${route.latency_first_next_hop_peer_id}${hasValue(route.latency_first_cost) ? ` (${route.latency_first_cost})` : ""}${hasValue(route.latency_first_path_latency_ms) ? ` · ${route.latency_first_path_latency_ms} ms` : ""}`
          : null,
      ]
        .filter(hasValue)
        .join(" · ");
      return `<tr>
        <td><span class="table-title">${escapeHtml(title)}</span><span class="table-sub">#${escapeHtml(route.peer_id)}${peer ? "" : ` · ${escapeHtml(t("no_peers"))}`}</span>${extras ? `<span class="table-sub">${escapeHtml(extras)}</span>` : ""}</td>
        <td><span class="pill ${peer?.direct ? "status-connected" : "status-relayed"}">${escapeHtml(connectionLabel)}</span></td>
        <td>${escapeHtml(nextHop)}</td>
        <td>${escapeHtml(formatLatency(route.path_latency_ms ?? peer?.path_latency_ms))}</td>
        <td>${escapeHtml(formatLatency(peer?.latency_ms))}</td>
        <td>${escapeHtml(formatPercent(peer?.loss_rate))}</td>
        <td>${escapeHtml(formatNumber(route.cost ?? peer?.cost))}</td>
        <td>${escapeHtml(peer?.tunnel || t("unknown"))}</td>
      </tr>`;
    })
    .join("");
  return `<div class="table-wrap">
    <table>
      <thead>
        <tr>
          <th>${escapeHtml(t("peer"))}</th>
          <th>${escapeHtml(t("connection"))}</th>
          <th>${escapeHtml(t("next_hop"))}</th>
          <th>${escapeHtml(t("path_latency"))}</th>
          <th>${escapeHtml(t("latency"))}</th>
          <th>${escapeHtml(t("packet_loss"))}</th>
          <th>${escapeHtml(t("route_cost"))}</th>
          <th>${escapeHtml(t("tunnel"))}</th>
        </tr>
      </thead>
      <tbody>${rows}</tbody>
    </table>
  </div>`;
}

function renderConnectorTable(entry, t) {
  const connectors = asArray(entry.connectors);
  if (!connectors.length) {
    return `<div class="empty-inline">${escapeHtml(t("no_connectors"))}</div>`;
  }
  const cards = connectors
    .map((connector) => {
      const statusKey = connectorStatusKey(connector);
      return `<div class="connector-item">
        <div class="connector-item-copy">
          <span class="table-title">${escapeHtml(shortConnectorUrl(connector.url))}</span>
          <span class="table-sub">${escapeHtml(connector.url || "")}</span>
        </div>
        <span class="pill status-${escapeHtml(statusKey)}">${escapeHtml(connectorStatus(connector, t))}</span>
      </div>`;
    })
    .join("");
  return `<div class="connector-grid">${cards}</div>`;
}

function renderTraffic(entry, t) {
  const metrics = asArray(entry.stats);
  const peers = asArray(entry.peers);
  const nodeCardDefs = [
    { label: t("total_rx"), name: "traffic_bytes_rx", kind: "bytes" },
    { label: t("total_tx"), name: "traffic_bytes_tx", kind: "bytes" },
    { label: t("self_rx"), name: "traffic_bytes_self_rx", kind: "bytes" },
    { label: t("self_tx"), name: "traffic_bytes_self_tx", kind: "bytes" },
    { label: t("forwarded"), name: "traffic_bytes_forwarded", kind: "bytes" },
    { label: t("control_rx"), name: "traffic_control_bytes_rx", kind: "bytes" },
    { label: t("control_tx"), name: "traffic_control_bytes_tx", kind: "bytes" },
    { label: t("rx_packets"), name: "traffic_packets_rx", kind: "count" },
    { label: t("tx_packets"), name: "traffic_packets_tx", kind: "count" },
  ];
  const cards = nodeCardDefs
    .map((def) => {
      const total = metricTotal(entry, def.name);
      const value = !total.present
        ? "—"
        : def.kind === "bytes"
          ? formatBytes(total.value)
          : formatNumber(total.value);
      const rate = total.rate === null
        ? "—"
        : def.kind === "bytes"
          ? formatByteRate(total.rate)
          : formatCountRate(total.rate);
      return `<div class="traffic-item">
        <div class="traffic-label">${escapeHtml(def.label)}</div>
        <div class="traffic-value">${escapeHtml(value)}</div>
        <div class="traffic-rate">${escapeHtml(rate)}</div>
      </div>`;
    })
    .join("");

  const hasAnyRate = metrics.some((metric) => hasValue(metric.rate_per_second));
  const rateHint =
    metrics.length && !hasAnyRate
      ? `<div class="section-sub">${escapeHtml(t("traffic_rate_hint"))}</div>`
      : "";
  const nodeSection = metrics.length
    ? `<div class="traffic-grid">${cards}</div>`
    : `<div class="empty-inline">${escapeHtml(t("no_traffic"))}</div>`;

  const peerRows = peers.map((peer) => {
    const title = peer.hostname || `Peer ${peer.peer_id}`;
    const sub = `#${peer.peer_id}${peer.virtual_ipv4 ? ` · ${peer.virtual_ipv4}` : ""}${asArray(peer.connections).length > 1 ? ` · ${peer.conn_count} conn` : ""}`;
    return `<tr>
      <td><span class="table-title">${escapeHtml(title)}</span><span class="table-sub">${escapeHtml(sub)}</span></td>
      <td><span class="pill ${peer.direct ? "status-connected" : "status-relayed"}">${escapeHtml(peer.direct ? t("direct") : t("relayed"))}</span></td>
      <td>${escapeHtml(formatBytes(peer.rx_bytes))}</td>
      <td>${escapeHtml(formatBytes(peer.tx_bytes))}</td>
      <td>${escapeHtml(formatByteRate(peer.rx_rate_bytes_per_second))}</td>
      <td>${escapeHtml(formatByteRate(peer.tx_rate_bytes_per_second))}</td>
      <td>${escapeHtml(formatNumber(peer.rx_packets))}</td>
      <td>${escapeHtml(formatNumber(peer.tx_packets))}</td>
    </tr>`;
  });
  const peerSection = peerRows.length
    ? renderTable(
        [
          t("peer"),
          t("connection"),
          t("rx"),
          t("tx"),
          t("rx_rate"),
          t("tx_rate"),
          t("rx_packets"),
          t("tx_packets"),
        ],
        peerRows,
      )
    : `<div class="empty-inline">${escapeHtml(t("no_peer_traffic"))}</div>`;

  const instanceIds = new Set();
  for (const metric of metrics) {
    if (
      metric.name === "traffic_bytes_rx_by_instance" ||
      metric.name === "traffic_packets_rx_by_instance"
    ) {
      const id = metric.labels?.from_instance_id;
      if (id) {
        instanceIds.add(id);
      }
    } else if (
      metric.name === "traffic_bytes_tx_by_instance" ||
      metric.name === "traffic_packets_tx_by_instance"
    ) {
      const id = metric.labels?.to_instance_id;
      if (id) {
        instanceIds.add(id);
      }
    }
  }
  const localId = entry.node?.inst_id;
  const peersByInstance = new Map();
  for (const peer of peers) {
    if (peer.inst_id) {
      peersByInstance.set(peer.inst_id, peer);
    }
  }
  const instanceRows = Array.from(instanceIds)
    .map((id) => {
      const peer = peersByInstance.get(id);
      const isLocal = id === localId;
      const title = isLocal
        ? entry.node?.hostname || t("local_node")
        : peer?.hostname || `Instance ${shortId(id, 12)}`;
      const subParts = [];
      if (isLocal) {
        subParts.push(t("local_node"));
      }
      if (peer) {
        subParts.push(`#${peer.peer_id}`);
      }
      subParts.push(shortId(id, 12));
      const rxBytes = sumMetricByLabel(
        entry,
        "traffic_bytes_rx_by_instance",
        "from_instance_id",
        id,
      );
      const txBytes = sumMetricByLabel(
        entry,
        "traffic_bytes_tx_by_instance",
        "to_instance_id",
        id,
      );
      const rxRate = sumMetricByLabel(
        entry,
        "traffic_bytes_rx_by_instance",
        "from_instance_id",
        id,
        "rate",
      );
      const txRate = sumMetricByLabel(
        entry,
        "traffic_bytes_tx_by_instance",
        "to_instance_id",
        id,
        "rate",
      );
      const rxPackets = sumMetricByLabel(
        entry,
        "traffic_packets_rx_by_instance",
        "from_instance_id",
        id,
      );
      const txPackets = sumMetricByLabel(
        entry,
        "traffic_packets_tx_by_instance",
        "to_instance_id",
        id,
      );
      return {
        isLocal,
        title,
        sub: subParts.join(" · "),
        rxBytes,
        txBytes,
        rxRate,
        txRate,
        rxPackets,
        txPackets,
      };
    })
    .sort((a, b) => {
      if (a.isLocal !== b.isLocal) {
        return a.isLocal ? -1 : 1;
      }
      return String(a.title).localeCompare(String(b.title));
    })
    .map(
      (row) => `<tr>
        <td><span class="table-title">${escapeHtml(row.title)}</span><span class="table-sub">${escapeHtml(row.sub)}</span></td>
        <td>${escapeHtml(formatBytes(row.rxBytes))}</td>
        <td>${escapeHtml(formatBytes(row.txBytes))}</td>
        <td>${escapeHtml(formatByteRate(row.rxRate))}</td>
        <td>${escapeHtml(formatByteRate(row.txRate))}</td>
        <td>${escapeHtml(formatNumber(row.rxPackets))}</td>
        <td>${escapeHtml(formatNumber(row.txPackets))}</td>
      </tr>`,
    );
  const instanceSection = instanceRows.length
    ? renderTable(
        [
          t("instance"),
          t("rx"),
          t("tx"),
          t("rx_rate"),
          t("tx_rate"),
          t("rx_packets"),
          t("tx_packets"),
        ],
        instanceRows,
      )
    : `<div class="empty-inline">${escapeHtml(t("no_instance_traffic"))}</div>`;

  const sortedMetrics = metrics
    .slice()
    .sort((a, b) => String(a.name).localeCompare(String(b.name)));
  const metricRows = sortedMetrics.map((metric) => {
    const labels = Object.entries(metric.labels || {})
      .map(([key, value]) => `${key}=${value}`)
      .join(", ");
    return `<tr>
      <td><span class="table-title mono">${escapeHtml(metric.name)}</span></td>
      <td><span class="table-sub mono">${escapeHtml(labels || "—")}</span></td>
      <td>${escapeHtml(formatMetricValue(metric.name, metric.value))}</td>
      <td>${escapeHtml(formatMetricRate(metric.name, metric.rate_per_second))}</td>
    </tr>`;
  });
  const metricDisclosure = metrics.length
    ? `<details class="disclosure">
        <summary>
          <span>${escapeHtml(t("stats_metrics"))}</span>
          <span class="count-badge">${metrics.length}</span>
        </summary>
        ${renderTable(
          [t("metric"), t("labels"), t("value"), t("rate")],
          metricRows,
        )}
      </details>`
    : "";

  return `<section class="card traffic-card">
    <div class="section-head">
      <div>
        <h2>${escapeHtml(t("traffic"))}</h2>
        <div class="section-sub">${escapeHtml(t("traffic_subtitle"))}</div>
      </div>
      ${rateHint}
    </div>
    <h3>${escapeHtml(t("node_traffic"))}</h3>
    ${nodeSection}
    <h3>${escapeHtml(t("peer_traffic"))} <span class="section-sub">· ${escapeHtml(t("peer_traffic_note"))}</span></h3>
    ${peerSection}
    <h3>${escapeHtml(t("instance_traffic"))}</h3>
    ${instanceSection}
    ${metricDisclosure}
  </section>`;
}

function renderPublicIpv6(entry, t) {
  const info = entry.public_ipv6;
  if (!info) {
    return `<div class="empty-inline">${escapeHtml(t("no_public_ipv6"))}</div>`;
  }
  const leases = asArray(info.leases);
  let html = `<dl class="details-list compact">${kv(
    t("provider_prefix"),
    escapeHtml(info.provider_prefix || t("none")),
  )}</dl>`;
  if (!leases.length) {
    return `${html}<div class="empty-inline">${escapeHtml(t("no_leases"))}</div>`;
  }
  const rows = leases.map(
    (lease) => `<tr>
      <td><span class="table-title">${escapeHtml(lease.peer_hostname || `Peer ${lease.peer_id}`)}</span><span class="table-sub">#${escapeHtml(lease.peer_id)} · ${escapeHtml(lease.inst_id || "—")}</span></td>
      <td><span class="mono">${escapeHtml(lease.leased_addr || "—")}</span></td>
      <td>${escapeHtml(formatTimestamp(lease.valid_until_unix_seconds))}</td>
      <td>${escapeHtml(formatBool(lease.reused, t))}</td>
    </tr>`,
  );
  html += `<h4 class="subhead">${escapeHtml(t("leases"))} <span class="count-badge">${leases.length}</span></h4>`;
  html += renderTable(
    [t("peer"), t("leased_address"), t("valid_until"), t("reused")],
    rows,
  );
  return html;
}

function renderForeignNetworks(entry, t) {
  const groups = entry.foreign_networks || {};
  const local = asArray(groups.local);
  const globalNetworks = asArray(groups.global);
  const summary = asArray(groups.summary);
  if (!local.length && !globalNetworks.length && !summary.length) {
    return `<div class="empty-inline">${escapeHtml(t("no_foreign_networks"))}</div>`;
  }
  let html = "";
  if (local.length) {
    html += `<h4 class="subhead">${escapeHtml(t("local_foreign_networks"))}</h4>`;
    for (const network of local) {
      const peerRows = asArray(network.peers).map(
        (peer) => `<tr>
          <td><span class="table-title">${escapeHtml(peer.hostname || `Peer ${peer.peer_id}`)}</span><span class="table-sub">#${escapeHtml(peer.peer_id)}${peer.tunnel ? ` · ${escapeHtml(peer.tunnel)}` : ""}</span></td>
          <td><span class="pill ${peer.direct ? "status-connected" : "status-relayed"}">${escapeHtml(peer.direct ? t("direct") : t("relayed"))}</span></td>
          <td>${escapeHtml(formatBytes(peer.rx_bytes))}</td>
          <td>${escapeHtml(formatBytes(peer.tx_bytes))}</td>
          <td>${escapeHtml(formatLatency(peer.latency_ms))}</td>
        </tr>`,
      );
      html += `<div class="connection-item foreign-item">
        <div class="connection-head">
          <span class="connection-title">${escapeHtml(network.network_name || t("none"))}</span>
          <span class="pill">${escapeHtml(t("my_peer_id"))} #${escapeHtml(formatNumber(network.my_peer_id))}</span>
        </div>
        ${peerRows.length ? renderTable([t("peer"), t("connection"), t("rx"), t("tx"), t("latency")], peerRows) : `<div class="empty-inline">${escapeHtml(t("no_peers"))}</div>`}
      </div>`;
    }
  }
  if (globalNetworks.length) {
    html += `<h4 class="subhead">${escapeHtml(t("global_foreign_networks"))}</h4>`;
    for (const group of globalNetworks) {
      const items = asArray(group.networks).map(
        (network) => `<div class="foreign-network-row">
          <span class="table-title">${escapeHtml(network.network_name || t("none"))}</span>
          <span class="table-sub">${escapeHtml(t("peer_count"))}: ${escapeHtml(listValue(asArray(network.peer_ids).map((id) => `#${id}`)))} · v${escapeHtml(formatNumber(network.version))} · ${escapeHtml(network.last_updated || "—")}</span>
        </div>`,
      );
      html += `<div class="connection-item">
        <div class="connection-head">
          <span class="connection-title">${escapeHtml(group.peer_hostname || `Peer ${group.peer_id}`)}</span>
          <span class="pill">#${escapeHtml(group.peer_id)}</span>
        </div>
        ${items.length ? `<div class="stack">${items.join("")}</div>` : `<div class="empty-inline">${escapeHtml(t("no_foreign_networks"))}</div>`}
      </div>`;
    }
  }
  if (summary.length) {
    html += `<h4 class="subhead">${escapeHtml(t("foreign_summary"))}</h4>`;
    const rows = summary.map(
      (item) => `<tr>
        <td><span class="table-title">${escapeHtml(item.peer_hostname || `Peer ${item.peer_id}`)}</span><span class="table-sub">#${escapeHtml(item.peer_id)}</span></td>
        <td>${escapeHtml(formatNumber(item.network_count))}</td>
        <td>${escapeHtml(formatNumber(item.peer_count))}</td>
      </tr>`,
    );
    html += renderTable([t("peer"), t("network_count"), t("peer_count")], rows);
  }
  return html;
}

function renderVpnPortal(entry, t) {
  const portal = entry.vpn_portal;
  if (!portal || !portal.vpn_type) {
    return `<div class="empty-inline">${escapeHtml(t("no_vpn_portal"))}</div>`;
  }
  const clients = asArray(portal.connected_clients);
  let html = `<dl class="details-list compact">
    ${kv(t("vpn_type"), escapeHtml(portal.vpn_type))}
    ${kv(t("connected_clients"), escapeHtml(String(clients.length)))}
  </dl>`;
  if (clients.length) {
    html += renderChips(clients, "", t);
  }
  return html;
}

function renderPortForwards(entry, t) {
  const items = asArray(entry.port_forwards);
  if (!items.length) {
    return `<div class="empty-inline">${escapeHtml(t("no_port_forwards"))}</div>`;
  }
  const rows = items.map(
    (item) => `<tr>
      <td><span class="pill">${escapeHtml(item.socket_type_label || t("unknown"))}</span></td>
      <td><span class="mono">${escapeHtml(item.bind_addr || "—")}</span></td>
      <td><span class="mono">${escapeHtml(item.dst_addr || "—")}</span></td>
    </tr>`,
  );
  return renderTable(
    [t("protocol"), t("bind_address"), t("destination_address")],
    rows,
  );
}

function renderTcpProxy(entry, t) {
  const items = asArray(entry.tcp_proxy_entries);
  if (!items.length) {
    return `<div class="empty-inline">${escapeHtml(t("no_tcp_proxy"))}</div>`;
  }
  const rows = items.map(
    (item) => `<tr>
      <td>
        <span class="table-title">${escapeHtml(item.transport_label || item.transport || t("unknown"))}</span>
        <span class="table-sub">${escapeHtml(item.transport || "—")}</span>
      </td>
      <td><span class="mono">${escapeHtml(item.src || "—")}</span></td>
      <td><span class="mono">${escapeHtml(item.dst || "—")}</span></td>
      <td><span class="pill">${escapeHtml(item.state_label || t("unknown"))}</span></td>
      <td>${escapeHtml(formatTimestamp(item.start_time))}</td>
    </tr>`,
  );
  return renderTable(
    [
      t("transport"),
      t("source_address"),
      t("destination_address"),
      t("state"),
      t("started_at"),
    ],
    rows,
  );
}

function renderAcl(entry, t) {
  const acl = entry.acl || {};
  const stats = acl.stats;
  const whitelist = acl.whitelist;
  let whitelistHtml;
  if (whitelist) {
    const tcp = asArray(whitelist.tcp_ports);
    const udp = asArray(whitelist.udp_ports);
    whitelistHtml = `<div class="chip-list">
      <span class="chip"><strong>${escapeHtml(t("tcp_ports"))}</strong>: ${escapeHtml(tcp.length ? tcp.join(", ") : "—")}</span>
      <span class="chip"><strong>${escapeHtml(t("udp_ports"))}</strong>: ${escapeHtml(udp.length ? udp.join(", ") : "—")}</span>
    </div>`;
  } else {
    whitelistHtml = `<div class="empty-inline">${escapeHtml(t("no_acl_whitelist"))}</div>`;
  }

  let statsHtml;
  if (!stats) {
    statsHtml = `<div class="empty-inline">${escapeHtml(t("no_acl_stats"))}</div>`;
  } else {
    const globalItems = asArray(stats.global);
    const globalHtml = globalItems.length
      ? `<div class="chip-list">${globalItems
          .map(
            (item) =>
              `<span class="chip">${escapeHtml(item.key)}: ${escapeHtml(formatNumber(item.value))}</span>`,
          )
          .join("")}</div>`
      : `<div class="empty-inline">${escapeHtml(t("no_acl_stats"))}</div>`;

    const rules = asArray(stats.rules);
    const ruleRows = rules.map((rule) => {
      const extra = [
        rule.description,
        `${t("priority")} ${formatNumber(rule.priority)}`,
        rule.stateful ? t("stateful") : null,
        !rule.enabled ? `${t("enabled")}: ${t("no")}` : null,
        rule.rate_limit ? `rate ${rule.rate_limit}` : null,
        rule.burst_limit ? `burst ${rule.burst_limit}` : null,
        asArray(rule.source_ports).length
          ? `${t("ports")}: ${rule.source_ports.join(", ")}`
          : null,
        asArray(rule.source_groups).length
          ? `src groups: ${rule.source_groups.join(", ")}`
          : null,
        asArray(rule.destination_groups).length
          ? `dst groups: ${rule.destination_groups.join(", ")}`
          : null,
      ]
        .filter(hasValue)
        .join(" · ");
      const actionKey =
        rule.action_label === "allow"
          ? "status-connected"
          : rule.action_label === "drop"
            ? "status-disconnected"
            : "";
      return `<tr>
        <td><span class="table-title">${escapeHtml(rule.name || "—")}</span>${extra ? `<span class="table-sub">${escapeHtml(extra)}</span>` : ""}</td>
        <td><span class="pill ${actionKey}">${escapeHtml(rule.action_label || t("unknown"))}</span></td>
        <td>${escapeHtml(rule.protocol_label || t("unknown"))}</td>
        <td>${escapeHtml(listValue(rule.ports))}</td>
        <td>${escapeHtml(listValue(rule.source_ips))}</td>
        <td>${escapeHtml(listValue(rule.destination_ips))}</td>
        <td>${escapeHtml(formatNumber(rule.packet_count))}</td>
        <td>${escapeHtml(formatBytes(rule.byte_count))}</td>
      </tr>`;
    });
    const rulesHtml = ruleRows.length
      ? renderTable(
          [
            t("rule"),
            t("action"),
            t("protocol"),
            t("ports"),
            t("source_ips"),
            t("destination_ips"),
            t("packet_count"),
            t("byte_count"),
          ],
          ruleRows,
        )
      : `<div class="empty-inline">${escapeHtml(t("no_acl_rules"))}</div>`;

    const connTrack = asArray(stats.conn_track);
    const connRows = connTrack.map(
      (item) => `<tr>
        <td><span class="mono">${escapeHtml(item.src_addr || "—")}</span></td>
        <td><span class="mono">${escapeHtml(item.dst_addr || "—")}</span></td>
        <td>${escapeHtml(item.protocol_label || t("unknown"))}</td>
        <td><span class="pill">${escapeHtml(item.state_label || t("unknown"))}</span></td>
        <td>${escapeHtml(formatNumber(item.packet_count))}</td>
        <td>${escapeHtml(formatBytes(item.byte_count))}</td>
        <td>${escapeHtml(formatTimestamp(item.created_at))}</td>
        <td>${escapeHtml(formatTimestamp(item.last_seen))}</td>
      </tr>`,
    );
    const connHtml = connRows.length
      ? renderTable(
          [
            t("source_address"),
            t("destination_address"),
            t("protocol"),
            t("state"),
            t("packet_count"),
            t("byte_count"),
            t("created_at"),
            t("last_seen"),
          ],
          connRows,
        )
      : `<div class="empty-inline">${escapeHtml(t("no_acl_conn_track"))}</div>`;

    statsHtml = `<h4 class="subhead">${escapeHtml(t("acl_global"))}</h4>
      ${globalHtml}
      <h4 class="subhead">${escapeHtml(t("acl_rules"))} <span class="count-badge">${rules.length}</span></h4>
      <div class="acl-rules">${rulesHtml}</div>
      <h4 class="subhead">${escapeHtml(t("acl_conn_track"))} <span class="count-badge">${connTrack.length}</span></h4>
      <div class="acl-conn-track">${connHtml}</div>`;
  }

  return `<h4 class="subhead">${escapeHtml(t("acl_whitelist"))}</h4>
    ${whitelistHtml}
    ${statsHtml}`;
}

function renderRoutingTab(entry, t) {
  return `<div class="tab-stack">
    <section class="card table-card">
      <div class="section-head"><h2>${escapeHtml(t("route_table"))}</h2></div>
      ${renderRouteTable(entry, t)}
    </section>
    <div class="services-row">
      <section class="card service-card connector-card">
        <div class="section-head"><h2>${escapeHtml(t("connector_list"))}</h2></div>
        ${renderConnectorTable(entry, t)}
      </section>
      <section class="card service-card">
        <div class="section-head"><h2>${escapeHtml(t("mapped_listeners"))}</h2></div>
        ${renderChips(asArray(entry.mapped_listeners), t("no_mapped_listeners"), t)}
      </section>
    </div>
    <div class="services-row">
      <section class="card service-card">
        <div class="section-head"><h2>${escapeHtml(t("port_forwards"))}</h2></div>
        ${renderPortForwards(entry, t)}
      </section>
      <section class="card service-card">
        <div class="section-head"><h2>${escapeHtml(t("tcp_proxy"))}</h2></div>
        ${renderTcpProxy(entry, t)}
      </section>
    </div>
  </div>`;
}

function renderNetworksTab(entry, t) {
  return `<div class="tab-stack">
    <div class="services-row">
      <section class="card service-card">
        <div class="section-head">
          <div>
            <h2>${escapeHtml(t("public_ipv6"))}</h2>
            <div class="section-sub">${escapeHtml(t("public_ipv6_subtitle"))}</div>
          </div>
        </div>
        ${renderPublicIpv6(entry, t)}
      </section>
      <section class="card service-card">
        <div class="section-head"><h2>${escapeHtml(t("vpn_portal"))}</h2></div>
        ${renderVpnPortal(entry, t)}
      </section>
    </div>
    <section class="card service-card">
      <div class="section-head"><h2>${escapeHtml(t("foreign_networks"))}</h2></div>
      ${renderForeignNetworks(entry, t)}
    </section>
    <section class="card service-card acl-card">
      <div class="section-head"><h2>${escapeHtml(t("acl"))}</h2></div>
      ${renderAcl(entry, t)}
    </section>
  </div>`;
}

class EasyTierTopologyPanel extends HTMLElement {
  constructor() {
    super();
    this._hass = null;
    this._panel = null;
    this._data = null;
    this._error = null;
    this._loading = false;
    this._selectedEntryId = null;
    this._selectionInitialized = false;
    this._selection = { kind: "local", id: "local" };
    this._activeTab = "topology";
    this._lastUpdated = null;
    this._timer = null;
    this._connected = false;
    this._renderedLanguage = null;
    this._shadow = null;
    this._root = null;
  }

  set hass(hass) {
    const previousHass = this._hass;
    this._hass = hass;
    const language = this._language();
    if (this._connected && (!previousHass || language !== this._renderedLanguage)) {
      this._render();
    }
    if (this._connected && !this._data && !this._loading && hass?.callApi) {
      this._load();
    }
  }

  get hass() {
    return this._hass;
  }

  set panel(panel) {
    this._panel = panel;
  }

  connectedCallback() {
    this._connected = true;
    this._ensureShadow();
    this._render();
    if (this._hass?.callApi && !this._data && !this._loading) {
      this._load();
    }
    if (!this._timer) {
      this._timer = window.setInterval(() => {
        if (!document.hidden) {
          this._load();
        }
      }, REFRESH_MS);
    }
  }

  disconnectedCallback() {
    this._connected = false;
    if (this._timer) {
      window.clearInterval(this._timer);
      this._timer = null;
    }
  }

  _ensureShadow() {
    if (this._shadow) {
      return;
    }
    this._shadow = this.attachShadow({ mode: "open" });
    this._shadow.innerHTML = `<style>${PANEL_STYLES}</style><div id="root"></div>`;
    this._root = this._shadow.getElementById("root");
    this._shadow.addEventListener("click", (event) => {
      const action = event.target.closest?.("[data-action]");
      if (action?.dataset.action === "refresh") {
        this._load();
        return;
      }
      const tab = event.target.closest?.("[data-tab]");
      if (tab) {
        const nextTab = tab.dataset.tab;
        if (nextTab && nextTab !== this._activeTab) {
          this._activeTab = nextTab;
          this._render();
        }
        return;
      }
      const target = event.target.closest?.("[data-select-kind]");
      if (target) {
        this._select(target.dataset.selectKind, target.dataset.selectId);
      }
    });
    this._shadow.addEventListener("change", (event) => {
      if (event.target?.id === "entry-select") {
        this._selectedEntryId = event.target.value || null;
        this._selection = { kind: "local", id: "local" };
        this._render();
      }
    });
    this._shadow.addEventListener("keydown", (event) => {
      if (event.key !== "Enter" && event.key !== " ") {
        return;
      }
      const target = event.target.closest?.("[data-select-kind]");
      if (target) {
        event.preventDefault();
        this._select(target.dataset.selectKind, target.dataset.selectId);
      }
    });
  }

  _language() {
    const language = this._hass?.language || navigator.language || "en";
    return String(language).toLowerCase().startsWith("zh") ? "zh" : "en";
  }

  _t(key) {
    const language = this._language();
    return STRINGS[language]?.[key] ?? STRINGS.en[key] ?? key;
  }

  _select(kind, id) {
    this._selection = { kind, id };
    this._render();
  }

  async _load() {
    if (!this._hass?.callApi || this._loading) {
      return;
    }
    this._loading = true;
    this._error = null;
    this._render();
    try {
      const data = await this._hass.callApi("GET", "easytier/topology");
      this._data = data;
      const entries = asArray(data?.entries);
      if (!this._selectionInitialized) {
        this._selectionInitialized = true;
        const requestedEntry = new URLSearchParams(window.location.search).get(
          "config_entry",
        );
        if (
          requestedEntry &&
          entries.some((entry) => entry.entry_id === requestedEntry)
        ) {
          this._selectedEntryId = requestedEntry;
        }
      }
      if (!entries.some((entry) => entry.entry_id === this._selectedEntryId)) {
        this._selectedEntryId = entries[0]?.entry_id || null;
      }
      this._lastUpdated = new Date();
    } catch (error) {
      this._error = error;
    } finally {
      this._loading = false;
      this._render();
    }
  }

  _selectedEntry() {
    const entries = asArray(this._data?.entries);
    if (!entries.length) {
      return null;
    }
    return entries.find((entry) => entry.entry_id === this._selectedEntryId) || entries[0];
  }

  _normalizeSelection(entry) {
    if (!entry) {
      return { kind: "local", id: "local" };
    }
    if (this._selection.kind === "peer") {
      if (asArray(entry.peers).some((peer) => String(peer.peer_id) === String(this._selection.id))) {
        return this._selection;
      }
    } else if (this._selection.kind === "connector") {
      const index = Number(this._selection.id);
      if (Number.isInteger(index) && asArray(entry.connectors)[index]) {
        return this._selection;
      }
    } else if (this._selection.kind === "local") {
      return this._selection;
    }
    return { kind: "local", id: "local" };
  }

  _render() {
    if (!this._root) {
      return;
    }
    const language = this._language();
    this._renderedLanguage = language;
    const t = (key) => STRINGS[language]?.[key] ?? STRINGS.en[key] ?? key;
    t.lang = language;
    const entries = asArray(this._data?.entries);
    const entry = this._selectedEntry();
    const selection = this._normalizeSelection(entry);
    this._selection = selection;

    if (this._error) {
      this._root.innerHTML = `<div class="page">
        ${this._header(t, entries, null)}
        <div class="card error-card">
          <h2>${escapeHtml(t("error_loading"))}</h2>
          <p>${escapeHtml(this._error.message || String(this._error))}</p>
          <button class="primary" data-action="refresh">${escapeHtml(t("retry"))}</button>
        </div>
      </div>`;
      return;
    }

    if (!this._data) {
      this._root.innerHTML = `<div class="page">
        ${this._header(t, [], null)}
        <div class="card loading-card">
          <span class="spinner"></span>
          <span>${escapeHtml(t("loading"))}</span>
        </div>
      </div>`;
      return;
    }

    if (!entry) {
      this._root.innerHTML = `<div class="page">
        ${this._header(t, entries, null)}
        <div class="card empty-card">${escapeHtml(t("no_entries"))}</div>
      </div>`;
      return;
    }

    const peers = asArray(entry.peers);
    const connectors = asArray(entry.connectors);
    const directCount = peers.filter((peer) => peer.direct).length;
    const relayedCount = peers.length - directCount;
    const connectedConnectors = connectors.filter((connector) => connector.connected).length;
    const average = averageLatency(peers);
    const totalRx = metricTotal(entry, "traffic_bytes_rx");
    const totalTx = metricTotal(entry, "traffic_bytes_tx");
    const summary = [
      { label: t("peers"), value: String(peers.length) },
      { label: t("direct"), value: String(directCount) },
      { label: t("relayed"), value: String(relayedCount) },
      {
        label: t("avg_latency"),
        value: average === null ? "—" : formatLatency(average),
      },
      { label: t("connectors"), value: `${connectedConnectors}/${connectors.length}` },
      {
        label: t("total_rx"),
        value: totalRx.present ? formatBytes(totalRx.value) : "—",
        sub: totalRx.rate === null ? "" : formatByteRate(totalRx.rate),
      },
      {
        label: t("total_tx"),
        value: totalTx.present ? formatBytes(totalTx.value) : "—",
        sub: totalTx.rate === null ? "" : formatByteRate(totalTx.rate),
      },
    ]
      .map(
        ({ label, value, sub }) => `<div class="summary-item card">
          <div class="summary-label">${escapeHtml(label)}</div>
          <div class="summary-value">${escapeHtml(value)}</div>
          ${sub ? `<div class="summary-sub">${escapeHtml(sub)}</div>` : ""}
        </div>`,
      )
      .join("");

    const staleBanner = entry.available
      ? ""
      : `<div class="warning-banner">${escapeHtml(t("stale"))}</div>`;

    const tabs = [
      { id: "topology", label: t("tab_topology") },
      { id: "traffic", label: t("tab_traffic") },
      { id: "routing", label: t("tab_routing") },
      { id: "networks", label: t("tab_networks") },
    ];
    if (!tabs.some((tab) => tab.id === this._activeTab)) {
      this._activeTab = "topology";
    }
    const tabPanels = {
      topology: `<div class="layout">
        <section class="card graph-card">
          <div class="section-head">
            <div>
              <h2>${escapeHtml(t("graph"))}</h2>
              <div class="section-sub">${escapeHtml(t("subtitle"))}</div>
            </div>
            <div class="legend">
              <span><i class="legend-swatch direct"></i>${escapeHtml(t("legend_direct"))}</span>
              <span><i class="legend-swatch relayed"></i>${escapeHtml(t("legend_relayed"))}</span>
              <span><i class="legend-swatch connector"></i>${escapeHtml(t("legend_connector"))}</span>
            </div>
          </div>
          <div class="graph-wrap">${buildGraph(entry, t, selection)}</div>
        </section>
        <aside class="card details-card">
          <div class="section-head"><h2>${escapeHtml(t("details"))}</h2></div>
          ${renderDetails(entry, selection, t, language)}
        </aside>
      </div>`,
      traffic: renderTraffic(entry, t),
      routing: renderRoutingTab(entry, t),
      networks: renderNetworksTab(entry, t),
    };
    const tabBar = `<div class="tab-bar" role="tablist">
      ${tabs
        .map(
          (tab) =>
            `<button type="button" role="tab" class="tab-button${tab.id === this._activeTab ? " active" : ""}" data-tab="${tab.id}" aria-selected="${tab.id === this._activeTab ? "true" : "false"}">${escapeHtml(tab.label)}</button>`,
        )
        .join("")}
    </div>`;

    const content = !entry.node
      ? `<div class="card empty-card">${escapeHtml(t("stale"))}</div>`
      : `<div class="summary-grid">${summary}</div>
        ${tabBar}
        <div class="tab-panel" role="tabpanel">${tabPanels[this._activeTab]}</div>`;

    this._root.innerHTML = `<div class="page">
      ${this._header(t, entries, entry)}
      ${staleBanner}
      ${content}
    </div>`;
  }

  _header(t, entries, entry) {
    const options = entries
      .map(
        (item) =>
          `<option value="${escapeHtml(item.entry_id)}"${item.entry_id === entry?.entry_id ? " selected" : ""}>${escapeHtml(item.title || item.entry_id)}${item.available === false ? ` · ${escapeHtml(t("unavailable"))}` : ""}</option>`,
      )
      .join("");
    const updated = this._lastUpdated
      ? `${t("updated")}: ${this._lastUpdated.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" })}`
      : t("auto_refresh");
    return `<header class="page-header">
      <div class="header-copy">
        <div class="eyebrow">EasyTier</div>
        <h1>${escapeHtml(t("title"))}</h1>
        <div class="subtitle">${escapeHtml(t("subtitle"))}</div>
      </div>
      <div class="header-controls">
        ${entries.length > 1 ? `<label class="select-label" for="entry-select">${escapeHtml(t("entry"))}<select id="entry-select">${options}</select></label>` : ""}
        <div class="updated">${escapeHtml(updated)}</div>
        <button class="primary refresh-button" data-action="refresh" ${this._loading ? "disabled" : ""}>
          <span class="refresh-icon">${this._loading ? "…" : "↻"}</span>${escapeHtml(this._loading ? t("refreshing") : t("refresh"))}
        </button>
      </div>
    </header>`;
  }
}

const PANEL_STYLES = `
:host {
  display: block;
  min-height: 100%;
  color: var(--primary-text-color, #1f2937);
  background: var(--primary-background-color, #f4f6f8);
}
* { box-sizing: border-box; }
.page {
  max-width: 1600px;
  margin: 0 auto;
  padding: 20px;
  font-family: var(--paper-font-body1_-_font-family, Roboto, "Noto Sans", sans-serif);
}
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
  flex-wrap: wrap;
  margin-bottom: 16px;
}
.header-copy { min-width: 260px; }
.eyebrow {
  color: var(--primary-color, #03a9f4);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: .08em;
  text-transform: uppercase;
  margin-bottom: 4px;
}
h1 { margin: 0; font-size: 26px; line-height: 1.2; font-weight: 600; }
h2 { margin: 0; font-size: 16px; font-weight: 600; }
h3 { margin: 18px 0 8px; font-size: 14px; font-weight: 600; }
.subtitle, .section-sub, .hint, .updated {
  color: var(--secondary-text-color, #6b7280);
  font-size: 13px;
}
.subtitle { margin-top: 5px; }
.header-controls {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
  justify-content: flex-end;
}
.select-label {
  display: flex;
  align-items: center;
  gap: 6px;
  color: var(--secondary-text-color, #6b7280);
  font-size: 12px;
}
select, button {
  font: inherit;
  color: var(--primary-text-color, #1f2937);
  background: var(--card-background-color, #fff);
  border: 1px solid var(--divider-color, rgba(127, 127, 127, .28));
  border-radius: 9px;
  padding: 8px 11px;
  min-height: 36px;
}
select { max-width: 260px; }
button { cursor: pointer; display: inline-flex; align-items: center; gap: 6px; }
button:hover { border-color: var(--primary-color, #03a9f4); }
button.primary {
  background: var(--primary-color, #03a9f4);
  border-color: var(--primary-color, #03a9f4);
  color: var(--text-primary-color, #fff);
  font-weight: 600;
}
button:disabled { opacity: .65; cursor: wait; }
.refresh-icon { font-size: 17px; line-height: 1; }
.card {
  background: var(--card-background-color, #fff);
  border: 1px solid var(--divider-color, rgba(127, 127, 127, .18));
  border-radius: var(--ha-card-border-radius, 14px);
  box-shadow: var(--ha-card-box-shadow, 0 1px 3px rgba(0, 0, 0, .08));
  padding: 16px;
}
.warning-banner {
  margin-bottom: 14px;
  padding: 11px 14px;
  border-radius: 10px;
  color: var(--warning-color, #ef6c00);
  background: color-mix(in srgb, var(--warning-color, #ef6c00) 12%, transparent);
  border: 1px solid color-mix(in srgb, var(--warning-color, #ef6c00) 35%, transparent);
  font-size: 13px;
}
.summary-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 12px;
  margin-bottom: 16px;
}
.summary-item { padding: 13px 15px; }
.summary-label {
  color: var(--secondary-text-color, #6b7280);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: .05em;
  text-transform: uppercase;
  margin-bottom: 5px;
}
.summary-value { font-size: 23px; font-weight: 650; line-height: 1.1; }
.summary-sub { margin-top: 4px; color: var(--secondary-text-color, #6b7280); font-size: 11px; }
.traffic-card { margin-top: 16px; }
.traffic-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 10px;
}
.traffic-item {
  border: 1px solid var(--divider-color, rgba(127, 127, 127, .16));
  border-radius: 10px;
  padding: 10px 12px;
  background: color-mix(in srgb, var(--primary-color, #03a9f4) 3%, var(--card-background-color, #fff));
}
.traffic-label {
  color: var(--secondary-text-color, #6b7280);
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: .03em;
  margin-bottom: 4px;
}
.traffic-value { font-size: 17px; font-weight: 650; line-height: 1.15; }
.traffic-rate { color: var(--secondary-text-color, #6b7280); font-size: 11px; margin-top: 3px; }
.subhead {
  margin: 14px 0 8px;
  color: var(--secondary-text-color, #6b7280);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: .05em;
  text-transform: uppercase;
  display: flex;
  align-items: center;
  gap: 7px;
}
.chip-list { display: flex; flex-wrap: wrap; gap: 6px; }
.chip {
  display: inline-flex;
  align-items: center;
  border-radius: 8px;
  padding: 4px 8px;
  font-size: 12px;
  background: color-mix(in srgb, var(--primary-color, #03a9f4) 8%, var(--card-background-color, #fff));
  border: 1px solid var(--divider-color, rgba(127, 127, 127, .18));
  overflow-wrap: anywhere;
}
.mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12px; }
.disclosure { margin-top: 14px; border-top: 1px solid var(--divider-color, rgba(127, 127, 127, .18)); padding-top: 10px; }
.disclosure summary {
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  font-weight: 600;
  color: var(--secondary-text-color, #4b5563);
}
.disclosure[open] summary { margin-bottom: 10px; }
.tab-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  width: fit-content;
  max-width: 100%;
  margin-top: 16px;
  padding: 4px;
  border: 1px solid var(--divider-color, rgba(127, 127, 127, .18));
  border-radius: 12px;
  background: var(--card-background-color, #fff);
}
.tab-button {
  border: 1px solid transparent;
  background: transparent;
  color: var(--secondary-text-color, #6b7280);
  border-radius: 9px;
  padding: 8px 14px;
  min-height: 36px;
  font-size: 13px;
  font-weight: 600;
  white-space: nowrap;
}
.tab-button:hover {
  border-color: transparent;
  background: color-mix(in srgb, var(--primary-color, #03a9f4) 8%, transparent);
}
.tab-button.active {
  background: var(--primary-color, #03a9f4);
  color: var(--text-primary-color, #fff);
}
.tab-panel { margin-top: 16px; }
.tab-stack {
  display: grid;
  gap: 16px;
  align-items: start;
}
.tab-panel .traffic-card { margin-top: 0; }
.services-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 16px;
  align-items: stretch;
}
.service-card { min-width: 0; }
.service-card .table-wrap td .mono { white-space: nowrap; }
.acl-card { grid-column: 1 / -1; }
.acl-card td { overflow-wrap: anywhere; }
.acl-card .table-wrap td .mono { white-space: normal; }
.acl-rules table { table-layout: fixed; }
.acl-rules th:nth-child(1) { width: 26%; }
.acl-rules th:nth-child(2) { width: 7%; }
.acl-rules th:nth-child(3) { width: 8%; }
.acl-rules th:nth-child(4) { width: 11%; }
.acl-rules th:nth-child(5) { width: 13%; }
.acl-rules th:nth-child(6) { width: 13%; }
.acl-rules th:nth-child(7) { width: 10%; }
.acl-rules th:nth-child(8) { width: 12%; }
.acl-conn-track table { table-layout: fixed; }
.acl-conn-track th:nth-child(1) { width: 15%; }
.acl-conn-track th:nth-child(2) { width: 15%; }
.acl-conn-track th:nth-child(3) { width: 8%; }
.acl-conn-track th:nth-child(4) { width: 10%; }
.acl-conn-track th:nth-child(5) { width: 8%; }
.acl-conn-track th:nth-child(6) { width: 9%; }
.acl-conn-track th:nth-child(7) { width: 17%; }
.acl-conn-track th:nth-child(8) { width: 18%; }
.foreign-item { margin-bottom: 10px; }
.foreign-network-row { padding: 6px 0; border-bottom: 1px dashed var(--divider-color, rgba(127, 127, 127, .14)); }
.foreign-network-row:last-child { border-bottom: none; }
.stack { display: grid; gap: 2px; }
.details-list.compact .kv { padding: 5px 0; }
.layout {
  display: grid;
  grid-template-columns: minmax(0, 2.15fr) minmax(290px, 1fr);
  gap: 16px;
  align-items: stretch;
}
.connector-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 10px;
}
.connector-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  border: 1px solid var(--divider-color, rgba(127, 127, 127, .18));
  border-radius: 10px;
  padding: 10px 12px;
  background: color-mix(in srgb, var(--primary-color, #03a9f4) 3%, var(--card-background-color, #fff));
  min-width: 0;
}
.connector-item-copy { min-width: 0; }
@media (max-width: 980px) {
  .layout, .services-row { grid-template-columns: 1fr; }
  .page { padding: 14px; }
}
.section-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 12px;
}
.section-sub { margin-top: 3px; }
.graph-card { padding-bottom: 12px; display: flex; flex-direction: column; }
.graph-wrap {
  width: 100%;
  flex: 1;
  display: flex;
  align-items: center;
  overflow-x: auto;
  border-radius: 10px;
  background: color-mix(in srgb, var(--primary-color, #03a9f4) 3%, var(--card-background-color, #fff));
  border: 1px solid var(--divider-color, rgba(127, 127, 127, .12));
}
.topology-svg {
  display: block;
  width: 100%;
  min-width: 820px;
  height: auto;
  font-family: inherit;
}
.edge { fill: none; stroke-width: 2.2; opacity: .92; }
.edge.direct { stroke: var(--success-color, #43a047); }
.edge.relayed { stroke: var(--warning-color, #fb8c00); stroke-dasharray: 8 6; }
.edge.connector { stroke: var(--info-color, #1e88e5); stroke-dasharray: 3 5; }
.edge-group { cursor: pointer; outline: none; }
.edge-group:hover .edge, .edge-group:focus .edge { stroke-width: 3.2; opacity: 1; }
.edge-label-bg {
  fill: var(--card-background-color, #fff);
  stroke: var(--divider-color, rgba(127, 127, 127, .22));
  stroke-width: 1;
}
.edge-label {
  fill: var(--secondary-text-color, #4b5563);
  font-size: 11px;
  font-weight: 500;
  pointer-events: none;
}
.node { cursor: pointer; outline: none; }
.node-box {
  fill: var(--card-background-color, #fff);
  stroke: var(--divider-color, rgba(127, 127, 127, .35));
  stroke-width: 1.6;
  transition: stroke-width .12s ease, filter .12s ease;
}
.node:hover .node-box, .node:focus .node-box { stroke-width: 2.8; filter: drop-shadow(0 2px 4px rgba(0, 0, 0, .16)); }
.node.selected .node-box { stroke-width: 3.2; stroke: var(--accent-color, var(--primary-color, #03a9f4)); filter: drop-shadow(0 3px 6px rgba(0, 0, 0, .2)); }
.node.local .node-box { fill: var(--primary-color, #03a9f4); stroke: var(--primary-color, #03a9f4); }
.node.local .node-title, .node.local .node-sub, .node.local .node-meta { fill: var(--text-primary-color, #fff); }
.node.peer .node-box { stroke: color-mix(in srgb, var(--primary-color, #03a9f4) 55%, var(--divider-color, #ccc)); }
.node.connector .node-box { stroke-dasharray: 5 4; }
.node-title { font-size: 13px; font-weight: 650; fill: var(--primary-text-color, #1f2937); }
.node-sub { font-size: 11px; fill: var(--secondary-text-color, #6b7280); }
.node-meta { font-size: 11px; fill: var(--secondary-text-color, #6b7280); }
.node-dot { stroke: var(--card-background-color, #fff); stroke-width: 1.5; }
.node-dot.direct, .node-dot.connected { fill: var(--success-color, #43a047); }
.node-dot.relayed, .node-dot.connecting { fill: var(--warning-color, #fb8c00); }
.node-dot.disconnected, .node-dot.unknown { fill: var(--error-color, #e53935); }
.node.connector.status-connected .node-box { stroke: var(--success-color, #43a047); }
.node.connector.status-disconnected .node-box { stroke: var(--error-color, #e53935); }
.node.connector.status-connecting .node-box { stroke: var(--warning-color, #fb8c00); }
.legend { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; font-size: 12px; color: var(--secondary-text-color, #6b7280); }
.legend span { display: inline-flex; align-items: center; gap: 5px; }
.legend-swatch { display: inline-block; width: 24px; height: 0; border-top: 2.5px solid; }
.legend-swatch.direct { border-color: var(--success-color, #43a047); }
.legend-swatch.relayed { border-color: var(--warning-color, #fb8c00); border-top-style: dashed; }
.legend-swatch.connector { border-color: var(--info-color, #1e88e5); border-top-style: dotted; }
.details-card { min-height: 260px; }
.details-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10px;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--divider-color, rgba(127, 127, 127, .18));
  margin-bottom: 12px;
}
.details-head h2 { font-size: 18px; overflow-wrap: anywhere; }
.pill {
  display: inline-flex;
  align-items: center;
  border-radius: 999px;
  padding: 3px 9px;
  font-size: 11px;
  font-weight: 600;
  white-space: nowrap;
  background: color-mix(in srgb, var(--secondary-text-color, #6b7280) 12%, transparent);
  color: var(--secondary-text-color, #4b5563);
}
.pill.status-connected { color: var(--success-color, #2e7d32); background: color-mix(in srgb, var(--success-color, #43a047) 14%, transparent); }
.pill.status-disconnected { color: var(--error-color, #c62828); background: color-mix(in srgb, var(--error-color, #e53935) 14%, transparent); }
.pill.status-connecting, .pill.status-relayed { color: var(--warning-color, #ef6c00); background: color-mix(in srgb, var(--warning-color, #fb8c00) 14%, transparent); }
.details-list { margin: 0; display: grid; gap: 0; }
.kv {
  display: grid;
  grid-template-columns: minmax(88px, 38%) minmax(0, 1fr);
  gap: 10px;
  padding: 7px 0;
  border-bottom: 1px dashed var(--divider-color, rgba(127, 127, 127, .14));
  font-size: 13px;
}
.kv:last-child { border-bottom: none; }
.kv dt { color: var(--secondary-text-color, #6b7280); }
.kv dd { margin: 0; overflow-wrap: break-word; }
.count-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 20px;
  height: 20px;
  border-radius: 999px;
  padding: 0 6px;
  font-size: 11px;
  background: var(--primary-color, #03a9f4);
  color: var(--text-primary-color, #fff);
}
.connection-item {
  border: 1px solid var(--divider-color, rgba(127, 127, 127, .18));
  border-radius: 10px;
  padding: 10px;
  margin-bottom: 8px;
  background: color-mix(in srgb, var(--primary-color, #03a9f4) 3%, var(--card-background-color, #fff));
}
.connection-head { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; margin-bottom: 4px; }
.connection-title { font-size: 12px; font-weight: 600; overflow-wrap: anywhere; }
.connection-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 0 10px; }
.connection-grid .kv { display: block; padding: 4px 0; border-bottom: none; font-size: 12px; }
.connection-grid .kv dt { font-size: 11px; }
.connection-grid .kv dd { margin-top: 1px; }
.hint { margin: 14px 0 0; }
.table-wrap { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; font-size: 13px; }
th {
  text-align: left;
  color: var(--secondary-text-color, #6b7280);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: .04em;
  text-transform: uppercase;
  padding: 8px 10px;
  border-bottom: 1px solid var(--divider-color, rgba(127, 127, 127, .22));
  white-space: nowrap;
}
td {
  padding: 9px 10px;
  border-bottom: 1px solid var(--divider-color, rgba(127, 127, 127, .12));
  vertical-align: top;
}
tbody tr:last-child td { border-bottom: none; }
tbody tr:hover { background: color-mix(in srgb, var(--primary-color, #03a9f4) 5%, transparent); }
.table-title { display: block; font-weight: 600; }
.table-sub { display: block; color: var(--secondary-text-color, #6b7280); font-size: 11px; margin-top: 2px; overflow-wrap: anywhere; }
.empty-inline { color: var(--secondary-text-color, #6b7280); font-size: 13px; padding: 10px 0; }
.empty-card, .loading-card, .error-card { text-align: center; padding: 36px 20px; }
.loading-card { display: flex; align-items: center; justify-content: center; gap: 10px; color: var(--secondary-text-color, #6b7280); }
.spinner {
  width: 18px;
  height: 18px;
  border: 2px solid var(--divider-color, #d1d5db);
  border-top-color: var(--primary-color, #03a9f4);
  border-radius: 50%;
  display: inline-block;
  animation: et-spin .8s linear infinite;
}
@keyframes et-spin { to { transform: rotate(360deg); } }
.error-card h2 { color: var(--error-color, #c62828); margin-bottom: 8px; }
.error-card p { color: var(--secondary-text-color, #6b7280); font-size: 13px; margin: 0 0 16px; overflow-wrap: anywhere; }
@media (max-width: 620px) {
  .page { padding: 10px; }
  .header-controls { justify-content: flex-start; }
  .summary-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .connection-grid { grid-template-columns: 1fr; }
  .kv { grid-template-columns: 1fr; gap: 2px; }
}
`;

if (!customElements.get(PANEL_TAG)) {
  customElements.define(PANEL_TAG, EasyTierTopologyPanel);
}
