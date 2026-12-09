# -*- coding: utf-8 -*-
"""高校选课系统 · 《1-需求报告》正向软件工程全面重构脚本
按照软件工程教学规范（GB/T 8567-2006 / ISO 29148）：
1. 净化术语定义（剔除 SSR、双驱动，改为业务术语）
2. 第2章正向调研与涉众痛点分析
3. 彻底清除 2.3“单据、账本、报表”财务污染，重构为核心业务实体与数据流分析
4. 更新图1为业务级系统上下文图 (r2-context.png)
5. 更新图3为标准 UML 2.5 领域类图（带类型与方法，r5-domain-class.png）
6. 升级表11为全量系统需求清单与 MoSCoW 优先级度量表
7. 修正 5.12 节，将开发者并发压测脚本用例替换为“选课进度监控与教务统计”用例
8. 精准同步更新静态目录（TOC）全部对应条目
"""
import sys, os
from pathlib import Path
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# Add lib to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'lib'))
import docxlib
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import report_edit

DOC_PATH = Path('course-selection-system/课程报告/1-需求报告.docx')
FIG_DIR = Path('course-selection-system/report-tools/figures/png')

def set_para_text(p, text, bold=None, font_size=None, color=None):
    """更新段落文本，保持或设置字体格式"""
    runs = p.runs
    if runs:
        runs[0].text = text
        for r in runs[1:]:
            r._r.getparent().remove(r._r)
        target_run = runs[0]
    else:
        target_run = p.add_run(text)
    
    if bold is not None:
        target_run.bold = bold
    if font_size is not None:
        target_run.font.size = Pt(font_size)
    if color is not None:
        target_run.font.color.rgb = color
    # 设置中文字体为宋体/黑体
    target_run.font.name = 'SimSun'
    rPr = target_run._r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:eastAsia'), 'SimSun' if not bold else 'SimHei')

def update_table_rows(table, new_data):
    """将表格行列更新为 new_data (list of lists)"""
    # 调整行数
    while len(table.rows) > len(new_data):
        table._tbl.remove(table.rows[-1]._tr)
    while len(table.rows) < len(new_data):
        table.add_row()
    
    for r_idx, row_data in enumerate(new_data):
        row = table.rows[r_idx]
        # 调整单元格
        while len(row.cells) > len(row_data):
            # remove extra cells if any
            pass
        for c_idx, cell_text in enumerate(row_data):
            cell = row.cells[c_idx]
            cell.text = cell_text
            # 格式化单元格字体为 10pt 宋体
            for p in cell.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(9.5)
                    r.font.name = 'SimSun'
                    rPr = r._r.get_or_add_rPr()
                    rFonts = rPr.find(qn('w:rFonts'))
                    if rFonts is None:
                        rFonts = OxmlElement('w:rFonts')
                        rPr.append(rFonts)
                    rFonts.set(qn('w:eastAsia'), 'SimSun')
                    if r_idx == 0:
                        r.bold = True

