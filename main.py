"""
和风天气插件 - AstrBot插件
支持查询当日和次日天气
"""
import aiohttp
import json
from astrbot.api.event import filter, AstrMessageEvent
from astrbot.api.star import Context, Star
from astrbot.api import logger


class WeatherPlugin(Star):
    """和风天气查询插件"""

    def __init__(self, context: Context, config: dict):
        super().__init__(context)
        self.config = config
        self.apihost = config.get("apihost", "api.qweather.com")
        self.apikey = config.get("apikey", "")
        logger.info(f"和风天气插件初始化完成，API Host: {self.apihost}")

    async def _get_location_id(self, city_name: str) -> str:
        """通过城市名称获取Location ID"""
        url = f"https://{self.apihost}/v2/city/lookup"
        params = {
            "location": city_name,
            "key": self.apikey,
            "number": 1
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                    data = await resp.json()
                    if data.get("code") == "200" and data.get("location"):
                        return data["location"][0]["id"]
                    else:
                        logger.error(f"获取城市ID失败: {data}")
                        return None
        except Exception as e:
            logger.error(f"请求地理API失败: {e}")
            return None

    async def _get_weather(self, location_id: str, days: int = 3) -> dict:
        """获取天气预报数据"""
        url = f"https://{self.apihost}/v7/weather/{days}d"
        params = {
            "location": location_id,
            "key": self.apikey
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                    data = await resp.json()
                    return data
        except Exception as e:
            logger.error(f"请求天气API失败: {e}")
            return None

    def _format_weather(self, weather_data: dict, day_type: str = "today") -> str:
        """格式化天气信息"""
        if not weather_data or weather_data.get("code") != "200":
            return "获取天气信息失败，请稍后重试"

        daily = weather_data.get("daily", [])
        if not daily:
            return "暂无天气数据"

        # 选择当日或次日天气
        index = 0 if day_type == "today" else 1
        if index >= len(daily):
            index = len(daily) - 1

        day_weather = daily[index]
        location = weather_data.get("location", [{}])[0] if weather_data.get("location") else {}

        # 格式化日期
        fx_date = day_weather.get("fxDate", "")
        if day_type == "today":
            date_str = "今日"
        elif day_type == "tomorrow":
            date_str = "明日"
        else:
            date_str = fx_date

        # 构建天气信息
        city_name = location.get("name", "未知")
        temp_max = day_weather.get("tempMax", "--")
        temp_min = day_weather.get("tempMin", "--")
        text_day = day_weather.get("textDay", "--")
        text_night = day_weather.get("textNight", "--")
        wind_dir = day_weather.get("windDirDay", "")
        wind_scale = day_weather.get("windScaleDay", "")
        humidity = day_weather.get("humidity", "--")
        uv_index = day_weather.get("uvIndex", "--")
        precip = day_weather.get("precip", "0")

        # 构建输出消息
        result = []
        result.append(f"📍 {city_name} {date_str}天气预报")
        result.append("─" * 20)
        result.append(f"🌡️ 温度: {temp_min}°C ~ {temp_max}°C")
        result.append(f"☀️ 天气: {text_day}")
        if text_night and text_night != text_day:
            result.append(f"🌙 夜间: {text_night}")
        result.append(f"💨 风力: {wind_dir}{wind_scale}级")
        result.append(f"💧 湿度: {humidity}%")
        result.append(f"🌧️ 降水量: {precip}mm")
        result.append(f"☂️ 紫外线指数: {uv_index}")
        result.append("─" * 20)

        return "\n".join(result)

    @filter.command("天气")
    async def query_weather(self, event: AstrMessageEvent, city: str = ""):
        """查询指定城市的当日天气
        用法: 天气 <城市名>
        例如: 天气 北京
        """
        if not city:
            yield event.plain_result("请输入要查询的城市名称，例如: 天气 北京")
            return

        if not self.apikey:
            yield event.plain_result("⚠️ 插件配置错误: 请先配置和风天气API Key")
            return

        # 先获取城市ID
        location_id = await self._get_location_id(city)
        if not location_id:
            yield event.plain_result(f"❌ 未找到城市 '{city}'，请检查城市名称是否正确")
            return

        # 获取3天预报（包含今日和明日）
        weather_data = await self._get_weather(location_id, 3)
        if not weather_data:
            yield event.plain_result("❌ 获取天气信息失败，请稍后重试")
            return

        # 格式化并返回当日天气
        result = self._format_weather(weather_data, "today")
        yield event.plain_result(result)

    @filter.command("今日天气")
    async def query_today_weather(self, event: AstrMessageEvent, city: str = ""):
        """查询指定城市的今日天气
        用法: 今日天气 <城市名>
        例如: 今日天气 上海
        """
        if not city:
            yield event.plain_result("请输入要查询的城市名称，例如: 今日天气 上海")
            return

        if not self.apikey:
            yield event.plain_result("⚠️ 插件配置错误: 请先配置和风天气API Key")
            return

        location_id = await self._get_location_id(city)
        if not location_id:
            yield event.plain_result(f"❌ 未找到城市 '{city}'，请检查城市名称是否正确")
            return

        weather_data = await self._get_weather(location_id, 3)
        if not weather_data:
            yield event.plain_result("❌ 获取天气信息失败，请稍后重试")
            return

        result = self._format_weather(weather_data, "today")
        yield event.plain_result(result)

    @filter.command("明日天气")
    async def query_tomorrow_weather(self, event: AstrMessageEvent, city: str = ""):
        """查询指定城市的明日天气
        用法: 明日天气 <城市名>
        例如: 明日天气 广州
        """
        if not city:
            yield event.plain_result("请输入要查询的城市名称，例如: 明日天气 广州")
            return

        if not self.apikey:
            yield event.plain_result("⚠️ 插件配置错误: 请先配置和风天气API Key")
            return

        location_id = await self._get_location_id(city)
        if not location_id:
            yield event.plain_result(f"❌ 未找到城市 '{city}'，请检查城市名称是否正确")
            return

        weather_data = await self._get_weather(location_id, 3)
        if not weather_data:
            yield event.plain_result("❌ 获取天气信息失败，请稍后重试")
            return

        result = self._format_weather(weather_data, "tomorrow")
        yield event.plain_result(result)

    @filter.command("天气预报")
    async def query_weather_forecast(self, event: AstrMessageEvent, city: str = ""):
        """查询指定城市的天气预报（当日）
        用法: 天气预报 <城市名>
        例如: 天气预报 深圳
        """
        if not city:
            yield event.plain_result("请输入要查询的城市名称，例如: 天气预报 深圳")
            return

        if not self.apikey:
            yield event.plain_result("⚠️ 插件配置错误: 请先配置和风天气API Key")
            return

        location_id = await self._get_location_id(city)
        if not location_id:
            yield event.plain_result(f"❌ 未找到城市 '{city}'，请检查城市名称是否正确")
            return

        weather_data = await self._get_weather(location_id, 3)
        if not weather_data:
            yield event.plain_result("❌ 获取天气信息失败，请稍后重试")
            return

        result = self._format_weather(weather_data, "today")
        yield event.plain_result(result)

    async def terminate(self):
        """插件被卸载/停用时调用"""
        logger.info("和风天气插件已卸载")
