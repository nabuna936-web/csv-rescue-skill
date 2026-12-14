---
name: csv-rescue-skill
description: 诊断并清洗 CSV 的编码、外层空白、空行、重复行和公式样式单元格，输出原文件哈希、逐行改动与金额校验；适用于可追溯表格整理，不用于直接控制 Excel 或擅自推断日期和编号类型。
---

# CSV 表格急救员

随 Skill 的标准库脚本按文本保留 CSV 字段，先诊断，再按已确认的清洗目标操作。它不处理 xlsx，不读写正在运行的 Excel。

## 先检查

从本文件目录定位脚本，使用 Python 3.11+。

~~~text
python scripts/rescue.py input.csv --output new-inspection
~~~

默认 inspect 不生成 cleaned.csv。读取 report.json，确认编码、分隔符、列数、重复表头和异常记录。自动编码仅依次尝试 UTF-8 BOM/UTF-8 与 GB18030，是启发式，出现可疑中文或列结构时显式提供 --encoding 或 --delimiter，不能用替换字符掩盖解码失败。

输入上限 32 MiB。超出时与用户讨论分批或数据库处理。输出目录需要是新路径，脚本不覆盖原文件。

## 根据目标清洗

~~~text
python scripts/rescue.py input.csv --output new-cleaned --mode clean --trim --drop-empty --dedupe --excel-safe --sum-column 金额
~~~

按用户目标选择选项，不能默认把上面所有选项都套用到业务数据。

- --trim 只清除数据字段的外层空白，不删字段内部的空格。
- --drop-empty 删除全空行。
- --dedupe 按清洗后的整行精确相等去重，不按姓名、手机号或“看起来相似”合并。
- --excel-safe 对公式样式字段和表头加单引号前缀，这是实际数据变化，journal 会记录。普通负数金额保持数字字符串。
- --sum-column 可重复指定，按严格十进制与 Decimal 汇总，遇到千位逗号、科学计数或其他歧义会列为不可解析，不作为完整合计。

日期、长编号、手机号、前导零、币种、单位不自动转换。CSV 内的前导零会保留，但 Excel 直接打开 CSV 仍可能自动推断类型。需要在 Excel 中保持显示时，提示用文本列方式导入，不能声称 CSV 能控制 Excel 的自动类型推断。

## 核对交付

输出包括 cleaned.csv、changes.jsonl、report.json、index.html。journal 保留修改前后与删除记录，lineage 对应 CSV 逻辑记录号，非多行引号内容的物理行号。

比对前后行数、重复数、删除原因与金额。去重可能合理改变总金额，报告需要说明原因。不可解析金额存在时，valid_number_sum 仅是部分合计，complete=false。不要给出“已完全对账”的结论。

原文件不变，恢复可以重新使用原文件。改动日志包含原始值，视为私人数据，不上传 GitHub。演示只使用 examples 下的合成 CSV。

测试命令为 python -m unittest discover -s tests -v。

