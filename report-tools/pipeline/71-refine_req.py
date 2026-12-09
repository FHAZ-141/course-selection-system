# -*- coding: utf-8 -*-
"""高校选课系统 · 《1-需求报告》学术化与规范化深度修润脚本
根据审阅意见：
1. 纯化 1.2 节目的与目标（剥离事后测试与部署总结）
2. 规范化第 3 章非技术要求（提升为高阶工程约束）
3. 规范化第 4 章运行环境表 8、9、10（抽象标准生产基线，去除供应商绑定）
4. 规范化第 6 章性能表 25 与可维护性（剥离实测数据与代码物理路径）
"""
import sys, os
from pathlib import Path
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'lib'))
import docxlib
from docx.shared import Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

DOC_PATH = Path('course-selection-system/课程报告/1-需求报告.docx')

def set_para_text(p, text, bold=None, font_size=None):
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
    target_run.font.name = 'SimSun'
    rPr = target_run._r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:eastAsia'), 'SimSun' if not bold else 'SimHei')

def update_table_rows(table, new_data):
    while len(table.rows) > len(new_data):
        table._tbl.remove(table.rows[-1]._tr)
    while len(table.rows) < len(new_data):
        table.add_row()
    
    for r_idx, row_data in enumerate(new_data):
        row = table.rows[r_idx]
        for c_idx, cell_text in enumerate(row_data):
            cell = row.cells[c_idx]
            cell.text = cell_text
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
    # 1. 纯化 1.2 节目的与目标
    # -------------------------------------------------------------
    print("正在修润 1.2 节目的与目标...")
    p79_text = "以“学生自主选课”为核心业务驱动，替代传统“手工排查 + 离线统计”模式，构建规范化、自动化的现代高校教务选课平台。重点解决高校选课四大核心业务痛点：高峰期并发抢课容易突破班级物理容量（超卖）、排课时间空间多维冲突靠人工核对耗时易漏、热门课程满员后退课名额无序争抢与资源浪费、选课批次与时间窗口缺乏系统级刚性管控。系统建立统一的业务数据模型与仲裁机制，实现全校选课数据强一致性与业务闭环管理。"
    set_para_text(doc.paragraphs[79], p79_text)
    
    p81_text = "业务功能完备性：全面覆盖在校学生（检索、选课、退课、查课表、排队候补）、授课教师（教学班花名册、授课冲突自查）与教务管理员（开课维护、窗口配置、进度监控、公告发布）三大涉众的全流程业务需求，形成完整教学选课闭环。"
    set_para_text(doc.paragraphs[81], p81_text)
    
    p82_text = "业务规则强一致性：实现课程容量硬约束控制（零超卖），支持星期、节次、教学周次及单双周四维排课时间冲突自动化仲裁；建立严格先进先出（FIFO）的候补排队与退课自动顺位递补机制。"
    set_para_text(doc.paragraphs[82], p82_text)
    
    p83_text = "性能与用户体验目标：支持选课高峰期高并发请求访问，普通检索查询响应时间控制在 500ms 以内，核心选课事务处理时延控制在 1000ms 以内；提供无歧义的操作回执与冲突指引。"
    set_para_text(doc.paragraphs[83], p83_text)
    
    p84_text = "系统可靠性与质量保障：建立覆盖功能、并发一致性与异常边界的测试验证体系，确保高并发冲击下核心业务规则无失效、数据零错乱。"
    set_para_text(doc.paragraphs[84], p84_text)
    
    p85_text = "规范化工程交付：遵循软件工程标准生命周期，交付完备的需求规格说明书、体系结构与详细设计说明书、数据库设计文档、测试用例与分析报告及标准 UML 2.5 分析设计模型。"
    set_para_text(doc.paragraphs[85], p85_text)

    # -------------------------------------------------------------
    # 2. 规范化第 3 章非技术要求
    # -------------------------------------------------------------
    print("正在修润第 3 章非技术要求...")
    p150_text = "（3）平台兼容与免编译约束：系统应具备良好的跨平台可移植性，支持在 Windows、Linux 及 macOS 等多种操作系统上平滑运行；优先采用无平台本地 C++ 编译器强依赖的技术组件，降低运行与部署门槛。"
    set_para_text(doc.paragraphs[150], p150_text)
    
    p151_text = "（4）架构轻量性与交互可靠性：客户端无需预装任何私有插件或特定大型运行时框架，采用标准 Web 技术进行交互呈现，确保在各类校园终端环境下具备高稳定度与免配置运行体验。"
    set_para_text(doc.paragraphs[151], p151_text)
    
    p152_text = "（5）部署环境轻量化：系统支持标准应用容器或轻量级原生服务宿主运行，满足高校轻量化部署与低资源开销要求。"
    set_para_text(doc.paragraphs[152], p152_text)

    # -------------------------------------------------------------
    # 3. 规范化第 4 章运行环境（表 8、表 9、表 10）
    # -------------------------------------------------------------
    print("正在规范化第 4 章运行环境表...")
    t8_data = [
        ["环境分类", "硬件配置基线要求"],
        ["应用服务器", "CPU >= 2 核，内存 >= 4 GB，系统磁盘空闲空间 >= 20 GB，网络带宽 >= 10 Mbps"],
        ["数据库服务器", "CPU >= 2 核，内存 >= 4 GB，SSD 数据存储空间 >= 40 GB（支持标准 SQL 事务）"],
        ["客户端终端", "通用 PC、便携笔记本或平板终端，物理内存 >= 2 GB，屏幕分辨率 >= 1280×720"],
        ["校园网络环境", "支持校园局域网以太网连接或 Wi-Fi 无线接入，网络往返延迟 (RTT) 建议 <= 100 ms"]
    ]
    update_table_rows(doc.tables[8], t8_data)
    
    t9_data = [
        ["环境层次", "软件环境要求", "规格说明与规范"],
        ["服务器操作系统", "Linux (Ubuntu/Debian/CentOS) 或 Windows Server 2019/2022", "支持标准 POSIX 接口与守护进程管理"],
        ["应用运行环境", "Node.js LTS (>= 20.x)", "提供高效的异步 I/O 与事件驱动 HTTP 服务"],
        ["数据库服务", "PostgreSQL 14+ / ANSI SQL 兼容关系型数据库", "支持 ACID 事务隔离、行级排他锁与并发一致性控制"],
        ["Web 客户端", "Chrome 90+、Edge 90+、Firefox 88+、Safari 14+", "支持 HTML5、CSS3 及 ECMAScript 2020+ 标准"],
        ["服务健康监控", "标准 HTTP 状态探测接口 (/health)", "输出应用存活状态、数据链路连通性与服务时钟"]
    ]
    update_table_rows(doc.tables[9], t9_data)
    
    t10_data = [
        ["工程环节", "工具与环境配置"],
        ["开发宿主系统", "Windows 11 / Linux / macOS 通用开发环境"],
        ["语言与包管理", "Node.js LTS 环境及 npm 包管理工具"],
        ["数据库开发套件", "PostgreSQL 客户端套件 / 嵌入式 SQL 轻量调试工具"],
        ["版本控制系统", "Git 分布式版本控制，遵循 Conventional Commits 提交规范"],
        ["建模与设计工具", "Mermaid UML 建模引擎、VS Code 集成开发环境"],
        ["部署与交付验证", "支持云原生托管平台部署与本地一键运行启动脚本"]
    ]
    update_table_rows(doc.tables[10], t10_data)

    # -------------------------------------------------------------
    # 4. 规范化第 6 章性能需求与可维护性
    # -------------------------------------------------------------
    print("正在规范化第 6 章性能需求与可维护性...")
    t25_data = [
        ["性能指标项", "目标指标要求", "验收验证方法与准则"],
        ["课程检索时延", "全校开课检索与组合筛选响应时延 <= 500 ms", "基准并发查询测试套件，采样 30 轮统计均值与 P95 时延达标"],
        ["选课事务时延", "选课提交至完成事务持久化并反馈回执 <= 1000 ms", "模拟峰值并发选课冲击，记录从请求发出至收到回执的端到端耗时"],
        ["并发数据一致性", "多用户抢选同一紧缺课程时容量超卖率绝对为 0", "并发选课场景验证（如 10 人抢选容量 3 的课程），最终选中数严格等于容量"],
        ["数据承载基线", "支持高校典型学期开课规模（>= 50 用户、>= 30 门课程）", "初始化基线数据集导入验证，界面分页与多维索引检索性能无衰减"],
        ["自动化测试覆盖", "核心用例、并发事务与边界测试用例覆盖率 100%", "执行自动化测试套件，用例断言全部通过且无回归缺陷"],
        ["故障自愈与容错", "数据库异常恢复后服务自动恢复连接，无死锁悬挂", "模拟网络抖动或服务重启，验证连接重试机制与请求自愈表现"]
    ]
    update_table_rows(doc.tables[25], t25_data)
    
    p261_text = "说明：选课系统的性能核心关切在于高并发事务下的数据强一致性（绝对零超卖）与防撞课算法的精确仲裁，系统在满足响应时延基线的前提下优先保证事务的一致性与公平性。"
    set_para_text(doc.paragraphs[261], p261_text)
    
    p263_text = "体系结构分层解耦：系统采用标准的表现层、业务逻辑层与数据访问层松耦合三层架构。路由与控制器仅负责输入解析与结果呈现，业务规则（冲突算法、补位逻辑、窗口判定）完全封装在领域服务层，数据持久化操作独立封装，杜绝业务与存储层的交叉污染。"
    set_para_text(doc.paragraphs[263], p263_text)
    
    p264_text = "统一规范的接口契约与异常体系：服务层采用统一的业务响应规约对象（包含操作状态、错误编码、提示信息与结果载荷），对业务拒绝（如名额已满、时间冲突）与系统异常进行明确分级隔离。"
    set_para_text(doc.paragraphs[264], p264_text)
    
    p265_text = "高度内聚与代码自解释性：核心业务模块遵循单一职责原则，配套完备的设计规格文档与模块接口说明，保证业务规则变更时可精准定位、平滑扩展。"
    set_para_text(doc.paragraphs[265], p265_text)
    
    p266_text = "数据库 Schema 规范演进：数据库表结构与约束保持严格版本控制，提供标准的数据迁移脚本与升级说明。"
    set_para_text(doc.paragraphs[266], p266_text)

    print(f"正在保存修润后的文档: {DOC_PATH}...")
    doc.save(str(DOC_PATH))
    print("✅ 《1-需求报告.docx》精细化修润完成！")

if __name__ == '__main__':
    main()
