# proxy-rules

自动构建并发布代理规则集与多格式地理数据库的开源仓库，每日通过 GitHub Actions 定时更新。

---

## 分支架构

本仓库采用 3 分支分离发布，避免源码与构建产物混杂：

| 分支 | 说明 | 主要内容 |
| :--- | :--- | :--- |
| `main` | 源码分支 | 构建脚本、配置文件与 GitHub Actions 工作流 |
| `release-rules` | 客户端规则集分支 | **Mihomo**（二进制 `.mrs`、`.yaml`、`.txt`）、**Surge**（`DOMAIN-SET` 与 `RULE-SET` `.list`）、**Loon**（`.list`）规则；分支根目录附完整规则索引表 |
| `release-geo` | 地理数据库分支 | `geoip.dat`、`geosite.dat`、`geoip.metadb`、`country.mmdb`、`geoip-lite.dat`、`geosite-lite.dat`、`geoip-lite.metadb`、`country-lite.mmdb`、`geoip.db`、`geosite.db`、`GeoLite2-ASN.mmdb` 及对应 `.sha256sum` 校验文件 |

> **提示**：建议在客户端中优先订阅 `release-rules` 分支的规则集与 `release-geo` 分支的地理数据库；完整规则清单与文件名请参阅 `release-rules` 分支根目录的索引表。

---

## 快速使用

以下示例均直接指向本仓库的 `raw.githubusercontent.com` 原始文件地址。如所在网络环境访问 GitHub Raw 不稳定，可按需替换为自己信任的镜像或加速地址。

### Mihomo

#### 1. 使用 `rule-providers`（`.mrs` 二进制格式）

`.mrs` 是 Mihomo 支持的二进制规则集格式，体积小、加载快，推荐在 `behavior` 为 `domain` 或 `ipcidr` 时优先使用：

```yaml
rule-providers:
  cn-domain:
    type: http
    behavior: domain
    format: mrs
    url: "https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-rules/mihomo/domain/cn.mrs"
    path: ./ruleset/cn-domain.mrs
    interval: 86400

  cn-ip:
    type: http
    behavior: ipcidr
    format: mrs
    url: "https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-rules/mihomo/ipcidr/cn.mrs"
    path: ./ruleset/cn-ip.mrs
    interval: 86400

rules:
  - RULE-SET,cn-domain,DIRECT
  - RULE-SET,cn-ip,DIRECT,no-resolve
```

#### 2. 使用 `geox-url`（地理数据库）

将 Mihomo 的 Geo 数据库指向 `release-geo` 分支：

```yaml
geodata-mode: true
geo-auto-update: true
geo-update-interval: 24

geox-url:
  geoip: "https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/geoip.dat"
  geosite: "https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/geosite.dat"
  mmdb: "https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/country.mmdb"
  asn: "https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/GeoLite2-ASN.mmdb"
```

如需验证下载完整性，可拉取 `release-geo` 分支中对应的 `.sha256sum` 校验文件进行比对。

### Surge

在 Surge 配置的 `[Rule]` 段中订阅 `DOMAIN-SET` 或 `RULE-SET`（具体文件名以 `release-rules` 分支根目录索引表为准）：

```ini
[Rule]
DOMAIN-SET,https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-rules/surge/domain/cn.list,DIRECT,update-interval=86400
RULE-SET,https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-rules/surge/ruleset/cn.list,DIRECT,update-interval=86400
```

### Loon

在 Loon 配置的 `[Remote Rule]` 段中订阅远程规则集（具体文件名以 `release-rules` 分支根目录索引表为准）：

```ini
[Remote Rule]
https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-rules/loon/ruleset/cn.list,policy=DIRECT,enabled=true
```

---

## 数据来源

上游数据源选型对齐 [MetaCubeX/meta-rules-dat](https://github.com/MetaCubeX/meta-rules-dat)：

| 数据类型 | 上游来源 |
| :--- | :--- |
| **GeoSite** | [v2fly/domain-list-community](https://github.com/v2fly/domain-list-community) + [cokebar/gfwlist2dnsmasq](https://github.com/cokebar/gfwlist2dnsmasq) |
| **GeoIP** | [Loyalsoldier/geoip](https://github.com/Loyalsoldier/geoip) |
| **GeoIP-lite & ASN** | [xishang0128/geoip](https://github.com/xishang0128/geoip) |

---

## 致谢

- 特别感谢 **[MetaCubeX/meta-rules-dat](https://github.com/MetaCubeX/meta-rules-dat)**：提供了上游数据源选型、Geo 数据库与 `.mrs` 构建生态参考。
- 特别感谢 **[yuumimi/rules](https://github.com/yuumimi/rules)**：提供了清晰的多客户端规则发布结构与展示灵感。
- 同时感谢以下上游与生态项目：
  - [v2fly/domain-list-community](https://github.com/v2fly/domain-list-community)
  - [Loyalsoldier/geoip](https://github.com/Loyalsoldier/geoip)
  - [xishang0128/geoip](https://github.com/xishang0128/geoip)
  - [cokebar/gfwlist2dnsmasq](https://github.com/cokebar/gfwlist2dnsmasq)
  - [MetaCubeX/mihomo](https://github.com/MetaCubeX/mihomo)

---

## 说明

- 本项目仅做自动化整合、格式转换与定时发布，数据版权归各上游项目所有。
- 如有规则增删或分类调整需求，建议优先向上游对应项目提交 PR 或 Issue。
