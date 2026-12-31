# proxy-rules

自动构建并发布代理规则集与多格式地理数据库的开源仓库，每日通过 GitHub Actions 定时更新。

---

## 下载地址

### 地理数据库

在客户端中订阅时，建议复制 **GitHub Raw** 列的下载链接。jsDelivr 节点可能因缓存或大小限制而延迟更新或下载失败。

| 文件名 | GitHub Raw | jsDelivr | jsDelivr (CF) | SHA-256 |
| :--- | :---: | :---: | :---: | :---: |
| `country.mmdb` | [下载](https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/country.mmdb) | [下载](https://cdn.jsdelivr.net/gh/jklolixxs/proxy-rules@release-geo/country.mmdb) | [下载](https://testingcf.jsdelivr.net/gh/jklolixxs/proxy-rules@release-geo/country.mmdb) | [校验文件](https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/country.mmdb.sha256sum) |
| `country-lite.mmdb` | [下载](https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/country-lite.mmdb) | [下载](https://cdn.jsdelivr.net/gh/jklolixxs/proxy-rules@release-geo/country-lite.mmdb) | [下载](https://testingcf.jsdelivr.net/gh/jklolixxs/proxy-rules@release-geo/country-lite.mmdb) | [校验文件](https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/country-lite.mmdb.sha256sum) |
| `geoip.dat` | [下载](https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/geoip.dat) | [下载](https://cdn.jsdelivr.net/gh/jklolixxs/proxy-rules@release-geo/geoip.dat) | [下载](https://testingcf.jsdelivr.net/gh/jklolixxs/proxy-rules@release-geo/geoip.dat) | [校验文件](https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/geoip.dat.sha256sum) |
| `geoip.db` | [下载](https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/geoip.db) | [下载](https://cdn.jsdelivr.net/gh/jklolixxs/proxy-rules@release-geo/geoip.db) | [下载](https://testingcf.jsdelivr.net/gh/jklolixxs/proxy-rules@release-geo/geoip.db) | [校验文件](https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/geoip.db.sha256sum) |
| `geoip.metadb` | [下载](https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/geoip.metadb) | [下载](https://cdn.jsdelivr.net/gh/jklolixxs/proxy-rules@release-geo/geoip.metadb) | [下载](https://testingcf.jsdelivr.net/gh/jklolixxs/proxy-rules@release-geo/geoip.metadb) | [校验文件](https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/geoip.metadb.sha256sum) |
| `geoip-lite.dat` | [下载](https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/geoip-lite.dat) | [下载](https://cdn.jsdelivr.net/gh/jklolixxs/proxy-rules@release-geo/geoip-lite.dat) | [下载](https://testingcf.jsdelivr.net/gh/jklolixxs/proxy-rules@release-geo/geoip-lite.dat) | [校验文件](https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/geoip-lite.dat.sha256sum) |
| `geoip-lite.metadb` | [下载](https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/geoip-lite.metadb) | [下载](https://cdn.jsdelivr.net/gh/jklolixxs/proxy-rules@release-geo/geoip-lite.metadb) | [下载](https://testingcf.jsdelivr.net/gh/jklolixxs/proxy-rules@release-geo/geoip-lite.metadb) | [校验文件](https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/geoip-lite.metadb.sha256sum) |
| `geosite.dat` | [下载](https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/geosite.dat) | [下载](https://cdn.jsdelivr.net/gh/jklolixxs/proxy-rules@release-geo/geosite.dat) | [下载](https://testingcf.jsdelivr.net/gh/jklolixxs/proxy-rules@release-geo/geosite.dat) | [校验文件](https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/geosite.dat.sha256sum) |
| `geosite.db` | [下载](https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/geosite.db) | [下载](https://cdn.jsdelivr.net/gh/jklolixxs/proxy-rules@release-geo/geosite.db) | [下载](https://testingcf.jsdelivr.net/gh/jklolixxs/proxy-rules@release-geo/geosite.db) | [校验文件](https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/geosite.db.sha256sum) |
| `geosite-lite.dat` | [下载](https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/geosite-lite.dat) | [下载](https://cdn.jsdelivr.net/gh/jklolixxs/proxy-rules@release-geo/geosite-lite.dat) | [下载](https://testingcf.jsdelivr.net/gh/jklolixxs/proxy-rules@release-geo/geosite-lite.dat) | [校验文件](https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/geosite-lite.dat.sha256sum) |
| `GeoLite2-ASN.mmdb` | [下载](https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/GeoLite2-ASN.mmdb) | [下载](https://cdn.jsdelivr.net/gh/jklolixxs/proxy-rules@release-geo/GeoLite2-ASN.mmdb) | [下载](https://testingcf.jsdelivr.net/gh/jklolixxs/proxy-rules@release-geo/GeoLite2-ASN.mmdb) | [校验文件](https://raw.githubusercontent.com/jklolixxs/proxy-rules/release-geo/GeoLite2-ASN.mmdb.sha256sum) |

### 分类规则集

[查看完整规则索引](https://github.com/jklolixxs/proxy-rules/tree/release-rules#readme)，按分类和格式下载，或直接打开对应客户端的目录。

- **Mihomo**：[domain](https://github.com/jklolixxs/proxy-rules/tree/release-rules/mihomo/domain) 和 [ipcidr](https://github.com/jklolixxs/proxy-rules/tree/release-rules/mihomo/ipcidr)（`.mrs`、`.yaml`、`.txt`）、[classical](https://github.com/jklolixxs/proxy-rules/tree/release-rules/mihomo/classical)（`.yaml`）
- **Surge**：[DOMAIN-SET](https://github.com/jklolixxs/proxy-rules/tree/release-rules/surge/domain) 和 [RULE-SET](https://github.com/jklolixxs/proxy-rules/tree/release-rules/surge/ruleset)（`.list`）
- **Loon**：[RULE-SET](https://github.com/jklolixxs/proxy-rules/tree/release-rules/loon/ruleset)（`.list`）

---

## 分支架构

| 分支 | 主要内容 |
| :--- | :--- |
| [`main`](https://github.com/jklolixxs/proxy-rules/tree/main) | 源码、构建脚本、配置文件与 GitHub Actions 工作流 |
| [`release-rules`](https://github.com/jklolixxs/proxy-rules/tree/release-rules) | Mihomo、Surge 和 Loon 规则集及完整规则索引 |
| [`release-geo`](https://github.com/jklolixxs/proxy-rules/tree/release-geo) | 地理数据库及同名 `.sha256sum` 校验文件 |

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
