# config

媒体播放器聚合订阅与规则集。由 GitHub Actions 从上游 [hafrey1/LunaTV-config](https://github.com/hafrey1/LunaTV-config) 同步生成（上游自带健康检测，本仓库不再重复探测）。

## 文件

| 文件 | 用于 | 说明 |
|---|---|---|
| `media/hongguo-web.js` | hongguo-web | 全源聚合 JS 源，一次搜索并发查所有源，结果带源名徽标；首页分类保留父子层级，点击自动对源取详情 |
| `media/marcomovie.json` | MarcoMovie（总集） | 69 个源（正规 39 + 不正规 30），TVBox 格式 `sites` 配置，每个源为 `type:1` 苹果 CMS 接口 |
| `media/marcomovie-normal.json` | MarcoMovie（正规） | 仅 39 个正规源（🎬） |
| `media/marcomovie-adult.json` | MarcoMovie（不正规） | 仅 30 个成人源（🔞） |
| `media/tvbox.json` | TVBox / FongMi 等 | **总集**：69 个源（正规 39 + 不正规 30）+ APTV 直播，另带 `spider`/`wallpaper`/`logo`/`rules` 空字段 |
| `media/tvbox-normal.json` | TVBox（正规） | 仅 39 个正规源（🎬）+ APTV 直播 |
| `media/tvbox-adult.json` | TVBox（不正规） | 仅 30 个成人源（🔞）+ APTV 直播 |
| `media/media-domains.yaml` | Clash / Mihomo | 媒体播放 CDN 域名规则集，包含 m3u8 主地址及其切片/TS 域名，供代理分流（通常设 DIRECT 直连），每周**增量**补充、只增不减 |
| `media/steam/steam-download.yaml` | Clash / Mihomo | Steam 下载 CDN 域名（含国区专属）→ DIRECT |
| `media/steam/steam-download-ip.yaml` | Clash / Mihomo | Steam 下载服务器 IP 段 → DIRECT（behavior: ipcidr） |
| `media/steam/steam-proxy.yaml` | Clash / Mihomo | Steam 商店/社区/聊天/API 域名 → 代理 |
| `media/LunaTV/` | 备份 / 直接使用 | 上游 6 个原始配置文件的镜像：`LunaTV-config.json/.txt`、`jin18.json/.txt`、`jingjian.json/.txt` |

## 导入方式

### hongguo-web

1. 网页顶栏「源」→「＋ 新增」，打开「导入数据源」弹窗
2. 「源地址 URL」填：
   ```
   https://raw.githubusercontent.com/summerscar/config/refs/heads/main/media/hongguo-web.js
   ```
3. 点导入。文件内带 `updateUrl`，之后会自动检查上游更新；也可以随时在管理面板点「检查源更新」手动触发。

### MarcoMovie

同样分三份，按需要选一份填入应用的配置地址：

| 版本 | 订阅地址 |
|---|---|
| 总集（69 源） | `https://raw.githubusercontent.com/summerscar/config/refs/heads/main/media/marcomovie.json` |
| 正规（39 源 🎬） | `https://raw.githubusercontent.com/summerscar/config/refs/heads/main/media/marcomovie-normal.json` |
| 不正规（30 源 🔞） | `https://raw.githubusercontent.com/summerscar/config/refs/heads/main/media/marcomovie-adult.json` |

或下载对应文件本地导入。

### TVBox / FongMi 等

三份都是标准 TVBox JSON，按需要选一份粘贴到「配置地址」：

| 版本 | 订阅地址 |
|---|---|
| 总集（69 源） | `https://raw.githubusercontent.com/summerscar/config/refs/heads/main/media/tvbox.json` |
| 正规（39 源 🎬） | `https://raw.githubusercontent.com/summerscar/config/refs/heads/main/media/tvbox-normal.json` |
| 不正规（30 源 🔞） | `https://raw.githubusercontent.com/summerscar/config/refs/heads/main/media/tvbox-adult.json` |

三份的直播均为 [APTV iptv.m3u](https://raw.githubusercontent.com/Kimentanm/aptv/master/m3u/iptv.m3u)（约 120 频道，含 CCTV/卫视，带 EPG），已写入 `lives` 字段。正规/不正规按上游源名里的 🎬/🔞 标记划分。

> 所有点播订阅（三份 `marcomovie*.json`、三份 `tvbox*.json`、`hongguo-web.js`）的源列表来自同一份上游数据，只是封装格式/筛选范围不同。正规/不正规均按源名里的 🎬/🔞 标记划分。

## Clash / Mihomo 媒体域名规则集

`media/media-domains.yaml` 是每个源抽取样例剧集、递归解析 m3u8（主播放列表 → 子播放列表 → TS 切片）得到的播放域名集合，格式为 Clash rule-set YAML（`payload` 里是裸域名）。用 YAML 而非 `.mrs` 是为了可读、方便查找与维护，且 CI 无需额外二进制。

订阅地址：

```
https://raw.githubusercontent.com/summerscar/config/refs/heads/main/media/media-domains.yaml
```

Mihomo 配置示例（把这些域名直连，避免国内 CDN 绕代理）：

```yaml
rule_providers:
  media:
    type: http
    format: yaml
    behavior: domain
    url: https://raw.githubusercontent.com/summerscar/config/refs/heads/main/media/media-domains.yaml
    path: ./rule_sets/media.yaml
    interval: 86400

rules:
  - RULE-SET(media, DIRECT)
```

> 老版本 Clash 若不支持 rule provider，可直接把 `payload` 下的域名复制进自己的 `DOMAIN-SUFFIX` 规则。若你的客户端确实需要 `.mrs`，可用 `mihomo convert-ruleset domain yaml media-domains.yaml media-domains.mrs` 本地转换（该格式二进制、不便人工维护，故仓库默认提供 YAML）。

## Steam 专用分流规则

目标：**下载 CDN 直连**（快、不走代理流量），**商店/社区走代理**。由 `scripts/generate_steam_rules.py` 从内置清单生成（Steam 域名/IP 相对稳定，人工维护清单即可，无需定时任务）。

rule-set 本身只带 `payload` 域名/IP，**策略由主配置引用 rule provider 时指定**，所以下载直连与商店代理是两个独立文件：

| 文件 | behavior | 用途 | 引用策略 |
|---|---|---|---|
| `media/steam/steam-download.yaml` | domain | 下载 CDN 域名（含国区专属） | `RULE-SET(steam-download, DIRECT)` |
| `media/steam/steam-download-ip.yaml` | ipcidr | 下载服务器 IP 段 | `RULE-SET(steam-download-ip, DIRECT)` |
| `media/steam/steam-proxy.yaml` | domain | 商店/社区/聊天/API | `RULE-SET(steam-proxy, <代理策略>)` |

订阅地址（把 `<代理策略>` 换成你配置里的代理组名，如 `🚀 节点选择`）：

```
https://raw.githubusercontent.com/summerscar/config/refs/heads/main/media/steam/steam-download.yaml
https://raw.githubusercontent.com/summerscar/config/refs/heads/main/media/steam/steam-download-ip.yaml
https://raw.githubusercontent.com/summerscar/config/refs/heads/main/media/steam/steam-proxy.yaml
```

Mihomo 完整配置示例：

```yaml
rule_providers:
  steam-download:
    type: http
    format: yaml
    behavior: domain
    url: https://raw.githubusercontent.com/summerscar/config/refs/heads/main/media/steam/steam-download.yaml
    path: ./rule_sets/steam-download.yaml
    interval: 86400
  steam-download-ip:
    type: http
    format: yaml
    behavior: ipcidr
    url: https://raw.githubusercontent.com/summerscar/config/refs/heads/main/media/steam/steam-download-ip.yaml
    path: ./rule_sets/steam-download-ip.yaml
    interval: 86400
  steam-proxy:
    type: http
    format: yaml
    behavior: domain
    url: https://raw.githubusercontent.com/summerscar/config/refs/heads/main/media/steam/steam-proxy.yaml
    path: ./rule_sets/steam-proxy.yaml
    interval: 86400

rules:
  # 顺序很重要：download 必须先于 proxy 匹配。
  # 因为 steamstatic.com 在代理清单里，而 fastly.steamstatic.com 是下载域名，
  # Mihomo 用 DOMAIN-SUFFIX 语义，后者会被前者命中——download 放前面才能让下载直连。
  - RULE-SET(steam-download, DIRECT)
  - RULE-SET(steam-download-ip, DIRECT)
  - RULE-SET(steam-proxy, 🚀 节点选择)   # 改成你的代理策略组名
```

> 域名清单带 DOMAIN-SUFFIX 语义：写 `steamcontent.com` 即覆盖 `*.steamcontent.com`，所以 payload 里不放通配符。引用来源：[linux.do 国区直连配置](https://linux.do/t/topic/280636)、[icemilk 精细拆分](https://www.icemilk.cc/archives/f5700483.html)、[robinxb Clash Verge 写法](https://robinxb.com/posts/2025/clash-verge-with-steam)。

## 自动更新

| Workflow | 频率 | 内容 |
|---|---|---|
| `.github/workflows/update.yml` | 每天 UTC 00:00（北京 08:00） | 拉取上游 `api_site` 生成两个订阅文件，并把上游 6 个原始配置（JSON/TXT）镜像到 `media/LunaTV/`，有变化则提交 |
| `.github/workflows/update-media-rules.yml` | 每周一 UTC 01:00（北京 09:00） | 抽样每个源、递归解析 m3u8 提取播放域名，**增量合并**进规则集（只增不减），有新增则提交 |

两个 workflow 均支持在 Actions 页面手动触发 `workflow_dispatch`。规则集任务若抓取异常（域名少于 10 个）会放弃提交，避免把坏数据写进仓库；因采用增量合并，即使某次抓取不完整也不会丢失已有域名。

## 说明

- 源的实际可用性由上游维护；本仓库只做格式转换与同步。
- 内容版权归各平台所有，请遵守当地法律法规，仅作个人学习自用。
