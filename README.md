# AI 求职情报 Agent

每天北京时间 08:17，GitHub Actions 运行 Python，读取 BOSS 直聘上海公开招聘页面，结合技能地图筛选三个实习机会，通过大模型分析，最后用 QQ 邮箱发送 HTML 日报。也可以手动运行。

[查看运行记录](https://github.com/ArcherWang1214/AI-agent/actions/workflows/daily.yml) · [上海首页](https://www.zhipin.com/shanghai/?seoRefer=index) · [深度学习实习专题](https://www.zhipin.com/zhaopin/e622345daa639a791HV429W9FA~~/)

## 演示

1. Windows 本机已配置时，双击 **preview.cmd** 预览，或双击 **send.cmd** 真正发送一封邮件并打开日报。用命令行可运行 `python agent.py --send --open`。
2. 展示五步日志、岗位链接、匹配依据和今日练习。报告生成于 `reports/daily.html`，邮件预览为 `reports/daily.eml`。
3. 在 QQ 邮箱搜索「AI 求职情报日报」。在 Actions 中选择 Shanghai AI jobs 和 Run workflow。手动运行默认预览，勾选 Send one QQ email after analysis 才会发送。定时任务自动发送，GitHub 队列可能造成延迟。

## 数据与判断

- `source.py` 仅访问公开页。先限上海实习，再按算法和大模型、AI 产品及运营、数据方向排序，按职位 ID 与公司岗位去重，取三条。不会绕过登录和验证码。页面无法访问或合适岗位不足时，以标明日期的上海深度学习实习专题公开快照补足三条，快照仅供学习，投递前需回原页核对。
- `skills.py` 从指定的 DOCX 本地提取预设能力标签，分开记录经历、目标、学习中和待核实事项。行业背景与技能词只说明材料里提及过，要人工核实掌握程度。
- `analysis_model.py` 在本地使用已登录的 Codex CLI，在云端通过本机回环地址调用 Ollama 的 Qwen2.5 1.5B。模型只接收脱敏技能标签和岗位摘要。限定 JSON 输出并检查分数与分析文本。失败时中止，不用假分数代替。两种模型的判断可能不同。
- `report.py` 将 80 分及以上的实时岗位标为优先了解。分数为模型建议，不能用作录取概率。首次收录只计算当前环境上次成功发信历史中未出现的实时岗位。云端缓存和本机历史独立，清除缓存后会重新计数。没有新增时仍发送当日对照。
- `agent.py` 使用 SSL 连接 QQ SMTP 的 465 端口，发件人与收件人为同一邮箱。服务器接受后更新历史。最终送达以收件箱为准。

## 在新电脑上配置

本地需要 Python 3.12 或以上、Codex CLI 和 Windows。先完成 Codex 登录。默认从桌面 RESUME 目录的「简历 第四版.docx」提取词条。其他文件可用 `python skills.py "路径.docx"`，如默认文件仍在，需同步修改 agent.py 中的默认文件选择。运行 `python -m unittest -v` 执行离线测试。

双击 **configure_mail.cmd**，输入 QQ 邮箱和 SMTP 授权码。验证完成后使用 Windows DPAPI 加密保存，本机凭据仅限当前用户。更换授权码时同时更新下列云端配置。

## GitHub Actions

仓库 Settings → Secrets and variables → Actions 中配置三个 Repository secrets。

| 名称 | 内容 |
| --- | --- |
| QQ_EMAIL | 收发共用的 QQ 邮箱账号 |
| QQ_SMTP_CODE | 邮箱生成的 SMTP 授权码 |
| PROFILE_JSON | 核对后的 .private/skills.json 的 JSON 文本 |

云端不依赖个人电脑开机。通过工作流文件中的 cron 修改计划，当前为 UTC 00:17。云端更新技能地图需重新设置 PROFILE_JSON。请勿在仓库中提交简历、邮箱、授权码、运行报告和个人地图。请勿把整个本机目录打包上传。公开演示只展示运行摘要，隐藏邮箱账号、其他邮件及设置页。