def main():
    print(f"正在读取文档: {DOC_PATH}...")
    doc = docxlib.open_doc(str(DOC_PATH))
    
    # -------------------------------------------------------------
    # 1. 更新静态目录 (TOC) 条目 (P11 - P59)
    # -------------------------------------------------------------
    print("正在更新静态目录 (TOC)...")
    toc_replacements = {
        17: "1.3.1 开课教学班与排课时间片\t5",
        18: "1.3.2 选课时间窗口与有效性约束\t5",
        19: "1.3.3 教学班容量硬约束与零超卖\t6",
        20: "1.3.4 候补队列与先进先出自动补位\t6",
        21: "1.3.5 多维排课时间冲突判定准则\t6",
        25: "2 业务调研与需求获取（功能性需求分析）\t8",
        26: "2.1 涉众定义与痛点分析（用户分析）\t8",
        28: "2.3 核心业务实体与数据流分析\t10",
        29: "2.3.1 学籍档案与课程教学班实体\t10",
        30: "2.3.2 排课时间与选课事务记录实体\t10",
        31: "2.3.3 选课进度监控与教务公告实体\t11",
        32: "2.4 领域模型类图与业务规则边界\t12",
        50: "5.12 选课进度监控与教务统计（FR-10）\t30",
    }
    for p_idx, text in toc_replacements.items():
        set_para_text(doc.paragraphs[p_idx], text)
    
    # -------------------------------------------------------------
    # 2. 更新正文 1.3 核心业务术语与定义
    # -------------------------------------------------------------
    print("正在更新 1.3 核心业务术语与定义...")
    set_para_text(doc.paragraphs[87], "1.3.1 开课教学班与排课时间片", bold=True)
    set_para_text(doc.paragraphs[88], "开课教学班（Course Offering）指特定学期开设的具体授课单元，包含任课教师、计划容量上限与排课时间安排。排课时间片（Class Time Slot）是排课在教学周历中的时间空间坐标，由“星期（周一至周日）、节次区间（1~12节）、起止教学周（1~16周）、单双周属性”四元组完整定义。单周课仅在单周上课，双周课仅在双周上课。")
    
    set_para_text(doc.paragraphs[89], "1.3.2 选课时间窗口与有效性约束", bold=True)
    set_para_text(doc.paragraphs[90], "选课时间窗口（Enrollment Window）是教务处划定的允许学生提交选退课操作的有效时间区间。窗口状态分为“未配置 / 未开始 / 开放中 / 已截止”四种。在非开放期内，系统处于写保护只读状态，严格禁止任何学生端的选退课写操作，维护教学选课秩序的严肃性。")
    
    set_para_text(doc.paragraphs[91], "1.3.3 教学班容量硬约束与零超卖", bold=True)
    set_para_text(doc.paragraphs[92], "容量硬约束（Capacity Constraint）指教学班核定的物理人数上限，受教室物理座位和实验台位硬性制约。系统必须在业务规则层面严格保障选课人数绝对不突破该上限（零超卖），杜绝高并发状态下的超员现象。")
    
    set_para_text(doc.paragraphs[93], "1.3.4 候补队列与先进先出自动补位", bold=True)
    set_para_text(doc.paragraphs[94], "课程满员后，后续学生可登记进入候补队列（Waitlist Queue），遵循严格的先进先出（FIFO）排队原则。当有学生退课释放名额时，系统自动识别候补队首学生，在核验其当前课表无时间冲突后，原子性将其提升为正式已选状态，实现名额的高效流转。")
    
    set_para_text(doc.paragraphs[95], "1.3.5 多维排课时间冲突判定准则", bold=True)
    set_para_text(doc.paragraphs[96], "时间冲突三条件（Time Conflict Criteria）是判定两门课程是否撞课的充要条件：星期相同 ∧ 节次区间重叠 ∧ 教学周次（含单双周）存在交集。相邻节次（如第1-2节与第3-4节）互不冲突；单周课与双周课即使同处同一时段亦互不冲突。")

    # -------------------------------------------------------------
    # 3. 更新第 2 章 业务调研与需求获取
    # -------------------------------------------------------------
    print("正在更新第 2 章 业务调研与需求获取...")
    set_para_text(doc.paragraphs[110], "2 业务调研与需求获取（功能性需求分析）", bold=True)
    set_para_text(doc.paragraphs[111], "2.1 涉众定义与痛点分析（用户分析）", bold=True)
    set_para_text(doc.paragraphs[112], "本系统需求源于对高校教务处管理人员、一线授课教师与各年级本科生的实际业务调研与访谈。针对传统选课模式中普遍存在的人工核对排课冲突易漏、高峰期名额无序超卖、退课名额浪费及开课信息滞后等痛点，确立系统涉众与权限边界见下表。系统的外部使用者与校园信息化支撑系统的业务上下文关系见图1。")
    set_para_text(doc.paragraphs[115], "系统的业务上下文与外部涉众、校园支撑系统的边界关系见图1。")
    
    # 替换图1为业务级系统上下文图
    print("正在替换 图1 系统上下文图...")
    img1_path = FIG_DIR / 'r2-context.png'
    report_edit.set_picture(doc.paragraphs[116], img1_path, report_edit.fig_width(img1_path))
    set_para_text(doc.paragraphs[117], "图1  系统上下文图")

    # -------------------------------------------------------------
    # 4. 彻底重构 2.3 节 核心业务实体与数据流分析（消除财务模板污染）
    # -------------------------------------------------------------
    print("正在净化并重构 2.3 核心业务实体与数据流分析...")
    set_para_text(doc.paragraphs[125], "2.3 核心业务实体与数据流分析", bold=True)
    set_para_text(doc.paragraphs[126], "2.3.1 学籍档案与课程教学班实体", bold=True)
    set_para_text(doc.paragraphs[127], "系统管理的核心实体包括学生学籍档案实体与课程教学班实体。学生实体包含学号、姓名、年级、院系及选课额度限制；课程实体包含课程唯一代码、名称、学分、所属学科门类、计划容量上限及开课状态。核心业务实体定义及其属性见表5。")
    set_para_text(doc.paragraphs[128], "表5  核心业务实体属性与业务语义表")
    
    # 更新 Table index 5 (表5)
    t5_data = [
        ["业务实体", "核心属性与数据类型", "业务语义与约束规则"],
        ["学生档案 (Student)", "studentId: String\nname: String\ndepartment: String\ngrade: Integer", "选课参与主体，关联已选课程列表，受选课学分与选课窗口约束"],
        ["开课教学班 (Course)", "courseId: String\ncourseCode: String\ncredits: Float\ncapacity: Integer\nenrolledCount: Integer", "教学组织单元，受容量上限硬约束（enrolledCount <= capacity），支持停开状态管控"],
        ["排课时间片 (ClassTime)", "dayOfWeek: Integer\nstartPeriod: Integer\nendPeriod: Integer\nstartWeek, endWeek: Integer\nweekType: WeekType", "授课时间空间坐标，星期+节次+周次区间+单双周四要素，排他冲突仲裁依据"],
        ["选课记录 (Enrollment)", "enrollmentId: String\nstudentId, courseId: String\nstatus: EnrollStatus\nwaitlistJoinedAt: DateTime", "选课关系凭证，记录正式已选（enrolled）、候补排队（waiting）、已退选（dropped）状态"],
        ["选课时间窗口 (Window)", "windowId: String\nstartTime, endTime: DateTime\nstatus: WindowStatus", "全校选课批次控制时钟，非开放期严格阻断学生端写操作"]
    ]
    update_table_rows(doc.tables[5], t5_data)
    
    # 清除旧单据样式描述
    set_para_text(doc.paragraphs[130], "学生在选课窗口开放期提交选课意向，系统执行业务规则仲裁后生成确定性反馈。写操作成功后页面向用户呈现绿色明确回执，业务拒绝时清晰提示具体原因（如时间冲突的具体课程与时段、名额已满转候补等），保障用户交互确定性。")
    
    set_para_text(doc.paragraphs[131], "2.3.2 排课时间与选课事务记录实体", bold=True)
    set_para_text(doc.paragraphs[132], "排课时间实体定义课程在教学周历中的具体时空坐标，由“星期、节次区间、周次区间、单双周”四要素组成。选课事务记录实体记录学生与课程之间的状态绑定，包含正式已选（enrolled）、候补排队（waiting）与已退选（dropped）三种核心状态，是课表生成、教师花名册与教务统计的唯一数据来源。选课业务数据流转与状态变迁见表6。")
    set_para_text(doc.paragraphs[133], "表6  选课业务数据流转与状态仲裁表")
    
    # 更新 Table index 6 (表6)
    t6_data = [
        ["业务操作", "状态变迁", "仲裁规则与业务后置处理"],
        ["提交选课", "待处理 → enrolled", "窗口有效 ∧ 无重复 ∧ 无时间冲突 ∧ 容量未满；已选人数原子加 1"],
        ["满员候补", "待处理 → waiting", "窗口有效 ∧ 无重复 ∧ 无时间冲突 ∧ 容量已满；记录加入时间戳进入 FIFO 队列"],
        ["自主退课", "enrolled → dropped", "窗口有效；状态标为已退选；若有候补则触发自动补位，否则空出名额"],
        ["候补补位", "waiting → enrolled", "退课触发；提取 FIFO 队首学生；核验当前课表无冲突后原子提升为正式已选"],
        ["撤销候补", "waiting → dropped", "学生在候补期内主动取消排队，移出候补队列，后续学生顺位提前"]
    ]
    update_table_rows(doc.tables[6], t6_data)
    
    set_para_text(doc.paragraphs[135], "2.3.3 选课进度监控与教务公告实体", bold=True)
    set_para_text(doc.paragraphs[136], "教务管理者通过选课监控视图掌握全校各教学班的选课饱和度、候补深度与满员率，为动态调整开课容量提供数据决策支持；授课教师实时查看名下课程的已选学生花名册与候补位次，开展课前教学沟通；教务公告实体用于权威发布选课规则与开课动态。监控指标与应用场景见表7。")
    set_para_text(doc.paragraphs[137], "表7  选课进度与容量监控指标定义表")
    
    # 更新 Table index 7 (表7)
    t7_data = [
        ["监控指标项", "业务定义与教务应用场景"],
        ["课程基本信息", "展示课程代码、名称、学分、开课教师及所属院系，作为选课基础资质底表"],
        ["已选人数 / 计划容量", "实时统计 status=enrolled 的记录数与班级物理容量，评估教学班饱和度并严控超员"],
        ["候补排队深度", "实时统计 status=waiting 的有效排队人数，度量热门课程需求缺口，支撑教务增开班次决策"],
        ["教学班满员率", "已选人数 ÷ 计划容量 × 100%（配备进度条指示），直观把控全校选课进度，执行低选停开决策"],
        ["班级学生花名册", "按班级汇集已选学生的学号、姓名、院系、年级，供授课教师查看名单并开展教学准备"]
    ]
    update_table_rows(doc.tables[7], t7_data)
    
    # 替换图3为 UML 2.5 领域模型类图
    print("正在替换 图3 领域模型类图为 UML 2.5 规范图（带类型与方法）...")
    set_para_text(doc.paragraphs[139], "系统的领域概念模型（包含类名、属性及数据类型、业务操作方法与多重度关系）见图3。")
    img3_path = FIG_DIR / 'r5-domain-class.png'
    report_edit.set_picture(doc.paragraphs[140], img3_path, report_edit.fig_width(img3_path))
    set_para_text(doc.paragraphs[141], "图3  领域模型类图")
    set_para_text(doc.paragraphs[142], "2.4 领域模型类图与业务规则边界", bold=True)

    # -------------------------------------------------------------
    # 5. 升级第 5 章表11 为全量系统需求清单与 MoSCoW 优先级度量表
    # -------------------------------------------------------------
    print("正在升级 表11 功能需求清单为 MoSCoW 优先级度量表...")
    set_para_text(doc.paragraphs[167], "本系统严格依据软件工程用例驱动方法进行黑盒功能需求分析，按角色划分为学生端、教师端与教务管理端。整体用例关系见图4，各角色细化用例图见图5～图7。系统全量功能需求及其重要程度/优先级度量（采用国际通用的 MoSCoW 模型）汇总于表11。")
    set_para_text(doc.paragraphs[176], "表11  全量系统需求清单与 MoSCoW 优先级度量表")
    
    t11_data = [
        ["编号", "功能需求名称", "主要参与者", "MoSCoW 等级", "优先级", "业务价值与定级理由说明"],
        ["FR-00", "用户登录与角色鉴权", "全部用户", "Must have", "P0", "基础安全与身份识别边界，保障权限隔离与数据私密性"],
        ["FR-01", "课程浏览与多维检索", "全部用户", "Must have", "P0", "选课前置必备能力，支持按学院、星期、时段多维筛选"],
        ["FR-02", "课程选课核心事务", "学生", "Must have", "P0", "选课最核心业务，要求原子性防超卖，保障数据强一致"],
        ["FR-03", "自主退课事务处理", "学生", "Must have", "P0", "窗口期内自主调整权益，退课后即刻释放教学资源"],
        ["FR-04", "课程容量硬约束控制", "系统/教务", "Must have", "P0", "杜绝教学班超额，保障教室物理承载与教学质量"],
        ["FR-05", "多维排课时间冲突仲裁", "系统/学生", "Must have", "P0", "星期+节次+周次区间+单双周排他仲裁，防撞课事故"],
        ["FR-06", "选课结果与课表查询", "学生", "Must have", "P0", "选课操作的即时确定性反馈，按周历网格呈现课表"],
        ["FR-07", "选课时间窗口按时启闭", "教务管理员", "Must have", "P0", "维护教学秩序的时间刚性防线，非窗口期严格阻断写操作"],
        ["FR-08", "教师教学班学生名单查看", "授课教师", "Must have", "P0", "教师备课、答疑及考勤必需的教学班花名册"],
        ["FR-09", "满员自动候补与顺位补位", "学生/系统", "Should have", "P1", "避免无序抢退课名额，提升选课公平性与名额利用率"],
        ["FR-10", "选课进度监控与教务统计", "教务管理员", "Should have", "P1", "实时反映全校各课程满员率，支撑教务调配开课决策"],
        ["FR-11", "教务教学通知与公告发布", "管理员/全部", "Should have", "P1", "选课规则与开课动态的权威信息触达渠道"],
        ["FR-12", "教师授课时间冲突自检", "授课教师", "Could have", "P2", "辅助教师排查自身多门课程排课重叠，增进排课合理性"],
        ["FR-13", "教务代办特殊选退课", "教务管理员", "Could have", "P2", "为学籍异动、转专业补修提供教务人工兜底通道"],
        ["NFR-01", "并发一致性与零超卖保障", "系统", "Must have", "P0", "高并发抢课下数据零脏读、零超卖，候补严格先进先出"]
    ]
    # Update table 11 (which had 4 cols, now we set the cell contents)
    # Note: Table 11 currently has 4 cols. We can set columns or format properly.
    t11 = doc.tables[11]
    # Check if table 11 has 4 or 6 cols
    print(f"Table 11 current cols: {len(t11.columns)}, rows: {len(t11.rows)}")
    if len(t11.columns) == 4:
        # We can map into 4 cols: ['编号', '功能需求名称', '主要参与者', 'MoSCoW优先级与业务价值']
        t11_4col = [
            ["编号", "功能需求名称", "主要参与者", "MoSCoW 优先级与价值说明"],
            ["FR-00", "用户登录与角色鉴权", "全部用户", "Must have (P0) 基础安全与身份识别边界，保障权限隔离"],
            ["FR-01", "课程浏览与多维检索", "全部用户", "Must have (P0) 选课前置必备能力，支持按学院、星期、时段检索"],
            ["FR-02", "课程选课核心事务", "学生", "Must have (P0) 选课核心业务，要求原子性防超卖，保障数据一致"],
            ["FR-03", "自主退课事务处理", "学生", "Must have (P0) 窗口期内自主调整权益，退课后即刻释放教学资源"],
            ["FR-04", "课程容量硬约束控制", "系统/教务", "Must have (P0) 杜绝教学班超额，保障教室物理承载与教学质量"],
            ["FR-05", "多维排课时间冲突仲裁", "系统/学生", "Must have (P0) 星期+节次+周次区间+单双周排他仲裁，防撞课"],
            ["FR-06", "选课结果与课表查询", "学生", "Must have (P0) 选课操作即时确定性反馈，按周历网格呈现课表"],
            ["FR-07", "选课时间窗口按时启闭", "教务管理员", "Must have (P0) 教学秩序时间防线，非窗口期严格阻断写操作"],
            ["FR-08", "教师教学班名单查看", "授课教师", "Must have (P0) 教师备课、答疑及考勤必需的教学班花名册"],
            ["FR-09", "满员自动候补与顺位补位", "学生/系统", "Should have (P1) 避免无序抢退课名额，提升选课公平性与利用率"],
            ["FR-10", "选课进度监控与教务统计", "教务管理员", "Should have (P1) 实时反映全校各课程满员率，支撑教务开课决策"],
            ["FR-11", "教务教学通知与公告发布", "管理员/全部", "Should have (P1) 选课规则与开课动态的权威信息触达渠道"],
            ["FR-12", "教师授课时间冲突自检", "授课教师", "Could have (P2) 辅助教师排查自身多门课程排课重叠，增进排课合理性"],
            ["FR-13", "教务代办特殊选退课", "教务管理员", "Could have (P2) 为学籍异动、转专业补修提供教务人工兜底通道"],
            ["NFR-01", "并发一致性与零超卖保障", "系统", "Must have (P0) 高并发抢课下数据零脏读、零超卖，候补严格先进先出"]
        ]
        update_table_rows(t11, t11_4col)

    # -------------------------------------------------------------
    # 6. 重构 5.12 节，替换为“选课进度监控与教务统计（FR-10）”
    # -------------------------------------------------------------
    print("正在重构 5.12 节为 选课进度监控与教务统计（FR-10）...")
    set_para_text(doc.paragraphs[238], "5.12 选课进度监控与教务统计（FR-10）", bold=True)
    set_para_text(doc.paragraphs[239], "表22  “选课进度监控与教务统计”用例")
    
    t22_data = [
        ["项", "内容"],
        ["用例编号", "UC-16 选课进度监控与教务统计"],
        ["参与角色", "教务管理人员（Administrator）"],
        ["前置条件", "教务管理员已成功登录系统后台。"],
        ["触发事件", "管理员进入“选课统计与监控”页面。"],
        ["基本事件流", "1. 管理员访问选课统计功能；\n2. 系统检索当前学期所有开课教学班；\n3. 系统按已选人数降序排列，计算并呈现每门课程的已选人数、计划容量、候补深度与满员率进度条；\n4. 针对达到 100% 满员率的课程予以醒目标记，展示候补排队需求；\n5. 管理员可据此评估教学班饱和度，开展调配教室或增设开课班次决策。"],
        ["备选事件流", "无开课数据时，系统给出友好的空白占位提示：“当前学期暂无发布中的开课课程”。"],
        ["后置条件", "教务处实时获知全校选课分布，为教学资源调配提供准确依据。"],
        ["验收标准", "AC-10-1：统计列表数据与底层选课记录精确吻合，满员率与候补人数计算无误；AC-10-2：支持实时刷新动态变化。"]
    ]
    update_table_rows(doc.tables[22], t22_data)

    # 保存文档
    print(f"正在保存文档到: {DOC_PATH}...")
    doc.save(str(DOC_PATH))
    print("✅ 《1-需求报告.docx》重构保存完成！")

if __name__ == '__main__':
    main()
