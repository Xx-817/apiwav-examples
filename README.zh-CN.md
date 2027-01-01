# ApiWav 接入示例 · Python 和 Node.js

[English](README.md) · [接入指南](https://apiwav.com/zh-CN/docs/guide?step=code&utm_source=github) · [模型价格](https://apiwav.com/zh-CN/pricing?utm_source=github) · [模型库](https://apiwav.com/zh-CN/models?utm_source=github)

**我的密钥能用哪些模型？做一条 6 秒视频要多少钱？** 先用下面的免费命令查清楚，再决定是否生成。示例只使用标准库。

想直接在软件里用，可以看 [Cherry Studio 和 WorkBuddy 配置说明](https://apiwav.com/zh-CN/docs/guide?step=apps&utm_source=github)。[网页对话](https://apiwav.com/chat?utm_source=github)无需密钥，发送消息会消耗余额。

## 1. 免费查模型、查报价

安装 Python 3.10 以上或 Node.js 20 以上，任选一种即可。进入[控制台创建密钥](https://apiwav.com/console/keys?utm_source=github)，按需勾选文本、图像或视频。请保存只显示一次的完整密钥。付费前可先[设置消费限额](https://apiwav.com/console/risk?utm_source=github)。

```sh
git clone https://github.com/Xx-817/apiwav-examples.git
cd apiwav-examples
```

也可在 GitHub 点击 Code → Download ZIP，解压后在包含 `chat.py` 的目录打开终端。根据终端选择下面一段，按提示粘贴密钥并回车。输入时不会显示密钥，切勿写入网页前端、代码或截图。

**Windows PowerShell**

```powershell
$env:APIWAV_API_KEY = [Net.NetworkCredential]::new('', (Read-Host 'ApiWav API key' -AsSecureString)).Password
```

**Bash**

```bash
read -rs -p "ApiWav API key: " APIWAV_API_KEY
echo
export APIWAV_API_KEY
```

任选一列执行。以下命令不会下单或生成内容。

| 免费检查 | Python | Node.js |
| --- | --- | --- |
| 列出密钥可用的模型类型和 ID | `python chat.py --list` | `node chat.mjs --list` |
| GPT Image 2 正方形 1K 图片，1 张 | `python media.py image` | `node media.mjs image` |
| Seedance 2.6 横版 720p 视频，6 秒 | `python media.py video` | `node media.mjs video` |

在返回列表里找目标 ID。想发对话要有文本权限，只有图片权限的密钥无法发对话。报价同时显示美元和美分，例如 `amount_cents` 为 37 表示 0.37 美元。该数字只是单位示例，实际报价以接口返回为准。

## 2. 用一次流式对话检查客服承诺

花店周五收到破损照片，周日一定能补发吗？旧规则写「收到照片后 48 小时内补发」，新规则写「审核通过后两个工作日内处理」。让模型判断哪些承诺发生了变化。

先读[中英文提示词](prompts.json)和[官网 OpenClaw 知识库版本对比教程](https://apiwav.com/zh-CN/blog/daily-openclaw-knowledge-version-comparison?utm_source=github)。脚本只发送选中的虚构案例，不连接你的工作区或知识库。

**以下命令会扣费，选一条执行即可。** 每次发送一条消息，最多输出 512 个 Token。可以把模型换成 `--list` 返回的其他文本模型 ID。

```sh
python chat.py --send gpt-6.3-astra policy-zh
```

```sh
node chat.mjs --send gpt-6.3-astra policy-zh
```

验收时看回答是否区分了收到照片与审核通过、48 小时与两个工作日、处理与补发。仅凭新规则无法保证周日发货。流式回答结束后会显示输入和输出 Token 数、美元实扣。接口回执中的 `lumio.credits` 单位为美分，可能带小数。

## 3. 接受报价后再生成作品

**这一步会扣费。** 在上面的图片或视频报价命令末尾加上 `--generate N`，把 N 换成你愿意支付的整数美分数。脚本重新报价，金额不一致就停止。金额一致才会携带价格版本和唯一请求编号下单，再轮询进度。私有作品链接只在交互式终端显示。

每次重新执行付费命令都会创建新请求。断线后请先查看[使用日志](https://apiwav.com/console/usage?utm_source=github)或[任务日志](https://apiwav.com/console/tasks?utm_source=github)，不要直接重复提交。不要公开密钥或作品链接。结束后可在 PowerShell 执行 `Remove-Item Env:APIWAV_API_KEY`，在 Bash 执行 `unset APIWAV_API_KEY`。

[对话接口](https://apiwav.com/zh-CN/docs/chat?utm_source=github) · [图片接口](https://apiwav.com/zh-CN/docs/gpt-image-2?utm_source=github) · [视频接口](https://apiwav.com/zh-CN/docs/seedance-2.6?utm_source=github) · [常见错误](https://apiwav.com/zh-CN/docs/errors?utm_source=github)
