import datetime

exam_db = {
    "高等数学": {
        "date": "2026-07-15",
        "key_points": ["极限与连续", "导数与微分", "定积分", "多元函数微积分"],
        "major": ["计算机科学与技术", "软件工程", "人工智能"],
    },
    "大学英语": {
        "date": "2026-07-10",
        "key_points": ["词汇与语法", "阅读理解", "写作", "听力"],
        "major": ["计算机科学与技术", "软件工程", "人工智能"],
    },
    "数据结构": {
        "date": "2026-07-18",
        "key_points": ["线性表", "树与图", "排序算法", "查找算法"],
        "major": ["计算机科学与技术", "软件工程", "人工智能"],
    },
    "操作系统": {
        "date": "2026-07-20",
        "key_points": ["进程管理", "内存管理", "文件系统", "设备管理"],
        "major": ["计算机科学与技术", "软件工程"],
    },
    "计算机网络": {
        "date": "2026-07-22",
        "key_points": ["OSI模型", "TCP/IP", "路由协议", "网络安全"],
        "major": ["计算机科学与技术", "软件工程"],
    },
    "线性代数": {
        "date": "2026-07-08",
        "key_points": ["行列式", "矩阵运算", "向量空间", "特征值与特征向量"],
        "major": ["计算机科学与技术", "软件工程", "人工智能"],
    },
    "大学物理": {
        "date": "2026-07-12",
        "key_points": ["力学", "热学", "电磁学", "光学"],
        "major": ["计算机科学与技术", "软件工程", "人工智能"],
    },
    "Python程序设计": {
        "date": "2026-07-25",
        "key_points": ["Python基础语法", "面向对象编程", "文件操作", "常用库"],
        "major": ["人工智能"],
    },
    "人工智能导论": {
        "date": "2026-07-26",
        "key_points": ["AI发展历史", "知识表示", "搜索算法", "机器学习基础"],
        "major": ["人工智能"],
    },
    "机器学习基础": {
        "date": "2026-07-28",
        "key_points": ["监督学习", "无监督学习", "模型评估", "特征工程"],
        "major": ["人工智能"],
    },
    "概率论与数理统计": {
        "date": "2026-07-24",
        "key_points": ["随机事件与概率", "随机变量", "数理统计基础", "参数估计"],
        "major": ["人工智能"],
    },
    "思想道德与法治": {
        "date": "2026-07-05",
        "key_points": ["人生观与价值观", "道德修养", "法治观念", "职业道德"],
        "major": ["计算机科学与技术", "软件工程", "人工智能"],
    },
}


def get_exam_reminder(course: str) -> str:
    course_lower = course.strip()

    matched_course = None
    for name in exam_db:
        if course_lower in name or name in course_lower:
            matched_course = name
            break

    if not matched_course:
        return f"抱歉，未找到 {course} 课程的考试信息。"

    info = exam_db[matched_course]
    exam_date = datetime.datetime.strptime(info["date"], "%Y-%m-%d").date()
    today = datetime.date.today()
    days_left = (exam_date - today).days

    key_points_str = "、".join(info["key_points"])

    if days_left > 0:
        return f"📅 距离{matched_course}考试还有 {days_left} 天！\n📝 考试日期：{info['date']}\n📖 重点复习：{key_points_str}"
    elif days_left == 0:
        return f"📅 今天就是{matched_course}考试！加油！\n📝 考试日期：{info['date']}\n📖 重点复习：{key_points_str}"
    else:
        return f"📅 {matched_course}考试已结束 {-days_left} 天。\n📝 考试日期：{info['date']}"


def get_exams_by_major(major: str = None):
    if major:
        return {name: info for name, info in exam_db.items() if major in info.get("major", [])}
    return exam_db


def get_all_courses():
    return list(exam_db.keys())
