# Ops Capacity Check

读取数据存储容量 CSV，显示每个数据存储的使用率和剩余空间。使用率达到设定阈值时显示 `ALERT`。

## 使用

需要 Python 3.9 或更高版本。解压源码后，在项目目录运行：

```bash
python3 capacity_check.py sample_datastores.csv
python3 capacity_check.py sample_datastores.csv --threshold 90
```

输入文件使用 UTF-8 编码，包含 `datastore`（数据存储名）、`total_gib`（总容量）和 `used_gib`（已用容量）。示例 CSV 使用虚构数据。

默认阈值为 `80%`，恰好达到阈值也会告警。

| 退出码 | 含义 |
| --- | --- |
| `0` | 所有数据存储的使用率都低于阈值 |
| `1` | 至少有一个数据存储达到阈值 |
| `2` | 文件读取、CSV 数据或命令行参数有误 |
