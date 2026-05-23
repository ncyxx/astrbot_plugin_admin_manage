# astrbot_plugin_admin_manage

在 QQ 群 / 私聊中动态管理 **AstrBot 自身管理员名单**（`cmd_config.json` 中的 `admins_id`）。

## 跟 qqadmin 是两回事

| 维度 | 本插件 | astrbot_plugin_qqadmin |
|---|---|---|
| 管的是 | AstrBot 内部权限：谁能调用机器人的管理类命令 | QQ 群内权限：谁是群主 / 群管 |
| 写入对象 | `cmd_config.json` 的 `admins_id` | 调 NapCat OneBot `set_group_admin` API |
| 机器人需要 | 无 | 该 QQ 群的群主权限 |

## 命令清单

所有命令前需带唤醒前缀（默认 `/`）。

| 命令 | 别名 | 触发位置 | 权限 |
|---|---|---|---|
| `/管理员` | `加管` `添加管理员` `授权管理员` `添加机器人管理员` `bot-admin-add` | 群 / 私聊 | 现有管理员 |
| `/管理员 <QQ>` | 同上（带参数=添加） | 群 / 私聊 | 现有管理员 |
| `/删除管理员 <QQ>` | `删管` `撤销管理员` `删除机器人管理员` `bot-admin-del` | 群 / 私聊 | 现有管理员 |

### 用法示例

```
[群/私聊]  你 -> 机器人:  /管理员
           机器人 -> 你:   AstrBot 管理员（2 人，与 QQ 群管理无关）：
                         1. <你的QQ号>
                         2. <其他管理员QQ号>

[群/私聊]  你 -> 机器人:  /管理员 <QQ号>
           机器人 -> 你:   [OK] 已把 <QQ号> 加为机器人管理员（当前共 N 人）

[群/私聊]  你 -> 机器人:  /删除管理员 <QQ号>
           机器人 -> 你:   [OK] 已移除 <QQ号>（当前共 N 人）
```

## 安全设计

1. **仅现有管理员可调** —— 防任何人私自提权自己
2. **不能删到 0 管理员** —— 防误删导致整个机器人失控
3. **QQ 号必须纯数字** —— 防止脏数据写入配置

## 第一个管理员怎么来

冷启动时 `admins_id` 默认是 `["astrbot"]`（占位符）。第一次必须手动：

1. 浏览器开 AstrBot Dashboard
2. 配置 -> 滚到 `admins_id` -> 加你自己的 QQ 号 -> 保存

之后你就能用本插件继续加 / 减其他管理员。

## 配置持久化

修改写入 `data/cmd_config.json`，热生效，无需重启容器。

## 卸载

Dashboard -> 插件 -> 卸载，或直接删除插件目录后重启容器。

卸载本插件**不会清除已设置的管理员**（数据存在 `cmd_config.json`，与插件解耦）。

## 手动安装注意：plugin_set 白名单

如果你是直接把插件目录放进 `data/plugins/`（不是通过 Dashboard 安装按钮装的），AstrBot 会成功加载插件但不会自动注册命令路由。

**症状**：日志里看到 "Loading plugin astrbot_plugin_admin_manage ..." 成功，但 QQ 里发任何命令都没反应（消息会被 LLM 当对话处理）。

**修复**：在 Dashboard 的插件管理页找到本插件，把启用开关切一下；或手动编辑 `cmd_config.json` 的 `plugin_set` 数组加上 `astrbot_plugin_admin_manage`。
