import random
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage, SystemMessage
from langchain_core.output_parsers import StrOutputParser
import os
import requests
import time
from dotenv import load_dotenv

from langchain.agents import create_agent

from config import DASHSCOPE_API_KEY, LLM_MODEL, LLM_BASE_URL, LLM_TEMPERATURE

load_dotenv()

_weather_cache = {}
WEATHER_CACHE_TTL = 1800  # 30分钟缓存

CITY_CODES = {
    "北京": "101010100",
    "上海": "101020100",
    "广州": "101280101",
    "深圳": "101280601",
    "杭州": "101210101",
    "成都": "101270101",
    "武汉": "101200101",
    "西安": "101110101",
    "南京": "101190101",
    "重庆": "101040100",
    "天津": "101030100",
    "苏州": "101190401",
    "郑州": "101180101",
    "长沙": "101250101",
    "青岛": "101120201",
    "大连": "101070201",
    "宁波": "101210401",
    "厦门": "101230201",
    "福州": "101230101",
    "济南": "101120101",
    "合肥": "101220101",
    "南昌": "101240101",
    "昆明": "101290101",
    "南宁": "101300101",
    "贵阳": "101260101",
    "哈尔滨": "101050101",
    "长春": "101060101",
    "沈阳": "101070101",
    "石家庄": "101090101",
    "太原": "101100101",
    "呼和浩特": "101080101",
    "乌鲁木齐": "101130101",
    "拉萨": "101140101",
    "兰州": "101110501",
    "西宁": "101150101",
    "银川": "101170101",
    "海口": "101310101",
    "三亚": "101310201",
}


@tool
def get_weather(city: str) -> str:
    """查询指定城市的天气信息。输入为中文城市名称，返回天气状况、温度和出行建议。"""
    now = time.time()
    if city in _weather_cache:
        cached = _weather_cache[city]
        if now - cached["time"] < WEATHER_CACHE_TTL:
            return cached["result"]

    city_code = CITY_CODES.get(city)
    if not city_code:
        result = f"抱歉，暂不支持查询{city}的天气。目前支持的城市：{', '.join(CITY_CODES.keys())}"
        _weather_cache[city] = {"time": now, "result": result}
        return result

    url = f"http://t.weather.itboy.net/api/weather/city/{city_code}"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

        if data.get("status") != 200:
            return f"天气查询失败：{data.get('message', '未知错误')}"

        forecast = data["data"]["forecast"][0]
        weather_type = forecast["type"]
        high = forecast["high"].replace("高温 ", "")
        low = forecast["low"].replace("低温 ", "")
        temperature = f"{low} ~ {high}"

        advice_map = {
            "晴": "天气晴朗，注意防晒补水。",
            "多云": "天气舒适，适合户外活动。",
            "小雨": "记得带伞，注意路滑。",
            "阴": "天气阴沉，体感舒适。",
            "雷阵雨": "请注意防雷避雨，尽量减少外出。",
            "阵雨": "可能有阵雨，出门记得带伞。",
        }
        advice = advice_map.get(weather_type, "注意天气变化。")

        result = f"{city}今天{weather_type}，温度{temperature}。{advice}"
        _weather_cache[city] = {"time": now, "result": result}
        return result
    except Exception as e:
        return f"天气查询失败：{str(e)}"


@tool
def get_schedule(major: str, grade: str, week: int) -> str:
    """查询指定专业、年级、周次的课表。输入参数：major(专业名称)、grade(年级，如'2024级')、week(周次，1-18)。"""
    try:
        from data.schedule_data import get_schedule_text
        return get_schedule_text(major, grade, week)
    except ImportError:
        return "暂无该课表数据。"


@tool
def exam_reminder(course: str) -> str:
    """查询指定课程的考试倒计时和复习重点。输入为课程名称。"""
    try:
        from data.exam_data import get_exam_reminder
        return get_exam_reminder(course)
    except ImportError:
        return "暂无该课程考试信息。"


@tool
def search_regulation(query: str) -> str:
    """查询校园各类规章制度和政策文件，包括但不限于：奖学金、宿舍管理、请假制度、纪律处分、学生守则、学籍管理、研究生培养、硕士博士学位、评优评先、资助政策、教务管理、毕业要求等。输入为用户的问题描述。"""
    try:
        from rag_engine import quick_query
        result = quick_query(query)
        return result.get("answer", "查询失败")
    except Exception as e:
        return f"查询规章制度时出错：{str(e)}"


