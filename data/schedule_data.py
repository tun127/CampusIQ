def _generate_week_template(major, grade):
    return {
        "周一": [
            {"course_name": "高等数学", "teacher": "张教授", "classroom": "一教101", "time_slot": "1-2节"},
            {"course_name": "程序设计基础", "teacher": "李教授", "classroom": "二教202", "time_slot": "3-4节"},
            {"course_name": "大学英语", "teacher": "王老师", "classroom": "外语楼301", "time_slot": "5-6节"},
        ],
        "周二": [
            {"course_name": "线性代数", "teacher": "刘教授", "classroom": "一教102", "time_slot": "1-2节"},
            {"course_name": "大学物理", "teacher": "陈教授", "classroom": "理学楼401", "time_slot": "3-4节"},
            {"course_name": "程序设计基础实验", "teacher": "赵老师", "classroom": "实验楼B201", "time_slot": "5-6节"},
        ],
        "周三": [
            {"course_name": "高等数学", "teacher": "张教授", "classroom": "一教101", "time_slot": "1-2节"},
            {"course_name": "计算机导论", "teacher": "孙教授", "classroom": "计算机楼501", "time_slot": "3-4节"},
            {"course_name": "线性代数", "teacher": "刘教授", "classroom": "一教102", "time_slot": "5-6节"},
        ],
        "周四": [
            {"course_name": "大学物理", "teacher": "陈教授", "classroom": "理学楼401", "time_slot": "1-2节"},
            {"course_name": "思想道德与法治", "teacher": "周老师", "classroom": "文科楼101", "time_slot": "3-4节"},
            {"course_name": "大学英语", "teacher": "王老师", "classroom": "外语楼301", "time_slot": "5-6节"},
        ],
        "周五": [
            {"course_name": "体育", "teacher": "吴老师", "classroom": "体育馆", "time_slot": "1-2节"},
            {"course_name": "程序设计基础", "teacher": "李教授", "classroom": "二教202", "time_slot": "3-4节"},
        ],
    }


def _generate_week_software(major, grade):
    return {
        "周一": [
            {"course_name": "高等数学", "teacher": "张教授", "classroom": "一教101", "time_slot": "1-2节"},
            {"course_name": "C语言程序设计", "teacher": "钱教授", "classroom": "软件楼301", "time_slot": "3-4节"},
            {"course_name": "大学英语", "teacher": "王老师", "classroom": "外语楼301", "time_slot": "5-6节"},
        ],
        "周二": [
            {"course_name": "离散数学", "teacher": "郑教授", "classroom": "一教103", "time_slot": "1-2节"},
            {"course_name": "大学物理", "teacher": "陈教授", "classroom": "理学楼401", "time_slot": "3-4节"},
            {"course_name": "C语言实验", "teacher": "孙老师", "classroom": "实验楼B202", "time_slot": "5-6节"},
        ],
        "周三": [
            {"course_name": "软件工程导论", "teacher": "马教授", "classroom": "软件楼305", "time_slot": "1-2节"},
            {"course_name": "数据结构", "teacher": "朱教授", "classroom": "软件楼302", "time_slot": "3-4节"},
            {"course_name": "离散数学", "teacher": "郑教授", "classroom": "一教103", "time_slot": "5-6节"},
        ],
        "周四": [
            {"course_name": "大学物理", "teacher": "陈教授", "classroom": "理学楼401", "time_slot": "1-2节"},
            {"course_name": "思想道德与法治", "teacher": "周老师", "classroom": "文科楼101", "time_slot": "3-4节"},
        ],
        "周五": [
            {"course_name": "体育", "teacher": "吴老师", "classroom": "体育馆", "time_slot": "1-2节"},
            {"course_name": "数据结构", "teacher": "朱教授", "classroom": "软件楼302", "time_slot": "3-4节"},
        ],
    }


def _generate_week_ai(major, grade):
    return {
        "周一": [
            {"course_name": "高等数学", "teacher": "张教授", "classroom": "一教101", "time_slot": "1-2节"},
            {"course_name": "Python程序设计", "teacher": "黄教授", "classroom": "AI楼201", "time_slot": "3-4节"},
            {"course_name": "大学英语", "teacher": "王老师", "classroom": "外语楼301", "time_slot": "5-6节"},
        ],
        "周二": [
            {"course_name": "线性代数", "teacher": "刘教授", "classroom": "一教102", "time_slot": "1-2节"},
            {"course_name": "人工智能导论", "teacher": "林教授", "classroom": "AI楼101", "time_slot": "3-4节"},
            {"course_name": "Python实验", "teacher": "徐老师", "classroom": "AI楼实验室A", "time_slot": "5-6节"},
        ],
        "周三": [
            {"course_name": "高等数学", "teacher": "张教授", "classroom": "一教101", "time_slot": "1-2节"},
            {"course_name": "机器学习基础", "teacher": "郭教授", "classroom": "AI楼202", "time_slot": "3-4节"},
            {"course_name": "概率论与数理统计", "teacher": "何教授", "classroom": "理学楼201", "time_slot": "5-6节"},
        ],
        "周四": [
            {"course_name": "思想道德与法治", "teacher": "周老师", "classroom": "文科楼101", "time_slot": "1-2节"},
            {"course_name": "数据结构", "teacher": "朱教授", "classroom": "AI楼203", "time_slot": "3-4节"},
            {"course_name": "机器学习实验", "teacher": "高老师", "classroom": "AI楼实验室B", "time_slot": "5-6节"},
        ],
        "周五": [
            {"course_name": "体育", "teacher": "吴老师", "classroom": "体育馆", "time_slot": "1-2节"},
            {"course_name": "大学物理", "teacher": "陈教授", "classroom": "理学楼401", "time_slot": "3-4节"},
        ],
    }


