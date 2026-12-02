# -*- coding: utf-8 -*-
import json, os

nodes = [
    # ===== 一、机器指令在CPU内部的运作实现（p29-33）=====
    {"p": 29, "d": 1, "t": "机器指令在CPU内部的运作",
     "x": "一条机器指令进了CPU，究竟被谁、按什么顺序一步步跑完", "e": "", "img": False},

    {"p": 30, "d": 2, "t": "先问两个核心问题",
     "x": "课件先追问：数据怎么在部件之间流动，又怎么让它更快", "e": "", "img": False},

    {"p": 31, "d": 2, "t": "冯·诺依曼体系结构",
     "x": "电脑就是输入设备、输出设备、存储器加一个CPU四块拼起来", "e": "键盘进、显示器出，中间由CPU算、存储器存", "img": True},

    {"p": 31, "d": 3, "t": "CPU=控制器+运算器",
     "x": "控制器负责指挥调度，运算器负责算数，合起来才是CPU", "e": "图中CPU内部分成控制单元与算术逻辑单元（ALU）", "img": False},

    {"p": 32, "d": 2, "t": "指令周期：CPU的心跳",
     "x": "CPU反复做同一套动作：取指令、译码、执行，周而复始", "e": "LDA x 把地址5里的数装进累加器，最后 AC=527", "img": True},

    {"p": 32, "d": 3, "t": "取指四步：MAR→MBR→IR",
     "x": "按PC给的地址把指令搬进指令寄存器，然后PC自动加1", "e": "MAR←PC；MBR←M[MAR]；IR←MBR；PC←PC+1", "img": False},

    {"p": 32, "d": 3, "t": "四个关键寄存器",
     "x": "PC记下一条指令在哪，MAR记地址，MBR当搬运工，IR存当前指令", "e": "例：PC=2，取出的指令是 00000000 00000101", "img": False},

    {"p": 33, "d": 2, "t": "机器指令小结：顺序执行",
     "x": "内存是编号的连续空间，程序一条接一条跑，遇到分支才跳走", "e": "数据和指令平时躺在内存，要算之前先进CPU寄存器", "img": False},

    # ===== 三、指令的并行执行机制-流水线与精简指令（p34-45）=====
    {"p": 34, "d": 1, "t": "指令的并行执行机制",
     "x": "不再一条条干等，让多条指令在流水线上同时往前推", "e": "这一节讲流水线与精简指令集（RISC）", "img": False},

    {"p": 35, "d": 2, "t": "算力单位：FLOPS与TOPS",
     "x": "衡量芯片每秒能算多少次，就像汽车每小时能跑多少公里", "e": "TOPS是每秒1万亿次运算，FLOPS专指数浮点运算", "img": False},

    {"p": 35, "d": 3, "t": "FLOPS按百万十亿万亿分级",
     "x": "M是百万、G是十亿、T是万亿，每往上一级就乘1000", "e": "1 TFLOPS = 每秒10¹²次浮点运算", "img": False},

    {"p": 35, "d": 3, "t": "TOPS/W：每瓦能算多少",
     "x": "不只比谁算得快，还要比谁更省电，等于算力除以功耗", "e": "1W功耗下能做多少次运算，手机芯片最爱比这个", "img": False},

    {"p": 36, "d": 2, "t": "福特的流水线（灵感来源）",
     "x": "一辆车拆成多个工位同时装，成品一台接一台下线", "e": "课件贴福特广告：Touring $290、Coupe $520", "img": False},

    {"p": 37, "d": 2, "t": "用流水线思想运行指令",
     "x": "四道工序同时开工，每个时钟都有一条指令流到下一段", "e": "T1取指、T2译码、T3执行，指令1到4交错推进", "img": True},

    {"p": 38, "d": 3, "t": "五级流水线与级间寄存器",
     "x": "两段工序之间加个寄存器存中间结果，各段就能同时干活", "e": "取指→译码→执行→访存→写回，PC在取指段更新", "img": False},

    {"p": 39, "d": 2, "t": "流水线的本质：只加控制",
     "x": "没多买计算和存储设备，只靠调度让现有资源一刻不闲", "e": "同一套ALU和数据存储器被五个阶段轮流使用", "img": False},

    {"p": 40, "d": 2, "t": "RISC与CISC：两条路线",
     "x": "一种把指令做得少而简单，一种做得全而复杂", "e": "手机ARM走RISC，电脑x86走CISC", "img": False},

    {"p": 41, "d": 3, "t": "80x86最常用的10条指令",
     "x": "真正天天用的就那十来条，其余指令几乎没人碰", "e": "load 22%、条件分支20%、比较16%，合计95%", "img": True},

    {"p": 42, "d": 2, "t": "指令使用频度相差悬殊",
     "x": "20%的指令扛了80%的运行时间，剩下80%很少露面", "e": "CISC为极少用到的指令也支付了整套硬件代价", "img": False},

    {"p": 43, "d": 3, "t": "CISC的四项代价",
     "x": "指令越复杂，硬件越臃肿，电费和麻烦也跟着涨", "e": "效率低、控制器占地大、能耗增加、不利于流水", "img": False},

    {"p": 44, "d": 2, "t": "CISC与RISC对比",
     "x": "CISC一条指令干很多事，RISC每条只干一点点", "e": "PowerPC是RISC，Intel x86是CISC", "img": True},

    {"p": 45, "d": 2, "t": "RISC的优势",
     "x": "指令简单又固定，硬件就能做小，省电还好排流水线", "e": "只有LOAD、STORE能访存，其余都在寄存器之间算", "img": False},

    # ===== 三、芯片工业（p46-56）=====
    {"p": 46, "d": 1, "t": "芯片工业",
     "x": "从沙子到芯片：制程怎么算、工厂怎么造、最后谁在做", "e": "", "img": False},

    {"p": 47, "d": 2, "t": "制程就是栅长（关键尺寸）",
     "x": "栅长决定晶体管能做多小，是加工技术换代的那把尺子", "e": "英文叫critical dimension，图中标为沟道长度L", "img": False},

    {"p": 48, "d": 2, "t": "半导体技术演进时间线",
     "x": "从1947年的晶体管到2020年的5nm，一路向上不回头", "e": "1958集成电路、1971 Intel 4004、2020 5nm CMOS", "img": True},

    {"p": 49, "d": 2, "t": "芯片制造三段路",
     "x": "先画图纸做设计，再进厂制造，最后封装测试才能卖", "e": "设计→制造→封装测试，课件配无尘车间漫画", "img": False},

    {"p": 50, "d": 3, "t": "拆到最小：MOS管三端",
     "x": "源极进、漏极出、栅极当开关，中间靠绝缘层隔开硅衬底", "e": "图中用显微照片标出栅极节距和沟道长度L", "img": False},

    {"p": 51, "d": 2, "t": "从硅锭到成品芯片",
     "x": "整根硅棒切片，过几十道工序，再切开、装壳、测试", "e": "20到40道工序，晶圆测试后切割，坏die打叉", "img": False},

    {"p": 52, "d": 2, "t": "四个层级看一个芯片",
     "x": "从外到内连放四次大：芯片、内核、逻辑电路、晶体管", "e": "芯片级→内核级→逻辑电路级→晶体管级", "img": True},

    {"p": 53, "d": 2, "t": "苹果M1：异构多核架构",
     "x": "一颗芯片里塞进CPU、GPU、DSP等各有所长的核", "e": "图中含ARM Cortex-A8、C64x+ DSP、显示子系统", "img": False},

    {"p": 54, "d": 3, "t": "一颗SoC撑起的手机功能",
     "x": "手机宣传的那些新玩法，背后都是一颗芯片在硬扛", "e": "A16仿生、灵动岛、4800万像素、常亮显示", "img": False},

    {"p": 55, "d": 2, "t": "GPU的五个发展阶段",
     "x": "GPU从只会画图，一步步变成人工智能计算的主力", "e": "1980 IBM 5150 到 2020 Ampere，每十年一阶段", "img": True},

    {"p": 55, "d": 3, "t": "GPGPU的由来",
     "x": "有人发现显卡的并行算力可以拿来干通用计算", "e": "2003年SIGGRAPH大会提出把GPU用于通用运算", "img": False},

    {"p": 56, "d": 2, "t": "国产CPU/DCU代表",
     "x": "国内做算力芯片的几家，各自挑了不同的技术路线", "e": "海光7nm、华为64 TOPS INT8、壁仞1024 TFLOPS", "img": True},

    {"p": 56, "d": 3, "t": "指令集与软件生态之争",
     "x": "硬件好造，难的是让现成程序平滑迁移过来", "e": "海光ROCm、华为CANN、摩尔线程MUSA", "img": False},
]

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "part2.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(nodes, f, ensure_ascii=False, indent=2)

