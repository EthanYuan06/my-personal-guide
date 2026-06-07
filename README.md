# Weather Agent 示例

本示例演示如何：

- 定义一个天气查询工具 `get_three_day_weather`（使用高德地图天气接口），
- 定义一个简单的 Agent，使用模型 `deepseek-v4-flash` 并添加工具“天气查询”，
- 使用模型触发工具调用并打印结果。

准备工作：

1. 在系统环境中设置以下变量：
   - `AMAP_KEY`：高德地图 Web 服务 API Key
   - `DEEPSEEK_API_KEY`：Deepseek API Key
   可将它们写入 `.env` 文件，或者按系统方式设置环境变量。

2. （可选）修改 `DEMO_ADCODE` 环境变量以改变示例查询的城市行政区编码，默认 `110000`（北京）。

运行示例：

在 PowerShell 中：

```powershell
python .\agent_weather.py
```

文件说明：

- `agent_weather.py`：工具和 Agent 实现，包含 `get_three_day_weather` 和 `run_agent`。
- `hello.py`：示例调用 deepseek-v4-flash 的简单示例（保留现有文件）。

