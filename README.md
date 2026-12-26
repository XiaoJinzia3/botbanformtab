# BotBan

一个 **MaLiLib（masa 系列模组的基础库）附属模组**：把名字带有指定前缀的玩家（默认 `bot_`）
从 **Tab 玩家列表** 和 **旁观模式中键菜单（传送到玩家）** 里屏蔽掉。

- 适用于 Minecraft **26.2 / 26.3**（Fabric），纯客户端模组，服务端无需安装。
- 依赖 [MaLiLib](https://www.curseforge.com/minecraft/mc-mods/malilib)，配置界面并入 MaLiLib 的配置系统，
  与其他 masa 模组（MiniHUD / Tweakeroo / Litematica 等）完全一致的风格。
- 产物：`build/26.2/botban-1.0.0-fabric-26.2.jar` 与 `build/26.3/botban-1.0.0-fabric-26.3.jar`。

## 功能

| 功能 | 说明 |
|---|---|
| Tab 列表屏蔽 | 名字以任一前缀开头的玩家不会出现在 Tab（玩家列表）界面中，列数/行数自动重排 |
| 旁观菜单屏蔽 | 旁观模式中键菜单 → 「传送到玩家」里的这些玩家会被移除，翻页与槽位自动重排 |
| 队伍子菜单屏蔽 | 从「传送到队伍」进入的成员列表同样生效（底层复用同一分类） |
| 前缀可配置 | 默认 `bot_`，可增删多个前缀，可开关大小写敏感 |

屏蔽只影响客户端的显示与菜单，不会影响服务端、也不会影响聊天、计分板等其他界面。

## 安装

1. 安装 Fabric Loader 与 [MaLiLib](https://www.curseforge.com/minecraft/mc-mods/malilib)：

   | 游戏版本 | 最低 Fabric Loader | 最低 MaLiLib | 产物 |
   |---|---|---|---|
   | Minecraft 26.2 | 0.19.3 | 0.29.3 | `botban-1.0.0-fabric-26.2.jar` |
   | Minecraft 26.3 | 0.20.1 | 0.30.2 | `botban-1.0.0-fabric-26.3.jar` |

2. 把对应版本的 jar 放进 `.minecraft/mods/`。
3. 启动游戏。日志里应出现 `botban 1.0.0` 的加载行。

## 配置

配置文件：`config/botban.json`，首次运行后由模组生成。

| 配置项 | 默认值 | 说明 |
|---|---|---|
| `hideTabListBots` | `true` | 在 Tab 列表中屏蔽机器人玩家 |
| `hideSpectatorMenuBots` | `true` | 在旁观模式中键菜单中屏蔽机器人玩家 |
| `ignoreCase` | `true` | 匹配前缀时忽略大小写（`Bot_` 也会被 `bot_` 匹配） |
| `botPrefixes` | `["bot_"]` | 机器人玩家名字前缀列表 |

图形界面：通过 **Mod Menu → MaLiLib → 配置界面**，在顶部的模组下拉框里选择 **BotBan**，
即可看到以上选项（与 MiniHUD、Tweakeroo 等 masa 模组的配置入口一致）。

## 从源码构建

构建不需要 Gradle、不需要联网：Minecraft 26.x 发布的是**未混淆**的官方命名 jar，
模组直接对着官方客户端 jar 与已安装的 MaLiLib 编译，再用 `jar` 打包。

```powershell
# 需要 JDK 25（javac/jar 在 PATH 上）与 Python 3
python tools/build.py          # 同时构建 26.2 与 26.3
python tools/build.py 26.3     # 只构建一个版本
python tools/build.py --clean  # 先清理 build/ 再构建
python tools/make_icon.py      # 重新生成模组图标（需要 Pillow）
```

最低版本兼容性构建（用最旧的 loader / MaLiLib 做编译验证，只作用于 26.2）。
`libs/` 不入库，需要先从 [Modrinth](https://modrinth.com/mod/malilib/version/0.29.3) 下载
`malilib-fabric-26.2-0.29.3.jar` 放到 `libs/`：

```powershell
python tools/build.py --loader 0.19.3 --malilib libs/malilib-fabric-26.2-0.29.3.jar 26.2
```

默认从 `D:\MC\.minecraft` 读取客户端、MaLiLib 与依赖库，可用环境变量覆盖：

```powershell
$env:BOTBAN_MC_DIR = 'D:\somewhere\.minecraft'
```

### 可选的启动自检

`tools/launch_test.py` 会在独立目录里只装 MaLiLib + BotBan 启动一次客户端，
并通过 `-Dbotban.selfTest=true` 让模组主动加载三个 Mixin 目标类，从而验证注入点全部成立：

```powershell
python tools/launch_test.py 26.3

# 校验最低版本组合：Fabric Loader 0.19.3 + MaLiLib 0.29.3
python tools/launch_test.py --loader 0.19.3 `
  --malilib libs/malilib-fabric-26.2-0.29.3.jar 26.2
```

日志中出现 `[BotBan] self-test: loaded ...` 即表示 Mixin 应用成功。

> 版本支持：26.2 的产物已在 **Fabric Loader 0.19.3 + MaLiLib 0.29.3** 组合下实测通过，
> 同时也在 0.20.1 + 0.29.6 下复测通过。

## 实现说明

| 目标 | 注入点 | 方式 |
|---|---|---|
| Tab 玩家列表 | `PlayerTabOverlay#getPlayerInfos()` | `@Inject(at = HEAD)`，先过滤机器人，再按原版比较器排序并套用 80 条上限 |
| 旁观菜单玩家 | `TeleportToPlayerMenuCategory#getItems()` | `@Inject(at = RETURN)`，过滤返回值 |
| 读取菜单项玩家信息 | `PlayerMenuItem#playerInfo` | `@Accessor` |

Tab 列表的关键在于顺序：原版 `getPlayerInfos()` 是「排序 → 取前 80 名」。如果在返回值上过滤，
被 80 人上限挤掉的玩家已经不在列表里，过滤后也回不来。所以这里在方法开头接管：
**先过滤机器人 → 再排序 → 最后套用同样的 80 条上限**，机器人不再占用名额，被挤出的正常玩家会回来。

旁观菜单每次取页都会重新询问 `category.getItems()`，所以过滤该返回值后，菜单会自动重排
槽位与翻页，不会留下空槽；同一分类也被「传送到队伍」的成员列表复用，因此队伍子菜单一并生效。

## 目录结构

```
src/main/java/fi/dy/masa/botban/
  BotBan.java                     Fabric 入口（ModInitializer），可选启动自检
  InitHandler.java                向 MaLiLib 注册配置与配置界面
  config/Configs.java             配置项定义与 JSON 读写
  gui/GuiConfigs.java             MaLiLib 配置界面
  util/PlayerFilter.java          前缀匹配逻辑
  util/TabListBuilder.java        Tab 列表重建：先过滤，再排序并套用 80 条上限
  mixin/MixinPlayerTabOverlay.java
  mixin/MixinTeleportToPlayerMenuCategory.java
  mixin/PlayerMenuItemAccessor.java
src/main/resources/
  fabric.mod.json                 构建时注入版本与依赖区间
  botban.mixins.json
  assets/botban/lang/{en_us,zh_cn}.json
  assets/botban/icon.png
tools/
  build.py                        编译 + 打包（两版本，支持 --loader / --malilib 兼容构建）
  launch_test.py                  可选的真实启动自检（支持 --loader / --malilib）
  make_icon.py                    生成图标
libs/
  malilib-fabric-26.2-0.29.3.jar  最低版本兼容构建用的 MaLiLib
```

## 许可

LGPL-3.0（与 masa 系列模组保持一致），详见源码文件头。
