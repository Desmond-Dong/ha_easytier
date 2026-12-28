const REFRESH_MS = 30000;
const PANEL_TAG = "easytier-topology-panel";

const STRINGS = {
  en: {
    title: "EasyTier Topology",
    subtitle: "Read-only view of peers, routes, latency, and connectors",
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
  },
  zh: {
    title: "EasyTier 拓扑",
    subtitle: "只读查看 peer、路由、延迟和 connector",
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
        ${kv(t("rx"), escapeHtml(formatBytes(connection.rx_bytes)))}
        ${kv(t("tx"), escapeHtml(formatBytes(connection.tx_bytes)))}
        ${kv(t("address"), escapeHtml(connection.remote_addr || connection.resolved_remote_addr || t("none")))}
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
        kv(t("virtual_ipv4"), escapeHtml(peer.virtual_ipv4 || t("none"))),
        kv(t("virtual_ipv6"), escapeHtml(peer.virtual_ipv6 || t("none"))),
        kv(
          t("nat_type"),
          escapeHtml(
            `${natLabel(peer.nat_udp, lang, t)} / ${natLabel(peer.nat_tcp, lang, t)}`,
          ),
        ),
        kv(t("public_ips"), escapeHtml(listValue(peer.public_ips))),
        kv(t("version"), escapeHtml(peer.version || t("none"))),
        kv(t("connections"), escapeHtml(formatNumber(peer.conn_count))),
        kv(t("features"), escapeHtml(listValue(peer.features))),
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
  const rows = [
    kv(t("hostname"), escapeHtml(node.hostname || t("none"))),
    kv(t("peer_id"), escapeHtml(formatNumber(node.peer_id))),
    kv(t("instance"), escapeHtml(node.instance_name || t("none"))),
    kv(t("version"), escapeHtml(node.version || t("none"))),
    kv(t("virtual_ipv4"), escapeHtml(node.virtual_ipv4 || t("none"))),
    kv(t("interface_ipv4"), escapeHtml(listValue(node.interface_ipv4s))),
    kv(t("interface_ipv6"), escapeHtml(listValue(node.interface_ipv6s))),
    kv(t("public_ips"), escapeHtml(listValue(node.public_ips))),
    kv(
      t("nat_type"),
      escapeHtml(
        `${natLabel(node.nat_udp, lang, t)} / ${natLabel(node.nat_tcp, lang, t)}`,
      ),
    ),
    kv(t("listen_addresses"), escapeHtml(listValue(node.listeners))),
    kv(t("proxy_cidrs"), escapeHtml(listValue(node.proxy_cidrs))),
    kv(t("features"), escapeHtml(listValue(node.feature_flags))),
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
      return `<tr>
        <td><span class="table-title">${escapeHtml(title)}</span><span class="table-sub">#${escapeHtml(route.peer_id)}${virtualIp ? ` · ${escapeHtml(virtualIp)}` : ""}${peer ? "" : ` · ${escapeHtml(t("no_peers"))}`}</span></td>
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
  const rows = connectors
    .map((connector) => {
      const statusKey = connectorStatusKey(connector);
      return `<tr>
        <td><span class="table-title">${escapeHtml(shortConnectorUrl(connector.url))}</span><span class="table-sub">${escapeHtml(connector.url || "")}</span></td>
        <td><span class="pill status-${escapeHtml(statusKey)}">${escapeHtml(connectorStatus(connector, t))}</span></td>
      </tr>`;
    })
    .join("");
  return `<div class="table-wrap">
    <table>
      <thead>
        <tr>
          <th>${escapeHtml(t("url"))}</th>
          <th>${escapeHtml(t("status"))}</th>
        </tr>
      </thead>
      <tbody>${rows}</tbody>
    </table>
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
    const summary = [
      [t("peers"), String(peers.length)],
      [t("direct"), String(directCount)],
      [t("relayed"), String(relayedCount)],
      [t("avg_latency"), average === null ? "—" : formatLatency(average)],
      [t("connectors"), `${connectedConnectors}/${connectors.length}`],
    ]
      .map(
        ([label, value]) => `<div class="summary-item card">
          <div class="summary-label">${escapeHtml(label)}</div>
          <div class="summary-value">${escapeHtml(value)}</div>
        </div>`,
      )
      .join("");

    const staleBanner = entry.available
      ? ""
      : `<div class="warning-banner">${escapeHtml(t("stale"))}</div>`;

    const content = !entry.node
      ? `<div class="card empty-card">${escapeHtml(t("stale"))}</div>`
      : `<div class="summary-grid">${summary}</div>
        <div class="layout">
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
        </div>
        <div class="tables-grid">
          <section class="card table-card">
            <div class="section-head"><h2>${escapeHtml(t("route_table"))}</h2></div>
            ${renderRouteTable(entry, t)}
          </section>
          <section class="card table-card">
            <div class="section-head"><h2>${escapeHtml(t("connector_list"))}</h2></div>
            ${renderConnectorTable(entry, t)}
          </section>
        </div>`;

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
.layout {
  display: grid;
  grid-template-columns: minmax(0, 2.15fr) minmax(290px, 1fr);
  gap: 16px;
  align-items: start;
}
.tables-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.6fr) minmax(280px, 1fr);
  gap: 16px;
  margin-top: 16px;
  align-items: start;
}
@media (max-width: 980px) {
  .layout, .tables-grid { grid-template-columns: 1fr; }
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
.graph-card { padding-bottom: 12px; }
.graph-wrap {
  width: 100%;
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
.kv dd { margin: 0; overflow-wrap: anywhere; }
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