# ---------- 读回校验 ----------
with open(out, "r", encoding="utf-8") as f:
    data = json.load(f)

errs = []
pages = []
for i, n in enumerate(data):
    for k in ("p", "d", "t", "x", "e", "img"):
        if k not in n:
            errs.append(f"[{i}] 缺字段 {k}")
    if set(n) != {"p", "d", "t", "x", "e", "img"}:
        errs.append(f"[{i}] 多余字段 {set(n)}")
    if n["d"] not in (1, 2, 3):
        errs.append(f"[{i}] d 非法 {n['d']}")
    if len(n["t"]) > 18:
        errs.append(f"[{i}] p{n['p']} t 超长 {len(n['t'])}: {n['t']}")
    if len(n["x"]) > 60:
        errs.append(f"[{i}] p{n['p']} x 超长 {len(n['x'])}: {n['x']}")
    if len(n["e"]) > 45:
        errs.append(f"[{i}] p{n['p']} e 超长 {len(n['e'])}: {n['e']}")
    if n["d"] != 1 and not n["x"]:
        errs.append(f"[{i}] p{n['p']} d={n['d']} 缺 x")
    if not isinstance(n["img"], bool):
        errs.append(f"[{i}] img 不是布尔")
    pages.append(n["p"])

if pages != sorted(pages):
    errs.append("页码未升序")
if any(p < 29 or p > 56 for p in pages):
    errs.append("页码越界")

d1 = [(n["p"], n["t"]) for n in data if n["d"] == 1]
imgs = sorted({n["p"] for n in data if n["img"]})

print("总节点:", len(data))
print("层级分布: d1=%d d2=%d d3=%d" % (
    sum(1 for n in data if n["d"] == 1),
    sum(1 for n in data if n["d"] == 2),
    sum(1 for n in data if n["d"] == 3)))
print("一级小节:", d1)
print("img=true 页:", imgs, "共", len(imgs))
print("覆盖页码数:", len(set(pages)), "缺页:", sorted(set(range(29, 57)) - set(pages)))
print("最长 t/x/e:", max(len(n["t"]) for n in data), max(len(n["x"]) for n in data), max(len(n["e"]) for n in data))
print("ERRORS:", errs if errs else "无")
