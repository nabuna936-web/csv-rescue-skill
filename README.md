# CSV 表格急救员 · CSV Rescue

清洗客户表、订单表时，手机号变科学计数、编号前导零丢失、去重后金额对不上，通常比脏数据本身更麻烦。这个 Skill 让每次清洗留下可检查的记录。

Traceable CSV cleanup with encoding diagnosis, row lineage, explicit formula protection and exact decimal checks.

**MIT 免费开放源码。欢迎 [关注作者 nabuna936-web](https://github.com/nabuna936-web)，也欢迎给本仓库 Star，帮助更多人找到它。关注完全自愿，使用无需关注或付款。**

需要把这个 Skill 接入自己的业务，或定制 Skill、报告和工作流？查看 [定制服务](SERVICES.md)，通过 [服务咨询表单](https://github.com/nabuna936-web/csv-rescue-skill/issues/new?template=service.yml) 联系作者。

![示例报告预览，数据全部为合成示例](docs/preview.svg)

[分步结果示意 GIF](docs/demo.gif) · [MP4 演示](docs/demo.mp4)

[下载 Skill](https://github.com/nabuna936-web/csv-rescue-skill/releases/latest) · [Skill 指令](SKILL.md) · [使用说明](#快速开始) · [隐私](PRIVACY.md)

## 能做什么

- UTF-8 与 GB18030 中文编码诊断，可手动指定分隔符。
- 按文本处理编号、手机号和日期，不自动猜业务类型。
- 逐行记录修改、删除及新旧记录号，原文件保持不变。
- 用 Decimal 做严格金额汇总，对歧义金额标记不完整。
- 公式样式字段与表头可显式保护，保护本身也留记录。

## 快速开始

需要 Python 3.11+，运行脚本仅使用标准库，无须 pip 安装。Windows 可以把下方的 python 改为 py -3.11，macOS/Linux 可用 python3。

下载 Releases 中的 ZIP，解压后进入项目目录，将 Skill 安装到本机 Codex。

~~~text
python scripts/install_skill.py
~~~

若已安装同名目录，脚本会停止，先比较本地改动再更新。支持 --skills-dir 指定其他技能目录。安装源目录名带 -main 也不影响安装后的 Skill 名称。

在 Codex 里直接说下面这句话。

~~~text
使用 $csv-rescue-skill，先检查这份 CSV，保留订单编号和手机号，按我的目标清理空白与重复，并解释金额变化。
~~~

也可以直接运行命令生成示例报告。

~~~text
python scripts/rescue.py examples/orders.csv --output outputs/demo --mode clean --trim --drop-empty --dedupe --excel-safe --sum-column 金额
~~~

打开新生成目录中的 index.html，可搜索结果，并用浏览器打印为 PDF。示例命令只用合成数据。再次运行时请更换输出目录，避免覆盖已有报告。

## 演示和测试

examples 目录包含合成输入，docs/demo 包含实际运行脚本生成的示例报告。下载报告后用浏览器打开 index.html，GitHub 文件页不会直接执行 HTML。

~~~text
python -m unittest discover -s tests -v
~~~

首版包含 5 项核心测试，覆盖具体边界，详见 tests。测试在本地执行，不代表已在所有平台或真实客户场景验证。

## 使用边界

处理带表头的 CSV，输入最大 32 MiB。不直接编辑 xlsx 或控制 Excel。CSV 的前导零在文件内保留，Excel 打开时仍可能推断类型，需按文本列导入。金额合计不会猜测千位分隔与币种。

报告和数据默认留在本地。不要把私人报告加入公开仓库。三个新 Skill 来自热门用途调研，目前没有热门排名或市场验证。[选题来源](references/research.md)列出调研日期和来源，代码与文档为本次原创。

## 定制与授权

MIT 许可允许免费和商业使用，见 [LICENSE](LICENSE)。开源版已提供上面列出的功能，其他需求需另行评估，提交咨询不产生订单。

- [关注作者](https://github.com/nabuna936-web)
- [定制 Skill / 业务流程适配](SERVICES.md)
- [报告问题](https://github.com/nabuna936-web/csv-rescue-skill/issues)

如果发现问题，优先提供合成输入和复现步骤，不要公开密钥、真实客户资料或完整私人日志。