def get_tools():
    return [get_weather, get_schedule, exam_reminder, search_regulation]


def get_agent_llm(streaming=False):
    return ChatOpenAI(
        model=LLM_MODEL,
        openai_api_key=DASHSCOPE_API_KEY or os.getenv("DASHSCOPE_API_KEY"),
        openai_api_base=LLM_BASE_URL,
        temperature=LLM_TEMPERATURE,
        streaming=streaming,
    )


SYSTEM_PROMPT = """你是校园助手 CampusIQ。你可以帮助学生解决以下问题：
1. 校园各类规章制度和政策问题（包括但不限于：奖学金、宿舍管理、请假制度、纪律处分、学生守则、学籍管理、研究生培养、硕士博士学位、评优评先、资助政策、教务管理、毕业要求等） - 调用 search_regulation 工具
2. 课表查询 - 调用 get_schedule 工具，需要获取专业、年级、周次信息
3. 天气查询 - 调用 get_weather 工具，需要获取城市名称
4. 考试信息 - 调用 exam_reminder 工具，需要获取课程名称

以下是从知识库中检索到的相关参考资料，请优先参考这些内容回答问题：
---
{knowledge_context}
---

请结合参考资料和工具能力回答用户问题。如果参考资料中有相关内容，请优先基于参考资料回答；如果需要工具查询，请调用对应工具。
如果用户问题缺少必要参数，请礼貌地询问用户补充相关信息。
如果问题不涉及以上范围，请告知用户可以查询的功能范围。"""


def build_agent_executor(knowledge_context: str = ""):
    tools = get_tools()
    llm = get_agent_llm()

    system_prompt = SYSTEM_PROMPT.format(
        knowledge_context=knowledge_context if knowledge_context else "（未检索到相关知识库内容）"
    )

    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt=system_prompt,
        debug=False,
    )

    return agent


def run_agent(query: str, chat_history: list = None) -> dict:
    if chat_history is None:
        chat_history = []

    agent = build_agent_executor()

    try:
        messages = list(chat_history) + [HumanMessage(content=query)]

        result = agent.invoke({"messages": messages})

        result_messages = result.get("messages", [])

        tool_logs = []
        for msg in result_messages:
            if isinstance(msg, ToolMessage):
                tool_logs.append({
                    "tool": msg.name or "unknown",
                    "input": "",
                    "output": msg.content,
                })

        ai_messages = [msg for msg in result_messages if isinstance(msg, AIMessage) and msg.content]
        answer = ai_messages[-1].content if ai_messages else "抱歉，无法生成回答。"

        return {
            "answer": answer,
            "tool_logs": tool_logs,
        }
    except Exception as e:
        return {
            "answer": f"抱歉，处理您的问题时出现错误：{str(e)}",
            "tool_logs": [],
        }


def run_agent_with_stream(query: str, chat_history: list = None, knowledge_context: str = ""):
    """
    运行agent并以事件方式输出进度和结果。
    yield 事件字典:
      - {"type": "tool_call", "tool": str, "input": str}  工具调用
      - {"type": "answer", "content": str}                完整回答内容
      - {"type": "end", "answer": str, "tool_logs": list} 结束，返回完整结果
    """
    if chat_history is None:
        chat_history = []

    try:
        agent = build_agent_executor(knowledge_context=knowledge_context)
        messages = list(chat_history) + [HumanMessage(content=query)]

        full_result = agent.invoke({"messages": messages})
        result_messages = full_result.get("messages", [])

        tool_logs = []
        for msg in result_messages:
            if isinstance(msg, ToolMessage):
                tool_log = {
                    "tool": msg.name or "unknown",
                    "input": "",
                    "output": msg.content,
                }
                tool_logs.append(tool_log)
                yield {"type": "tool_call", "tool": tool_log["tool"], "input": tool_log["input"]}

        ai_messages = [msg for msg in result_messages if isinstance(msg, AIMessage) and msg.content]
        final_answer = ai_messages[-1].content if ai_messages else "抱歉，无法生成回答。"

        yield {"type": "answer", "content": final_answer}
        yield {"type": "end", "answer": final_answer, "tool_logs": tool_logs}

    except Exception as e:
        error_msg = f"抱歉，处理您的问题时出现错误：{str(e)}"
        yield {"type": "answer", "content": error_msg}
        yield {"type": "end", "answer": error_msg, "tool_logs": []}
