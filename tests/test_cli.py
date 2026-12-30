"""命令行报告的输出格式。"""

import csv
import io
import sys

import pytest

from serial_log_analyzer.cli import main


def run_cli(monkeypatch, capsys, log, *args):
    monkeypatch.setattr(sys, "stdin", io.StringIO(log))
    assert main(list(args)) == 0
    captured = capsys.readouterr()
    assert not captured.err
    return captured.out


@pytest.mark.parametrize("args", [[], ["--format", "text"]])
def test_text_keeps_original_output(monkeypatch, capsys, args):
    log = "[00:00:01] INFO boot\n[00:00:03] ERROR i2c: 超时\n"
    out = run_cli(monkeypatch, capsys, log, "--grep", "i2c", *args)
    assert out == """串口日志汇总  标准输入   [筛选: i2c]
--------------------------------
总行数      1
已解析      1
无法解析    0
时间跨度    00:00:03 → 00:00:03  (0.000s)
--------------------------------
级别分布
  ERROR  1
--------------------------------
出现最多的 ERROR
  超时   ×1
"""


def test_csv_one_row_per_metric(monkeypatch, capsys, tmp_path):
    path = tmp_path / "串口,1.log"
    path.write_text(
        '[00:00:01] ERROR i2c: 超时, "重试"\n'
        "I2C 无法解析\n"
        "[00:00:02] INFO boot\n"
        '[00:00:02.5] FATAL i2c: 超时, "重试"\n',
        encoding="utf-8",
    )
    out = run_cli(monkeypatch, capsys, "", str(path), "--format", "csv", "--grep", "i2c")
    assert list(csv.reader(io.StringIO(out))) == [
        ["类别", "项目", "值"],
        ["日志", "来源", str(path)],
        ["日志", "筛选", "i2c"],
        ["汇总", "总行数", "3"],
        ["汇总", "已解析", "2"],
        ["汇总", "无法解析", "1"],
        ["时间", "开始", "00:00:01"],
        ["时间", "结束", "00:00:02.5"],
        ["时间", "跨度（秒）", "1.500"],
        ["级别", "ERROR", "1"],
        ["级别", "FATAL", "1"],
        ["高频错误", '超时, "重试"', "2"],
    ]


def test_csv_treats_formula_like_messages_as_text(monkeypatch, capsys):
    out = run_cli(monkeypatch, capsys, "[00:00:00] ERROR =1+2", "--format", "csv")
    assert list(csv.reader(io.StringIO(out)))[-1] == ["高频错误", "'=1+2", "1"]


def test_csv_preserves_carriage_return_in_filter(monkeypatch, capsys):
    pattern = "i2c\r|boot"
    out = run_cli(monkeypatch, capsys, "boot", "--grep", pattern, "--format", "csv")
    rows = list(csv.reader(io.StringIO(out, newline="")))
    assert ["日志", "筛选", pattern] in rows


def test_markdown_escapes_filter_and_error(monkeypatch, capsys):
    log = "[00:00:00] ERROR a|b <cmd> *重试*\n"
    out = run_cli(monkeypatch, capsys, log, "--grep", "a|b", "--format", "md")
    assert out.startswith("## 串口日志汇总\n\n| 类别 | 项目 | 值 |\n| --- | --- | --- |\n")
    assert r"| 日志 | 筛选 | a\|b |" in out
    assert "| 时间 | 跨度（秒） | 0.000 |" in out
    assert "| 级别 | ERROR | 1 |" in out
    assert r"| 高频错误 | a\|b &lt;cmd&gt; \*重试\* | 1 |" in out


@pytest.mark.parametrize("fmt", ["csv", "md"])
def test_no_matches_omits_time_and_error_rows(monkeypatch, capsys, fmt):
    out = run_cli(monkeypatch, capsys, "boot", "--format", fmt, "--grep", "i2c")
    assert "总行数" in out and "0" in out
    assert "时间" not in out and "高频错误" not in out
    assert "None" not in out
