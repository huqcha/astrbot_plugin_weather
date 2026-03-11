---
AIGC:
    ContentProducer: Minimax Agent AI
    ContentPropagator: Minimax Agent AI
    Label: AIGC
    ProduceID: "00000000000000000000000000000000"
    PropagateID: "00000000000000000000000000000000"
    ReservedCode1: 3045022009a190a729ea29c5a8363071df192f4f83b90308b7bf037706a074db1916082f022100d7f1ba509c25fa5ddbc0a0733de04079d3411c0080ce07d3e5d44bc1337f91d7
    ReservedCode2: 3045022100e7f867e37e956ab0cbb5c1842de46cf4e5133fa74847c818accb2366ae547bce022046a8f895d648872b2a7f2d6ad6f9996dcabd4d33b6d966ec182a8c341f096a31
---

# 和风天气插件 (AstrBot Plugin)

基于和风天气API v7的天气预报插件，支持查询当日和次日天气。

## 功能特性

- **今日天气查询**: 查询指定城市当日的天气预报
- **明日天气查询**: 查询指定城市次日的天气预报
- **多命令支持**: 支持 `天气`、`今日天气`、`明日天气`、`天气预报` 等命令
- **详细天气信息**: 显示温度、天气状况、风力、湿度、降水量、紫外线指数等

## 支持的命令

| 命令 | 用法示例 | 说明 |
|------|----------|------|
| 天气 | `天气 北京` | 查询北京当日天气 |
| 今日天气 | `今日天气 上海` | 查询上海当日天气 |
| 明日天气 | `明日天气 广州` | 查询广州次日天气 |
| 天气预报 | `天气预报 深圳` | 查询深圳当日天气 |

## 安装方法

### 方法一：通过AstrBot管理面板安装

1. 将插件文件夹 `astrbot_plugin_weather` 复制到 AstrBot 的 `data/plugins/` 目录下
2. 在 AstrBot WebUI 的「插件管理」页面找到该插件
3. 点击「重载插件」

### 方法二：通过Git仓库安装

在插件管理页面选择「从Git仓库安装」，输入仓库地址：
```
https://github.com/example/astrbot_plugin_weather
```

## 配置说明

首次使用需要在插件配置中填写以下信息：

| 配置项 | 说明 | 示例值 |
|--------|------|--------|
| apihost | 和风天气API域名 | `api.qweather.com` |
| apikey | 和风天气API Key | 在[和风天气控制台](https://console.qweather.com)获取 |

### 获取API Key

1. 访问[和风天气控制台](https://console.qweather.com)
2. 注册/登录账号
3. 创建项目并获取API Key
4. 将API Key填入插件配置

## 插件结构

```
astrbot_plugin_weather/
├── main.py              # 插件主代码
├── metadata.yaml        # 插件元数据
├── _conf_schema.json    # 配置文件Schema
├── requirements.txt     # Python依赖
└── README.md           # 使用说明
```

## 依赖

- Python 3.8+
- aiohttp >= 3.8.0

## 示例输出

```
📍 北京 今日天气预报
────────────────────
🌡️ 温度: 5°C ~ 15°C
☀️ 天气: 多云
🌙 夜间: 晴
💨 风力: 东北风1-2级
💧 湿度: 65%
🌧️ 降水量: 0.0mm
☂️ 紫外线指数: 3
────────────────────
```

## 注意事项

1. 请确保已正确配置 `apihost` 和 `apikey`
2. 和风天气API有请求频率限制，请合理使用
3. 部分城市可能需要使用标准城市名称（如"北京"而非"北京市"）

## 更新日志

### v1.0.0
- 初始版本
- 支持当日和次日天气查询
- 支持多平台（QQ、Telegram等）
