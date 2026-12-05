# Snapmaker Orca 静音预设（`snapmaker-orca-config/`）

本目录仅包含已脱敏（无账号/序列号/路径信息）的 Snapmaker U1 静音预设，覆盖机器上限、PLA 静音风扇与全部 8 档系统层高。

## 包含内容

- **`machine/`**：`Snapmaker U1 Quiet (0.4 nozzle)` — 与 `90_quiet.cfg` 上限对齐，保证时间预估准确，打印特性保持官方默认。
- **`filament/`**：`Generic PLA Quiet @U1` — 模型风扇最低 50%（短层/悬垂/桥接仍自动 100%），辅助风扇 70% → 50%。
- **`process/`**：覆盖 0.4 喷嘴全 8 档层高（`0.08` / `0.10 混色` / `0.12` / `0.16` / `0.20 高质量` / `0.20` / `0.24` / `0.28`），统一加入 **空移加速度 2500 + 空移速度 250** 并对齐加速度上限 5000。

## 安装步骤

> ⚠️ 请先**完全关闭 Snapmaker Orca** 再执行以下任一方式。

### 方式一：一键脚本安装（推荐）
```bash
python snapmaker-orca-config/install_orca_presets.py
```

### 方式二：手动复制
将本目录下的 `machine/`、`filament/`、`process/` 复制合并到 Snapmaker Orca 用户预设目录：
- **Windows**：`%APPDATA%\Snapmaker_Orca\user\default\`
- **macOS**：`~/Library/Application Support/Snapmaker_Orca/user/default/`
- **Linux**：`~/.config/Snapmaker_Orca/user/default/`

重启 Snapmaker Orca 后，选择机器 `Snapmaker U1 Quiet (0.4 nozzle)`、对应层高的 `Quiet @Snapmaker U1` 工艺及 `Generic PLA Quiet @U1` 即可使用。
