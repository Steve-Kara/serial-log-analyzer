# serial-log-analyzer

[![Test](https://github.com/Steve-Kara/serial-log-analyzer/actions/workflows/test.yml/badge.svg)](https://github.com/Steve-Kara/serial-log-analyzer/actions/workflows/test.yml)
[![Python](https://img.shields.io/badge/python-3.9%2B-blue)](https://github.com/Steve-Kara/serial-log-analyzer)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

> 串口日志分析器 —— 把 STM32 串口日志变成一张能读的汇总表。
> A tiny CLI that turns messy serial logs into a readable summary.

## 它解决什么问题

调试 STM32 时串口会刷出成百上千行日志。想知道「总共多少条 ERROR」「卡了多久」「哪条报错出现最多」，
靠肉眼翻是不现实的。这个工具读一个日志文件，直接给出汇总。

## 特性

- 解析 `[时:分:秒.毫秒] 级别 标签 消息` 格式的日志行
- 按级别统计（TRACE / DEBUG / INFO / WARN / ERROR / FATAL）
- 计算时间跨度、报错最多的消息
- 容忍脏数据：无法解析的行会单独计数，不会让程序崩掉

## 安装

```bash
pip install -e ".[dev]"
```

## 用法

```bash
sla examples/sample.log
```

或者不带参数从标准输入读：

```bash
type log.txt | sla -
```

只想看某类日志时用 `--grep`（正则，大小写不敏感）：

```bash
sla examples/sample.log --grep i2c
```

用 `--format` 选择报告格式。默认的 `text` 适合在终端查看，`csv` 方便用表格软件对比，`md` 可以直接粘贴到 Markdown 报告中。
三种格式都可以配合 `--grep` 使用。

## 示例输出

### 文本（默认）

`sla examples/sample.log` 和 `sla examples/sample.log --format text` 的输出相同。

```text
串口日志汇总  examples/sample.log
--------------------------------
总行数      9
已解析      8
无法解析    1
时间跨度    00:00:01.234 → 00:00:03.900  (2.666s)
--------------------------------
级别分布
  DEBUG  2
  INFO   3
  WARN   1
  ERROR  2
--------------------------------
出现最多的 ERROR
  timeout after 3 retries   ×2
```

### CSV

`sla examples/sample.log --grep i2c --format csv` 每行输出一个统计项，时间跨度以秒为单位。

```csv
"类别","项目","值"
"日志","来源","examples/sample.log"
"日志","筛选","i2c"
"汇总","总行数","3"
"汇总","已解析","3"
"汇总","无法解析","0"
"时间","开始","00:00:02.100"
"时间","结束","00:00:03.500"
"时间","跨度（秒）","1.400"
"级别","WARN","1"
"级别","ERROR","2"
"高频错误","timeout after 3 retries","2"
```

文件路径、筛选条件和错误消息如果以 `=`、`+`、`-` 或 `@` 开头，CSV 会在前面加一个单引号，以免表格软件把它们当作公式。

### Markdown

`sla examples/sample.log --grep i2c --format md` 输出同一组统计项。

```markdown
## 串口日志汇总

| 类别 | 项目 | 值 |
| --- | --- | --- |
| 日志 | 来源 | examples/sample.log |
| 日志 | 筛选 | i2c |
| 汇总 | 总行数 | 3 |
| 汇总 | 已解析 | 3 |
| 汇总 | 无法解析 | 0 |
| 时间 | 开始 | 00:00:02.100 |
| 时间 | 结束 | 00:00:03.500 |
| 时间 | 跨度（秒） | 1.400 |
| 级别 | WARN | 1 |
| 级别 | ERROR | 2 |
| 高频错误 | timeout after 3 retries | 2 |
```

## 日志格式

```text
[00:00:01.234] INFO  boot: firmware v1.2.3
[00:00:02.900] ERROR i2c: timeout after 3 retries
```

## 开发

```bash
pytest            # 跑测试
```

## 路线图

- [ ] 支持自定义时间戳格式（有些固件用 `tick` 而不是时钟）
- [x] 导出 CSV / Markdown 报告
- [x] `--grep` 过滤关键字
- [ ] 自动识别常见的 FreeRTOS / HAL 错误码
- [ ] 过滤「与主程序无关」的报错，不计入统计

## 许可

[MIT](LICENSE) © 2026 Steve-Kara
