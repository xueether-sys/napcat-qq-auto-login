# NapCat QQ Auto Login

通过 NapCat WebUI 检查 QQ 登录状态，并在掉线后尝试重新登录的 Python 脚本。

当前为开发版本。现有代码的凭据获取流程存在启动问题，具体见下方「已知限制」。

## 准备环境

准备一个可访问的 NapCat WebUI 实例，并进入项目根目录。建议使用 Python 3.14。

Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## 配置

首次配置时，将 `example_config.json` 复制为 `config.json`。已有配置时，直接检查现有文件中的字段。

| 字段 | 填写方式 |
| --- | --- |
| `qq_account` | 要登录的 QQ 账号 |
| `qq_password` | QQ 密码 |
| `napcat_token` | NapCat WebUI 的 Token |
| `host` | WebUI 的主机名或 IP，例如 `127.0.0.1` |
| `port` | WebUI 端口，填写为字符串，例如 `"6099"` |
| `scheme` | WebUI 使用的协议前缀，例如 `"http://"` 或 `"https://"` |
| `retry_time` | 登录失败重试的次数阈值 |
| `qq_password_md5`、`napcat_token_sha256` | 首次启动前都留空，由脚本生成并写回 |
| `HTTP_retry_time` | 保留模板中的字段和默认值。当前代码会读取该值，但尚未用它控制重试 |

`config.json` 会保存原始密码、Token 及生成的哈希。请将它留在本地，避免使用真实凭据填写示例模板。

## 启动

在项目根目录执行对应命令。

Windows PowerShell

```powershell
.\.venv\Scripts\python.exe main.py
```

Linux

```bash
.venv/bin/python main.py
```

## 已知限制

- 首次取得新的 WebUI Credential 后，重试调用的返回值没有传回启动流程，脚本会在登录前退出。
- 如果两个哈希字段中的任意一个已经有值，当前启动检查也会失败。首次启动写回哈希后，再次启动可能遇到此问题。
- 当前入口尚未启用 Credential 定时刷新。轮询等待和登录重试等待使用代码中的固定值。
- QQ 登录可能需要额外的安全验证。

本项目为个人开发项目，与 NapCat 官方无关。