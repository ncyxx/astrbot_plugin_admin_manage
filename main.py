from astrbot.api import logger
from astrbot.api.event import filter, AstrMessageEvent
from astrbot.api.star import Context, Star, register


@register("astrbot_plugin_admin_manage", "you", "管理 AstrBot 自身管理员名单 (admins_id)", "0.5.0")
class AdminManage(Star):
    """
    管理 AstrBot 的 admins_id 列表 —— 决定谁能调用机器人的"管理类"命令。
    与 astrbot_plugin_qqadmin (改 QQ 群本身的群主/群管) 是两个完全不同的概念，
    本插件只写 cmd_config.json，不调任何 QQ 群权限 API。
    群/私聊均可触发，但只允许现有 admin 操作。

    命令设计 (v0.5.0)：
        /管理员             —— 不带参数：列出当前所有管理员
        /管理员 <QQ>        —— 带 QQ 参数：添加该 QQ 为管理员
        /删除管理员 <QQ>    —— 删除指定 QQ 的管理员身份
    """

    def __init__(self, context: Context):
        super().__init__(context)

    @filter.permission_type(filter.PermissionType.ADMIN)
    @filter.command("管理员", alias={"加管", "添加管理员", "授权管理员", "添加机器人管理员", "bot-admin-add"})
    async def admin_add_or_list(self, event: AstrMessageEvent, qq: str = ""):
        """不带参数 → 列表；带 QQ 参数 → 添加。"""
        qq = (qq or "").strip()

        cfg = self.context.get_config()
        admins = list(cfg.get("admins_id", []) or [])

        # 无参数：列表
        if not qq:
            if not admins:
                yield event.plain_result("当前没有机器人管理员")
                return
            lines = [f"AstrBot 管理员（{len(admins)} 人，与 QQ 群管理无关）："]
            for i, a in enumerate(admins, 1):
                lines.append(f"{i}. {a}")
            yield event.plain_result("\n".join(lines))
            return

        # 有参数：添加
        if not qq.isdigit():
            yield event.plain_result("用法：/管理员 <QQ号>（添加）或 /管理员（查看列表）")
            return
        if qq in admins:
            yield event.plain_result(f"{qq} 已经是机器人管理员")
            return
        admins.append(qq)
        cfg["admins_id"] = admins
        cfg.save_config()
        logger.info(f"[admin_manage] added bot admin: {qq} by {event.get_sender_id()}")
        yield event.plain_result(f"✅ 已把 {qq} 加为机器人管理员（当前共 {len(admins)} 人）")

    @filter.permission_type(filter.PermissionType.ADMIN)
    @filter.command("删除管理员", alias={"删管", "撤销管理员", "删除机器人管理员", "bot-admin-del"})
    async def admin_remove(self, event: AstrMessageEvent, qq: str = ""):
        qq = (qq or "").strip()
        if not qq.isdigit():
            yield event.plain_result("用法：/删除管理员 <QQ号>")
            return
        cfg = self.context.get_config()
        admins = list(cfg.get("admins_id", []) or [])
        if qq not in admins:
            yield event.plain_result(f"{qq} 不在机器人管理员列表")
            return
        if len(admins) == 1:
            yield event.plain_result("当前只剩一个机器人管理员，禁止移除（防失控）")
            return
        admins.remove(qq)
        cfg["admins_id"] = admins
        cfg.save_config()
        logger.info(f"[admin_manage] removed bot admin: {qq} by {event.get_sender_id()}")
        yield event.plain_result(f"✅ 已移除 {qq}（当前共 {len(admins)} 人）")
