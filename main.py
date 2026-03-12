"""
和风天气插件 - AstrBot插件
支持查询当日和次日天气
"""
import aiohttp
from astrbot.api.event import filter, AstrMessageEvent
from astrbot.api.star import Context, Star
from astrbot.api import logger


# 中国主要城市ID映射表（内置缓存，加速常见城市查询）
CITY_ID_MAP = {
    "北京": "101010100",
    "Beijing": "101010100",
    "上海": "101020100",
    "Shanghai": "101020100",
    "天津": "101030100",
    "Tianjin": "101030100",
    "重庆": "101040100",
    "Chongqing": "101040100",
    "哈尔滨": "101050101",
    "Harbin": "101050101",
    "长春": "101060101",
    "Changchun": "101060101",
    "沈阳": "101070101",
    "Shenyang": "101070101",
    "大连": "101070201",
    "Dalian": "101070201",
    "呼和浩特": "101080101",
    "Hohhot": "101080101",
    "石家庄": "101090101",
    "Shijiazhuang": "101090101",
    "唐山": "101090201",
    "Tangshan": "101090201",
    "保定": "101090601",
    "Baoding": "101090601",
    "太原": "101100101",
    "Taiyuan": "101100101",
    "西安": "101050311",
    "Xi'an": "101050311",
    "济南": "101120101",
    "Jinan": "101120101",
    "青岛": "101120201",
    "Qingdao": "101120201",
    "烟台": "101120601",
    "Yantai": "101120601",
    "郑州": "101180101",
    "Zhengzhou": "101180101",
    "武汉": "101200101",
    "Wuhan": "101200101",
    "长沙": "101250101",
    "Changsha": "101250101",
    "广州": "101280101",
    "Guangzhou": "101280101",
    "深圳": "101280601",
    "Shenzhen": "101280601",
    "珠海": "101280701",
    "Zhuhai": "101280701",
    "东莞": "101281601",
    "Dongguan": "101281601",
    "南宁": "101300101",
    "Nanning": "101300101",
    "海口": "101310101",
    "Haikou": "101310101",
    "成都": "101270101",
    "Chengdu": "101270101",
    "贵阳": "101260101",
    "Guiyang": "101260101",
    "昆明": "101290101",
    "Kunming": "101290101",
    "拉萨": "101140101",
    "Lhasa": "101140101",
    "兰州": "101160101",
    "Lanzhou": "101160101",
    "西宁": "101150101",
    "Xining": "101150101",
    "银川": "101170101",
    "Yinchuan": "101170101",
    "乌鲁木齐": "101130101",
    "Urumqi": "101130101",
    "杭州": "101210101",
    "Hangzhou": "101210101",
    "宁波": "101210401",
    "Ningbo": "101210401",
    "温州": "101210501",
    "Wenzhou": "101210501",
    "嘉兴": "101210601",
    "Jiaxing": "101210601",
    "湖州": "101210701",
    "Huzhou": "101210701",
    "绍兴": "101210801",
    "Shaoxing": "101210801",
    "金华": "101210901",
    "Jinhua": "101210901",
    "衢州": "101211001",
    "舟山": "101211101",
    "台州": "101211201",
    "丽水": "101211301",
    "南京": "101190101",
    "Nanjing": "101190101",
    "无锡": "101190201",
    "Wuxi": "101190201",
    "徐州": "101190801",
    "常州": "101191101",
    "苏州": "101190401",
    "Suzhou": "101190401",
    "南通": "101190701",
    "连云港": "101191001",
    "淮安": "101190901",
    "盐城": "101190501",
    "扬州": "101190601",
    "镇江": "101190301",
    "泰州": "101191201",
    "宿迁": "101191301",
    "合肥": "101220101",
    "Hefei": "101220101",
    "芜湖": "101220201",
    "蚌埠": "101220301",
    "淮南": "101220401",
    "马鞍山": "101220501",
    "淮北": "101220601",
    "铜陵": "101220701",
    "安庆": "101220801",
    "黄山": "101220901",
    "滁州": "101221001",
    "阜阳": "101221101",
    "宿州": "101221201",
    "六安": "101221301",
    "亳州": "101221401",
    "池州": "101221501",
    "宣城": "101221601",
    "福州": "101230101",
    "Fuzhou": "101230101",
    "厦门": "101230201",
    "Xiamen": "101230201",
    "莆田": "101230301",
    "三明": "101230401",
    "泉州": "101230501",
    "漳州": "101230601",
    "南平": "101230701",
    "龙岩": "101230801",
    "宁德": "101230901",
    "南昌": "101240101",
    "Nanchang": "101240101",
    "景德镇": "101240201",
    "萍乡": "101240301",
    "九江": "101240401",
    "新余": "101240501",
    "鹰潭": "101240601",
    "赣州": "101240701",
    "吉安": "101240801",
    "宜春": "101240901",
    "抚州": "101241001",
    "上饶": "101241101",
    "台北": "101340101",
    "Taipei": "101340101",
    "高雄": "101340201",
    "香港": "101320101",
    "Hong Kong": "101320101",
    "澳门": "101330101",
    "Macau": "101330101",
}