schedule_db = {}

_weeks_cs = [_generate_week_template("计算机科学与技术", "2024级") for _ in range(18)]
schedule_db[("计算机科学与技术", "2024级")] = _weeks_cs

_weeks_cs_2023 = []
for i in range(18):
    w = _generate_week_template("计算机科学与技术", "2023级").copy()
    w["周一"].append({"course_name": "数据结构", "teacher": "朱教授", "classroom": "计算机楼502", "time_slot": "7-8节"})
    w["周三"].append({"course_name": "操作系统", "teacher": "胡教授", "classroom": "计算机楼503", "time_slot": "7-8节"})
    _weeks_cs_2023.append(w)
schedule_db[("计算机科学与技术", "2023级")] = _weeks_cs_2023

_weeks_se = [_generate_week_software("软件工程", "2024级") for _ in range(18)]
schedule_db[("软件工程", "2024级")] = _weeks_se

_weeks_se_2023 = []
for i in range(18):
    w = _generate_week_software("软件工程", "2023级").copy()
    w["周二"].append({"course_name": "操作系统", "teacher": "胡教授", "classroom": "软件楼303", "time_slot": "7-8节"})
    w["周四"].append({"course_name": "计算机网络", "teacher": "林教授", "classroom": "软件楼304", "time_slot": "5-6节"})
    _weeks_se_2023.append(w)
schedule_db[("软件工程", "2023级")] = _weeks_se_2023

_weeks_ai = [_generate_week_ai("人工智能", "2024级") for _ in range(18)]
schedule_db[("人工智能", "2024级")] = _weeks_ai

_weeks_ai_2023 = []
for i in range(18):
    w = _generate_week_ai("人工智能", "2023级").copy()
    w["周一"].append({"course_name": "深度学习", "teacher": "董教授", "classroom": "AI楼301", "time_slot": "7-8节"})
    w["周三"].append({"course_name": "自然语言处理", "teacher": "范教授", "classroom": "AI楼302", "time_slot": "7-8节"})
    _weeks_ai_2023.append(w)
schedule_db[("人工智能", "2023级")] = _weeks_ai_2023


def get_schedule_text(major: str, grade: str, week: int) -> str:
    key = (major, grade)
    if key not in schedule_db:
        return "暂无该课表数据。"

    weeks = schedule_db[key]
    if week < 1 or week > len(weeks):
        return f"暂无第{week}周的课表数据。"

    week_data = weeks[week - 1]
    days = ["周一", "周二", "周三", "周四", "周五"]

    lines = []
    lines.append(f"📚 {major} {grade} 第{week}周课表")
    lines.append("=" * 60)

    for day in days:
        lines.append(f"\n【{day}】")
        courses = week_data.get(day, [])
        if not courses:
            lines.append("  （无课）")
        else:
            for c in courses:
                lines.append(
                    f"  {c['time_slot']} | {c['course_name']}"
                    f"  | 教师：{c['teacher']}"
                    f"  | 地点：{c['classroom']}"
                )

    lines.append("\n" + "=" * 60)
    return "\n".join(lines)


def get_schedule_dataframe(major: str, grade: str, week: int):
    import pandas as pd
    key = (major, grade)
    if key not in schedule_db:
        return None

    weeks = schedule_db[key]
    if week < 1 or week > len(weeks):
        return None

    week_data = weeks[week - 1]
    days = ["周一", "周二", "周三", "周四", "周五"]
    slots = ["1-2节", "3-4节", "5-6节", "7-8节"]

    table = {}
    for slot in slots:
        row = {"节次": slot}
        for day in days:
            courses = week_data.get(day, [])
            match = next((c for c in courses if c["time_slot"] == slot), None)
            if match:
                row[day] = f"{match['course_name']}\n@{match['classroom']}"
            else:
                row[day] = ""
        table[slot] = row

    df = pd.DataFrame([table[s] for s in slots])
    return df
