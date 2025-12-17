# 📡 HTTP 设备数据主动请求示例 (Device Data Active Request Example)

本项目提供了一个 Python 脚本示例，用于通过 HTTP GET 请求主动从设备服务器获取实时/状态数据，例如门禁、电表等信息。

## 📋 文件结构

## 更新说明

- 已将本地更改提交并推送到远程仓库：https://github.com/MK-5545/GetIOCDate-main
- 最新提交：e2414b9（Update local changes），推送日期：2025-12-17

## 快速开始

- 克隆仓库：`git clone https://github.com/MK-5545/GetIOCDate-main.git`
- （可选）安装依赖：`pip install -r requirements.txt`
- 运行测试：`pytest tests/`

## 本次变更摘要

- 新增：`generate_scripts.py`（脚本生成工具）
- 新增：`设备单位.xlsx - 单位.csv`（设备单位数据导出）

## 备注

- 如需创建 Pull Request、签署提交或更新更多文档，请在 README 中添加相应说明或联系维护者。

## 脚本说明

- `energy_api_client.py`：
	- 作用：用于通过 HTTP GET 请求主动从设备服务器获取实时或状态数据（例如门禁、电表、传感器等）。
	- 功能要点：
		- 支持配置目标设备服务器地址、请求路径与查询参数。
		- 处理 HTTP 响应并解析 JSON/CSV 等常见格式。
		- 将采集到的数据按行或结构化记录输出到控制台或文件，便于后续处理与分析。
		- 可作为定时任务或脚本流水线的一部分运行。
	- 运行示例：
		- `python energy_api_client.py --config config.yaml`（示例，实际参数请参考脚本内部帮助）

- `generate_scripts.py`：
	- 作用：识别 `energy_api_client.py` 运行结果中的设备 id、传感器 id、测点名称等关键信息，并将识别出的内容转换为可执行脚本或配置片段，方便批量生成对设备的访问或数据处理脚本。
	- 功能要点：
		- 读取 `energy_api_client.py` 的输出（文件或标准输出），自动解析出设备标识和传感器标识。
		- 根据识别到的结构（例如设备id、传感器id、数据类型），生成模板化脚本（Shell、Python 或目标系统需要的命令）。
		- 支持将生成脚本写入指定目录，并按设备或传感器分组管理输出文件。
		- 提供简单的过滤与映射规则配置，便于用户自定义识别与生成逻辑。
	- 使用示例：
		- `python generate_scripts.py --input data_output/energy.log --out-dir script_file/`

以上两脚本组成了一个简单的采集与自动化脚本生成链路：先由 `energy_api_client.py` 抓取与格式化设备数据，再由 `generate_scripts.py` 从抓取结果中抽取关键信息并批量生成后续使用的脚本或配置。