class WeatherPlugin(Star):
    """和风天气查询插件"""

    def __init__(self, context: Context, config: dict):
        super().__init__(context)
        self.config = config
        self.apihost = config.get("apihost", "api.qweather.com")
        self.apikey = config.get("apikey", "")
        logger.info(f"和风天气插件初始化完成，API Host: {self.apihost}")
        logger.info(f"已内置 {len(CITY_ID_MAP)} 个主要城市映射")

    async def _get_location_id_via_api(self, city_name: str) -> tuple:
        """通过和风天气Geo API获取城市ID和名称
        返回: (location_id, city_name) 或 (None, None)
        """
        url = f"https://{self.apihost}/v2/city/lookup"
        params = {
            "location": city_name,
            "key": self.apikey,
            "number": 1  # 只取第一个结果
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                    data = await resp.json()
                    if data.get("code") == "200" and data.get("location"):
                        location = data["location"][0]
                        return location["id"], location.get("name", city_name)
                    else:
                        logger.error(f"获取城市ID失败: {data}")
                        return None, None
        except Exception as e:
            logger.error(f"请求地理API失败: {e}")
            return None, None

    def _get_location_id_from_cache(self, city_name: str) -> str:
        """从内置缓存获取城市ID"""
        # 直接查找
        if city_name in CITY_ID_MAP:
            return CITY_ID_MAP[city_name]

        # 去掉"市"后缀
        if city_name.endswith("市"):
            city_without_suffix = city_name[:-1]
            if city_without_suffix in CITY_ID_MAP:
                return CITY_ID_MAP[city_without_suffix]

        # 加上"市"后缀
        city_with_suffix = city_name + "市"
        if city_with_suffix in CITY_ID_MAP:
            return CITY_ID_MAP[city_with_suffix]

        # 英文首字母大写
        city_capitalized = city_name.capitalize()
        if city_capitalized in CITY_ID_MAP:
            return CITY_ID_MAP[city_capitalized]

        # 全小写
        city_lower = city_name.lower()
        for key, value in CITY_ID_MAP.items():
            if key.lower() == city_lower:
                return value

        return None

    async def _get_location_id(self, city_name: str) -> tuple:
        """获取城市ID和标准名称
        优先从缓存获取，失败则调用API
        返回: (location_id, city_name) 或 (None, None)
        """
        # 1. 先从内置缓存快速获取
        cached_id = self._get_location_id_from_cache(city_name)
        if cached_id:
            logger.info(f"从缓存获取城市ID: {city_name} -> {cached_id}")
            return cached_id, city_name

        # 2. 缓存未命中，调用Geo API获取
        logger.info(f"缓存未命中，通过Geo API查询: {city_name}")
        location_id, std_name = await self._get_location_id_via_api(city_name)
        if location_id:
            logger.info(f"Geo API返回: {city_name} -> {location_id} ({std_name})")
            return location_id, std_name

        return None, None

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

    def _format_weather(self, weather_data: dict, city_name: str, day_type: str = "today") -> str:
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

        # 格式化日期
        fx_date = day_weather.get("fxDate", "")
        if day_type == "today":
            date_str = "今日"
        elif day_type == "tomorrow":
            date_str = "明日"
        else:
            date_str = fx_date

        # 构建天气信息
        temp_max = day_weather.get("tempMax", "--")
        temp_min = day_weather.get("tempMin", "--")
        text_day = day_weather.get("textDay", "--")
        text_night = day_weather.get("textNight", "--")
        wind_dir = day_weather.get("windDirDay", "")
        wind_scale = day_weather.get("windScaleDay", "")
        humidity = day_weather.get("humidity", "--")
        uv_index = day_weather.get("uvIndex", "--")
        precip = day_weather.get("precip", "0")

        # 使用传入的城市名或从API获取
        display_city = city_name

        # 构建输出消息
        result = []
        result.append(f"📍 {display_city} {date_str}天气预报")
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

        # 获取城市ID
        location_id, std_city_name = await self._get_location_id(city)
        if not location_id:
            yield event.plain_result(f"❌ 未找到城市 '{city}'，请检查城市名称是否正确\n支持的查询方式：城市名（如北京、上海）、区县名（如海淀、浦东）")
            return

        # 获取3天预报（包含今日和明日）
        weather_data = await self._get_weather(location_id, 3)
        if not weather_data:
            yield event.plain_result("❌ 获取天气信息失败，请稍后重试")
            return

        # 格式化并返回当日天气
        result = self._format_weather(weather_data, std_city_name, "today")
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

        location_id, std_city_name = await self._get_location_id(city)
        if not location_id:
            yield event.plain_result(f"❌ 未找到城市 '{city}'，请检查城市名称是否正确")
            return

        weather_data = await self._get_weather(location_id, 3)
        if not weather_data:
            yield event.plain_result("❌ 获取天气信息失败，请稍后重试")
            return

        result = self._format_weather(weather_data, std_city_name, "today")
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

        location_id, std_city_name = await self._get_location_id(city)
        if not location_id:
            yield event.plain_result(f"❌ 未找到城市 '{city}'，请检查城市名称是否正确")
            return

        weather_data = await self._get_weather(location_id, 3)
        if not weather_data:
            yield event.plain_result("❌ 获取天气信息失败，请稍后重试")
            return

        result = self._format_weather(weather_data, std_city_name, "tomorrow")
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

        location_id, std_city_name = await self._get_location_id(city)
        if not location_id:
            yield event.plain_result(f"❌ 未找到城市 '{city}'，请检查城市名称是否正确")
            return

        weather_data = await self._get_weather(location_id, 3)
        if not weather_data:
            yield event.plain_result("❌ 获取天气信息失败，请稍后重试")
            return

        result = self._format_weather(weather_data, std_city_name, "today")
        yield event.plain_result(result)

    async def terminate(self):
        """插件被卸载/停用时调用"""
        logger.info("和风天气插件已卸载")
