# -*- coding: utf-8 -*-
"""生成 batch3.json（第 26~38 页讲解文案）并做格式自检。"""
import json
import os

OUT_DIR = r"C:\Users\li091\Documents\deepseek-harness\default-workspace\jidao\content"
OUT_FILE = os.path.join(OUT_DIR, "batch3.json")

PAGES = []

# ---------------- 26 ----------------
PAGES.append({
    "page": 26,
    "topic": "机械计算怎么进化",
    "en": "",
    "one_line": "从算盘到现代计算机，关键是“规则”越来越活。",
    "explain": [
        "这一页用“表示—自动存储—自动执行”三个角度，把算盘、帕斯卡机、巴贝奇机一直到现代计算机串成一条线，看每一步多出了什么能力。",
        "算盘只会帮你算，规则在人脑子里；帕斯卡机把加减法做成齿轮，规则是固定的；巴贝奇机可以换程序，规则能有限变化，机器开始“可编程”。",
        "现代计算机的程序可以任意变化，规则不再焊死在机器里。这条线的重点不是谁更快，而是机器对“规则”的掌控越来越灵活。",
    ],
    "points": [
        {"term": "计算辅助工具", "en": "calculation aid", "say": "算盘这类工具只出力气，怎么算全靠人，规则在人脑中。"},
        {"term": "固定规则", "en": "fixed rule", "say": "帕斯卡机把加减法做成齿轮，只能算它造出来时就会算的。"},
        {"term": "可编程", "en": "programmable", "say": "巴贝奇机用打孔卡片换程序，计算规则能有限变化。"},
        {"term": "通用程序", "en": "general-purpose program", "say": "现代计算机的程序随便换，同一台机器什么都能算。"},
    ],
    "pitfall": "“有程序”不是现代计算机的专利，巴贝奇机就已经有程序。",
    "quiz": [
        {"q": "按这一页的线索，从算盘到现代计算机，最本质的变化是什么？",
         "type": "choice",
         "options": ["A. 材料从木头变成了芯片", "B. 运算速度提高了上亿倍",
                     "C. 计算规则从固定走向任意可变", "D. 机器体积越做越小"],
         "answer": "C",
         "why": "速度、材料、体积都是表象；这页强调规则从人脑、固定齿轮走到可换程序。"},
        {"q": "帕斯卡机械计算机和巴贝奇机械计算机相比，关键差别在哪？",
         "type": "choice",
         "options": ["A. 帕斯卡机用电力，巴贝奇机用蒸汽", "B. 帕斯卡机规则固定，巴贝奇机能换程序",
                     "C. 帕斯卡机根本不能做加法", "D. 巴贝奇机没有输出结果"],
         "answer": "B",
         "why": "幻灯片写得很清楚：帕斯卡机是“固定的计算规则”，巴贝奇机是“可有限变化的计算规则”。"},
        {"q": "巴贝奇机械计算机的特征是“(特定)程序——可____变化的计算规则”。",
         "type": "fill", "options": [], "answer": "有限",
         "why": "原页对巴贝奇机的标注正是“可有限变化的计算规则”。"},
    ],
    "light": False,
})

# ---------------- 27 ----------------
PAGES.append({
    "page": 27,
    "topic": "布尔与逻辑代数",
    "en": "",
    "one_line": "1854 年布尔把“真/假”和“与或非”变成了一门代数。",
    "explain": [
        "布尔（G. Boole）是英国数学家。1854 年他在著作里做了件大事：把“真”“假”两个逻辑值，连同“与”“或”“非”三种逻辑运算，统一成一套代数，也就是布尔代数。",
        "他的想法很朴素：一句命题要么真要么假，于是可以像算术一样用符号去推导。判断条件再复杂，也能写成一串式子，按规则一步步算出结论。",
        "布尔本人并没有把布尔代数和计算机联系起来。但这套符号系统后来成了数字电路的语言，为现代计算机的诞生做了重要的理论准备。",
    ],
    "points": [
        {"term": "布尔代数", "en": "Boolean algebra", "say": "用符号处理“真/假”的代数，把逻辑推理变成可以计算的式子。"},
        {"term": "逻辑值", "en": "logic value", "say": "只有真和假两种取值，正好对应电路的通与断。"},
        {"term": "逻辑运算", "en": "logical operation", "say": "与、或、非三种基本运算，是后来门电路的原型。"},
    ],
    "pitfall": "布尔当年并没有把布尔代数用到计算机上。",
    "quiz": [
        {"q": "1854 年布尔的核心贡献是什么？",
         "type": "choice",
         "options": ["A. 造出了第一台机械计算机", "B. 把真/假与与、或、非归结成一种代数",
                     "C. 提出了存储程序思想", "D. 设计了 ENIAC"],
         "answer": "B",
         "why": "幻灯片说他“成功地”把两种逻辑值和三种逻辑运算归结为一种代数，其余三项是别人的贡献。"},
        {"q": "布尔用“真”“假”两种逻辑值和“与”“或”“____”三种运算，归结成一种代数。",
         "type": "fill", "options": [], "answer": "非",
         "why": "幻灯片明确列出“与”“或”“非”三种逻辑运算。"},
        {"q": "布尔代数后来对计算机最大的用处是什么？",
         "type": "choice",
         "options": ["A. 直接当成编程语言使用", "B. 成为数字逻辑电路的设计语言",
                     "C. 用来压缩文件", "D. 用来画程序流程图"],
         "answer": "B",
         "why": "下一班香农就是拿布尔代数去分析开关电路的，逻辑由此落到硬件上。"},
    ],
    "light": False,
})

# ---------------- 28 ----------------
PAGES.append({
    "page": 28,
    "topic": "香农接上了电路",
    "en": "",
    "one_line": "1938 年香农证明：布尔代数能直接用继电器电路实现。",
    "explain": [
        "1938 年，香农（Claude Elwood Shannon）发表论文《继电器和开关电路的符号分析》，第一次用布尔代数去分析开关电路。",
        "他把开关的“通/断”看成“真/假”：两个开关串联就是“与”，并联就是“或”。反过来，任何布尔逻辑运算都能用继电器电路搭出来。",
        "他还在论文里给出了实现加、减、乘、除等运算的电子电路设计方法。这篇论文成为开关电路理论的开端，逻辑学和硬件从此接上了线。",
    ],
    "points": [
        {"term": "开关电路", "en": "switching circuit", "say": "由开关串并联组成的电路，通断两种状态对应真假。"},
        {"term": "继电器", "en": "relay", "say": "靠电磁铁吸合触点的开关，香农用它搭出逻辑电路。"},
        {"term": "开关电路理论", "en": "switching theory", "say": "用布尔代数描述电路行为的理论，数字电路的地基。"},
    ],
    "pitfall": "香农做的是把布尔代数“用”到电路上，不是发明布尔代数。",
    "quiz": [
        {"q": "香农 1938 年那篇论文的关键结论是什么？",
         "type": "choice",
         "options": ["A. 可以用继电器电路实现布尔代数的逻辑运算", "B. 计算机应该采用十进制",
                     "C. 程序和数据要一起存进内存", "D. 集成电路比电子管更快"],
         "answer": "A",
         "why": "这正是论文的贡献：证明继电器电路能实现布尔代数，还给出加减乘除电路的设计方法。"},
        {"q": "香农 1938 年论文的题目是《继电器和____电路的符号分析》。",
         "type": "fill", "options": [], "answer": "开关",
         "why": "原标题是《继电器和开关电路的符号分析》，讲的就是开关电路。"},
        {"q": "把两个开关串联起来，在逻辑上相当于哪种运算？",
         "type": "choice",
         "options": ["A. 非", "B. 或", "C. 与", "D. 加法"],
         "answer": "C",
         "why": "串联要求两个开关都通才算通，正合“与”；并联只要一个通就行，那才是“或”。"},
    ],
    "light": False,
})

# ---------------- 29 ----------------
PAGES.append({
    "page": 29,
    "topic": "图灵与图灵奖",
    "en": "",
    "one_line": "1936 年图灵提出图灵机，给计算机打下了理论基础。",
    "explain": [
        "图灵（Alan Turing，1912~1954）1936 年读研究生时发表论文，提出一种假想的机器——图灵机（Turing Machine），为计算机奠定了理论基础。",
        "二战中他领导小组造出破译德军 Enigma 密码的计算机，并成功完成任务。他还与丘奇（Church）合作给出数学证明，断言未来计算机能像人那样具有思维能力。",
        "汉语里“电脑”这个说法就和这个判断有关。今天计算机学科的最高荣誉，是美国计算机学会 ACM 设立的图灵奖。",
    ],
    "points": [
        {"term": "图灵机", "en": "Turing Machine", "say": "图灵提出的抽象机器模型，用来回答“什么能被计算”。"},
        {"term": "Enigma", "en": "Enigma", "say": "二战德军使用的密码机，图灵小组造机器把它破译了。"},
        {"term": "图灵奖", "en": "Turing Award", "say": "ACM（美国计算机学会）设的最高荣誉，以图灵命名。"},
    ],
    "pitfall": "图灵机是纸上模型，图灵本人并没有造出这样一台机器。",
    "quiz": [
        {"q": "图灵 1936 年那篇论文提出的核心概念是什么？",
         "type": "choice",
         "options": ["A. 布尔代数", "B. 存储程序", "C. 图灵机", "D. 集成电路"],
         "answer": "C",
         "why": "幻灯片说他 1936 年“提出了图灵机”，其余概念分别属于布尔、冯·诺伊曼和后来的时代。"},
        {"q": "第二次世界大战中，图灵领导小组的主要成果是什么？",
         "type": "choice",
         "options": ["A. 研制出 ENIAC", "B. 造出破译德军 Enigma 密码的计算机",
                     "C. 完成 Mark I", "D. 提出冯·诺伊曼体系"],
         "answer": "B",
         "why": "ENIAC 是莫克利和埃克特做的，Mark I 是艾肯和 IBM 做的，都和图灵小组无关。"},
        {"q": "计算机学科的最高荣誉是 ACM 颁发的____奖。",
         "type": "fill", "options": [], "answer": "图灵",
         "why": "幻灯片最后一条就写着 ACM 图灵奖。"},
    ],
    "light": False,
})

# ---------------- 30 ----------------
PAGES.append({
    "page": 30,
    "topic": "图灵机长什么样",
    "en": "",
    "one_line": "图灵机=控制器+无限纸带+读写头，靠查表一步步走。",
    "explain": [
        "图灵机只有三样东西：一个控制器、一条可无限延伸的带子、一个在带子上左右移动的读写头。带子被分成一个个小方格。",
        "每个时刻，读写头读入当前方格的信息，结合自己的内部状态去查程序表，把结果写回方格，再转换内部状态、向左或向右移动。",
        "就这么几个简单动作反复执行，却能完成任何计算。再复杂的运算也被拆成“读—查表—写—移位”这种最笨也最可靠的循环。",
    ],
    "points": [
        {"term": "读写头", "en": "read/write head", "say": "在纸带上左右移动，读出一格内容、写入新内容。"},
        {"term": "纸带", "en": "tape", "say": "可无限延伸并分成小方格的存储带，作用相当于内存。"},
        {"term": "内部状态", "en": "internal state", "say": "控制器当前所处的状态，决定这一步该做什么动作。"},
        {"term": "程序表", "en": "program table", "say": "一张“什么状态读到什么就怎么做”的对照表，就是程序。"},
    ],
    "pitfall": "纸带是“可无限延伸”，不是真的无限长。",
    "quiz": [
        {"q": "按这页的描述，图灵机由哪三部分组成？",
         "type": "choice",
         "options": ["A. 运算器、控制器、存储器", "B. 控制器、纸带、读写头",
                     "C. 输入设备、输出设备、CPU", "D. 开关、继电器、灯泡"],
         "answer": "B",
         "why": "原文明说“一个控制器、一条带子、一个读写头”；A 是冯·诺伊曼机的划分。"},
        {"q": "读写头每一步要做的事是：读入方格信息→查程序表→写出信息→转换状态并____。",
         "type": "fill", "options": [], "answer": "移动",
         "why": "页面上最后一句就是“然后进行移动”，四步构成一个循环。"},
        {"q": "这么简单的图灵机，为什么被认为能完成任何计算？",
         "type": "choice",
         "options": ["A. 因为它运行速度极快", "B. 因为纸带可无限延伸，且每步都由程序表确定，能模拟任何计算步骤",
                     "C. 因为机器里预先存好了所有程序", "D. 因为它只用二进制"],
         "answer": "B",
         "why": "它的威力来自“无限纸带＋确定的查表规则”，速度不是关键，存所有程序也不可能。"},
    ],
    "light": False,
})

# ---------------- 31 ----------------
PAGES.append({
    "page": 31,
    "topic": "图灵机为何重要",
    "en": "",
    "one_line": "图灵机证明了通用计算可行，还藏着冯·诺伊曼体系的影子。",
    "explain": [
        "这一页讲图灵机的意义：它证明了通用计算理论，肯定了计算机实现的可能性，同时给出了计算机应有的主要架构。",
        "它还引入了读写、算法与程序语言的概念，突破了过去的计算机设计理念。计算机的极限计算能力，就是通用图灵机的计算能力。",
        "通用图灵机向我们演示：程序和数据可以先存到带子上，机器按程序一步步跑，结果也留在带子上。这正是冯·诺伊曼体系的主要构成。",
    ],
    "points": [
        {"term": "通用计算", "en": "universal computation", "say": "一台机器只要会读表执行，就能算出所有可计算的问题。"},
        {"term": "算法", "en": "algorithm", "say": "解决一类问题的有限步骤，图灵机把步骤变成可执行动作。"},
        {"term": "通用图灵机", "en": "Universal Turing Machine", "say": "能读入别的图灵机描述并模拟它，相当于“可编程”。"},
    ],
    "pitfall": "计算机算不出的问题，不是速度不够，而是图灵机也算不出。",
    "quiz": [
        {"q": "这页说，计算机的极限计算能力等于什么？",
         "type": "choice",
         "options": ["A. 人的思维能力", "B. 通用图灵机的计算能力",
                     "C. 继电器的开关速度", "D. ENIAC 的运算速度"],
         "answer": "B",
         "why": "原文是“计算机的极限计算能力就是通用图灵机的计算能力”，速度只影响快慢，不影响能算什么。"},
        {"q": "通用图灵机“把程序先存到带上、再一步步执行”，最接近后来的哪种思想？",
         "type": "choice",
         "options": ["A. 布尔代数", "B. 存储程序", "C. 十进制运算", "D. 打孔卡片制表"],
         "answer": "B",
         "why": "程序和数据都放在存储带上按步执行，这就是存储程序；页末也点了冯·诺伊曼理论。"},
        {"q": "图灵机模型引入了读写、____与程序语言的概念。",
         "type": "fill", "options": [], "answer": "算法",
         "why": "页面第二条原文是“引入了读写与算法与程序语言的概念”。"},
    ],
    "light": False,
})

# ---------------- 32 ----------------
PAGES.append({
    "page": 32,
    "topic": "机电计算机三件事",
    "en": "",
    "one_line": "制表机、朱斯的二进制机、Mark I，机电时代三步走。",
    "explain": [
        "1888 年，美国的霍勒瑞斯造出第一台机电式计算机（制表机），用来做人口普查卡片的分类统计。机器第一次大规模替人处理数据。",
        "1938 年，德国的朱斯造出第一台采用二进制数的全自动可编程机电式计算机，把“二进制”和“可编程”两件事合到了同一台机器上。",
        "20 世纪 30 年代后期，艾肯和 IBM 公司的工程师小组完成了“Mark I”。同一时期，英国数学家艾伦·图灵描述了假想的机器——图灵机。",
    ],
    "points": [
        {"term": "机电计算机", "en": "electromechanical computer", "say": "用继电器等机械触点当开关的计算机，是电子计算机的前一步。"},
        {"term": "制表机", "en": "tabulator", "say": "靠打孔卡片做分类统计的机器，霍勒瑞斯用它查人口。"},
        {"term": "二进制", "en": "binary", "say": "只用 0 和 1 两个数字计数，刚好对应开关的通与断。"},
        {"term": "Mark I", "en": "Mark I", "say": "艾肯和 IBM 工程师小组在 30 年代后期完成的机电式计算机。"},
    ],
    "pitfall": "制表机是机电式，ENIAC 才是全电子式，两者别混为一谈。",
    "quiz": [
        {"q": "霍勒瑞斯 1888 年造的那台机器主要用来做什么？",
         "type": "choice",
         "options": ["A. 破译军事密码", "B. 人口普查卡片的分类统计",
                     "C. 计算武器弹道表", "D. 运行存储程序"],
         "answer": "B",
         "why": "原文说它用于“人口普查卡片分类统计”；算弹道表是 ENIAC 的任务。"},
        {"q": "1938 年朱斯那台机器最突出的两个特点是什么？",
         "type": "choice",
         "options": ["A. 十进制、靠拨开关编程", "B. 采用二进制数、全自动可编程",
                     "C. 用电子管、存程序运行", "D. 用集成电路、通用计算"],
         "answer": "B",
         "why": "原文是“第一台采用二进制数的全自动可编程机电式计算机”，电子管和集成电路都还没到。"},
        {"q": "1888 年霍勒瑞斯造的第一台机电式计算机又叫____机，用来做人口普查。",
         "type": "fill", "options": [], "answer": "制表",
         "why": "幻灯片括注“制表机”，图片下方标注也是“霍勒瑞斯(制表机)”。"},
    ],
    "light": False,
})

# ---------------- 33 ----------------
PAGES.append({
    "page": 33,
    "topic": "ENIAC 诞生背景",
    "en": "ENIAC - background",
    "one_line": "ENIAC 是第一台通用全电子计算机，为算弹道表而生。",
    "explain": [
        "ENIAC 的全称是 Electronic Numerical Integrator And Computer，即电子数字积分计算机，它是第一台通用、全电子的计算机。",
        "它由宾夕法尼亚大学的莫克利（Mauchly）和埃克特（Eckert）负责研制，任务是计算武器的弹道表（trajectory tables）。",
        "1943 年动工，1946 年完成，一直用到 1955 年。可惜它没赶上战争，所以幻灯片最后一句说“对战争努力来说太晚了”。",
    ],
    "points": [
        {"term": "通用计算机", "en": "general-purpose computer", "say": "同一台机器换程序就能做不同任务，不只算一种题。"},
        {"term": "全电子", "en": "totally electronic", "say": "主要靠电子管工作，运算不靠齿轮或继电器完成。"},
        {"term": "弹道表", "en": "trajectory tables", "say": "炮弹在不同角度、装药下落在哪里的对照表，人工算极慢。"},
    ],
    "pitfall": "ENIAC 1946 年才完成，二战已结束，没赶上实战。",
    "quiz": [
        {"q": "ENIAC 最初是为哪种计算任务研制的？",
         "type": "choice",
         "options": ["A. 破译 Enigma 密码", "B. 计算武器弹道表",
                     "C. 统计人口普查数据", "D. 模拟图灵机"],
         "answer": "B",
         "why": "原文明写 Trajectory tables for weapons；破译密码是图灵小组干的。"},
        {"q": "关于 ENIAC 的时间线，下列哪项与幻灯片一致？",
         "type": "choice",
         "options": ["A. 1943 年开始，1946 年完成，用到 1955 年", "B. 1938 年开始，1943 年完成",
                     "C. 1946 年开始，1955 年完成", "D. 1944 年开始，1945 年完成"],
         "answer": "A",
         "why": "三个年份按 1943、1946、1955 记：开始、完成、停用。"},
        {"q": "ENIAC 的任务是计算武器的____，人工算这种表非常慢。",
         "type": "fill", "options": [], "answer": "弹道表",
         "why": "原页第二条 Trajectory tables for weapons 就是“弹道表”。"},
    ],
    "light": False,
})

# ---------------- 34 ----------------
PAGES.append({
    "page": 34,
    "topic": "ENIAC 的硬指标",
    "en": "ENIAC - details",
    "one_line": "18000 只电子管、30 吨、每秒 5000 次加法，还是十进制。",
    "explain": [
        "ENIAC 用的是十进制（decimal），不是二进制。它有 20 个 10 位的累加器，靠人工拨开关来编程，改一次题目就要重接一堆线。",
        "它身上有 18,000 只电子管，重 30 吨，占地 15,000 平方英尺，耗电 140 kW。这些数字今天看很夸张，一台手机都比它强。",
        "它的速度是每秒 5,000 次加法。对 1946 年来说这是奇迹，但“手动开关编程”正是后来冯·诺伊曼要解决的弱点。",
    ],
    "points": [
        {"term": "累加器", "en": "accumulator", "say": "存放并累加运算结果的部件，ENIAC 有 20 个 10 位的。"},
        {"term": "电子管", "en": "vacuum tube", "say": "靠真空中电子流工作的开关器件，又大又热又费电。"},
        {"term": "手动编程", "en": "manual programming", "say": "用拨开关、插接线来设定步骤，程序没存进内存。"},
    ],
    "pitfall": "ENIAC 是十进制机器，别以为电子计算机一出生就用二进制。",
    "quiz": [
        {"q": "ENIAC 采用的数制是什么？",
         "type": "choice",
         "options": ["A. 二进制", "B. 八进制", "C. 十进制", "D. 十六进制"],
         "answer": "C",
         "why": "幻灯片第一条特意标红：Decimal (not binary)。"},
        {"q": "下列哪一项不是幻灯片给出的 ENIAC 参数？",
         "type": "choice",
         "options": ["A. 18,000 只电子管", "B. 重 30 吨",
                     "C. 每秒 5,000 次加法", "D. 每秒 5,000 次乘法"],
         "answer": "D",
         "why": "页上是 5,000 additions per second，是加法不是乘法，其余三项数值都对。"},
        {"q": "ENIAC 靠人工拨____来编程，所以换题目非常费劲。",
         "type": "fill", "options": [], "answer": "开关",
         "why": "原文是 Programmed manually by switches，这正是它被诟病的弱点。"},
    ],
    "light": False,
})

# ---------------- 35 ----------------
PAGES.append({
    "page": 35,
    "topic": "冯·诺伊曼两设想",
    "en": "",
    "one_line": "冯·诺伊曼给 EDVAC 提了两条：用二进制、存程序。",
    "explain": [
        "1944~1945 年间，美籍匈牙利科学家冯·诺伊曼（von Neumann）在 ENIAC 还没问世时就看到了它的弱点：编程靠拨开关，又慢又笨。",
        "他提出一个新机型 EDVAC 的设计方案，里面有两个关键设想：采用二进制，以及“存储程序”（stored program）。",
        "这两条设想让冯·诺伊曼被称为“现代电子计算机之父”，冯·诺伊曼机体系一直延续至今，你今天用的电脑骨子里还是这套。",
    ],
    "points": [
        {"term": "存储程序", "en": "stored program", "say": "把程序像数据一样存进内存，机器自己去取指令执行。"},
        {"term": "EDVAC", "en": "EDVAC", "say": "冯·诺伊曼提出设计方案的机型，两个设想就写在这份方案里。"},
        {"term": "冯·诺伊曼体系", "en": "von Neumann architecture", "say": "以存储程序为核心的计算机结构，至今仍是主流。"},
    ],
    "pitfall": "冯·诺伊曼不是 ENIAC 的建造者，他的贡献是提出 EDVAC 方案。",
    "quiz": [
        {"q": "冯·诺伊曼在 EDVAC 设计方案中提出的两个设想是什么？",
         "type": "choice",
         "options": ["A. 十进制和并行计算", "B. 二进制和存储程序",
                     "C. 电子管和继电器", "D. 打孔卡片和开关编程"],
         "answer": "B",
         "why": "原页第二条开头就写“采用二进制和‘存储程序’”，这两条是他最核心的主张。"},
        {"q": "冯·诺伊曼为什么被称为“现代电子计算机之父”？",
         "type": "choice",
         "options": ["A. 因为他亲手造出了 ENIAC", "B. 因为他提出的“二进制＋存储程序”体系延续至今",
                     "C. 因为他发明了电子管", "D. 因为他是 IBM 的创始人"],
         "answer": "B",
         "why": "他是在 ENIAC 尚未问世时指出弱点并提出新方案，靠的是体系设计，不是造机器。"},
        {"q": "冯·诺伊曼方案里的两个设想是采用二进制和“存储____”。",
         "type": "fill", "options": [], "answer": "程序",
         "why": "幻灯片写“采用二进制和‘存储程序’”，这是他最核心的思想。"},
    ],
    "light": False,
})

# ---------------- 36 ----------------
PAGES.append({
    "page": 36,
    "topic": "五大部件怎么配合",
    "en": "",
    "one_line": "运算器、控制器、存储器、输入、输出，五部件分工明确。",
    "explain": [
        "这张图画的是冯·诺伊曼机体系：运算器负责算，控制器负责指挥，存储器负责存，输入设备把数据送进来，输出设备把结果送出去。",
        "图里两种箭头要分清：粗的是数据信号，说明数据在流动；细的是控制信号，说明控制器在下命令。控制器还要向存储器给地址、取指令。",
        "所以一次程序执行就是一条流水线：取指令、译码、执行、写回。五个部件各司其职，靠同一套数据通路串起来。",
    ],
    "points": [
        {"term": "运算器", "en": "arithmetic unit", "say": "做算术和逻辑运算的部件，今天 CPU 里的 ALU 就是它。"},
        {"term": "控制器", "en": "control unit", "say": "发出控制信号，指挥各部件按指令顺序干活的部件。"},
        {"term": "存储器", "en": "memory", "say": "按地址存放程序和数据，控制器给它地址来取指令。"},
        {"term": "输入输出设备", "en": "I/O equipment", "say": "键盘、显示器这类与外界交换数据和结果的设备。"},
    ],
    "pitfall": "数据信号和控制信号方向不同，别把两种箭头看成同一条线。",
    "quiz": [
        {"q": "在冯·诺伊曼机体系里，负责“发出控制信号、指挥其他部件”的是哪个？",
         "type": "choice",
         "options": ["A. 运算器", "B. 控制器", "C. 存储器", "D. 输入设备"],
         "answer": "B",
         "why": "控制信号都从控制器发出；运算器只做运算，存储器只存不指挥。"},
        {"q": "图中控制器与存储器之间标着“地址”“指令”，这说明什么？",
         "type": "choice",
         "options": ["A. 存储器自己会做运算", "B. 控制器按地址从存储器取出指令",
                     "C. 输入设备直接控制存储器", "D. 运算器负责保存程序"],
         "answer": "B",
         "why": "控制器给地址、存储器交出指令，这正是存储程序机器的取指过程。"},
        {"q": "冯·诺伊曼机体系里，负责把结果送出去的是____设备。",
         "type": "fill", "options": [], "answer": "输出",
         "why": "五大部件中输出设备管输出，输入设备管送数据进来。"},
    ],
    "light": False,
})

# ---------------- 37 ----------------
PAGES.append({
    "page": 37,
    "topic": "存储程序思想",
    "en": "VON NEUMANN MODEL",
    "one_line": "程序和数据在逻辑上一样，所以程序也该存进内存。",
    "explain": [
        "冯·诺伊曼的判断是：程序和数据在逻辑上是同一种东西，既然数据能存在内存里，程序也应该存进内存。",
        "这就是存储程序（stored program）：机器不再靠拨开关告诉它怎么算，而是从内存里取指令，一条一条执行下去。",
        "今天的内存同时放着程序和它对应的数据，两者在内存里都是二进制模式——一串 0 和 1。至于哪段是程序，看你把它当什么用。",
    ],
    "points": [
        {"term": "存储程序", "en": "stored program", "say": "程序和数据一起放在内存里，CPU 按地址取指令执行。"},
        {"term": "二进制模式", "en": "binary pattern", "say": "内存里所有内容都是 0 和 1 组成的序列，程序也不例外。"},
        {"term": "逻辑上相同", "en": "logically the same", "say": "程序和数据的本质都是比特串，区别只在你怎么解释它。"},
    ],
    "pitfall": "内存里分不出“这是程序、那是数据”，只能靠用途区分。",
    "quiz": [
        {"q": "冯·诺伊曼认为程序应该存进内存，理由是什么？",
         "type": "choice",
         "options": ["A. 内存比纸带便宜", "B. 程序和数据在逻辑上是同一种东西",
                     "C. 内存速度比 CPU 更快", "D. 这样就不需要输入设备"],
         "answer": "B",
         "why": "理由是“程序和数据在逻辑上相同”，其余三项页面上都没有依据。"},
        {"q": "按这页说法，现代计算机的内存里存放的是？",
         "type": "choice",
         "options": ["A. 只有数据", "B. 只有程序", "C. 程序和它对应的数据", "D. 只有二进制指令"],
         "answer": "C",
         "why": "原文说内存同时装着程序和它对应的数据，两者都在里面。"},
        {"q": "内存里的二进制模式，指的是一串只用 0 和____组成的序列。",
         "type": "fill", "options": [], "answer": "1",
         "why": "原页括注 a sequence of 0s and 1s，即 0 和 1 组成的序列。"},
    ],
    "light": False,
})

# ---------------- 38 ----------------
PAGES.append({
    "page": 38,
    "topic": "结构图看懂 CPU",
    "en": "Structure of von Neumann machine",
    "one_line": "内存存程序和数，ALU 负责算，控制器解释指令，I/O 进出。",
    "explain": [
        "这张结构图把冯·诺伊曼机拆成四块：主存（Main Memory）、CPU、I/O 设备。其中 CPU 又分成 ALU 和控制器两部分。",
        "主存负责存程序和数据；ALU（算术逻辑单元）对二进制数据做运算；控制器从内存里取出指令、解释它，再指挥各部执行。",
        "输入输出设备由控制器操作。注意图上 CPU 是一个虚线框，把 ALU 和控制器圈在一起——这就是今天 CPU 的雏形。",
    ],
    "points": [
        {"term": "CPU", "en": "Central Processing Unit", "say": "中央处理单元，包含 ALU 和控制器，是机器的“大脑”。"},
        {"term": "ALU", "en": "Arithmetic-Logic Unit", "say": "算术逻辑单元，对二进制数据做加减和与或非等运算。"},
        {"term": "控制器", "en": "control unit", "say": "从内存取指令、解释指令并指挥执行，不给数据做运算。"},
        {"term": "I/O 设备", "en": "I/O equipment", "say": "输入输出设备，由控制器操作，负责和外界交换信息。"},
    ],
    "pitfall": "CPU 只包含 ALU 和控制器，不包括主存。",
    "quiz": [
        {"q": "按这张结构图，CPU 由哪两部分组成？",
         "type": "choice",
         "options": ["A. 主存和 ALU", "B. ALU 和控制器",
                     "C. 控制器和 I/O 设备", "D. 主存和控制器"],
         "answer": "B",
         "why": "图中虚线框只圈住了 ALU 和 Program Control Unit，主存和 I/O 都在框外。"},
        {"q": "图中“Control unit interpreting instructions from memory and executing”描述的是？",
         "type": "choice",
         "options": ["A. 主存负责存程序和数据", "B. 控制器从内存取指令、解释并执行",
                     "C. ALU 对二进制数据做运算", "D. I/O 设备输出结果"],
         "answer": "B",
         "why": "关键词是 interpreting instructions：取指令并解释执行是控制器的事。"},
        {"q": "冯·诺伊曼机中，对二进制数据进行运算的部件，英文缩写是____。",
         "type": "fill", "options": [], "answer": "ALU",
         "why": "图中标的是 Arithmetic-Logic Unit (CA)，简称 ALU，负责运算。"},
    ],
    "light": False,
})


def check(data):
    problems = []
    for d in data:
        p = d["page"]
        need = ["page", "topic", "en", "one_line", "explain", "points", "pitfall", "quiz", "light"]
        for k in need:
            if k not in d:
                problems.append(f"p{p} 缺字段 {k}")
        if len(d["topic"]) > 12:
            problems.append(f"p{p} topic 超长 {len(d['topic'])}")
        if len(d["one_line"]) > 34:
            problems.append(f"p{p} one_line 超长 {len(d['one_line'])}")
        if not (2 <= len(d["explain"]) <= 3):
            problems.append(f"p{p} explain 段数 {len(d['explain'])}")
        for i, para in enumerate(d["explain"], 1):
            if not (40 <= len(para) <= 85):
                problems.append(f"p{p} explain[{i}] 字数 {len(para)}")
        if not (2 <= len(d["points"]) <= 4):
            problems.append(f"p{p} points 条数 {len(d['points'])}")
        for i, pt in enumerate(d["points"], 1):
            if len(pt["say"]) > 45:
                problems.append(f"p{p} points[{i}] say 超长 {len(pt['say'])}")
            if "term" not in pt or "en" not in pt or "say" not in pt:
                problems.append(f"p{p} points[{i}] 字段不全")
        if len(d["pitfall"]) > 40:
            problems.append(f"p{p} pitfall 超长 {len(d['pitfall'])}")
        n = len(d["quiz"])
        lo, hi = (1, 1) if d["light"] else (2, 3)
        if not (lo <= n <= hi):
            problems.append(f"p{p} quiz 题数 {n} 不合要求")
        for i, q in enumerate(d["quiz"], 1):
            for k in ["q", "type", "options", "answer", "why"]:
                if k not in q:
                    problems.append(f"p{p} quiz[{i}] 缺 {k}")
            if q["type"] == "choice":
                if len(q["options"]) != 4:
                    problems.append(f"p{p} quiz[{i}] 选项数 {len(q['options'])}")
                if q["answer"] not in ("A", "B", "C", "D"):
                    problems.append(f"p{p} quiz[{i}] 答案 {q['answer']}")
            if q["type"] == "fill":
                if "____" not in q["q"]:
                    problems.append(f"p{p} quiz[{i}] 填空缺占位符")
                if not (1 <= len(q["answer"]) <= 3):
                    problems.append(f"p{p} quiz[{i}] 填空答案长度 {len(q['answer'])}")
            if len(q["why"]) > 50:
                problems.append(f"p{p} quiz[{i}] why 超长 {len(q['why'])}")
    return problems


def main():
    data = sorted(PAGES, key=lambda x: x["page"])
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    with open(OUT_FILE, "r", encoding="utf-8") as f:
        loaded = json.load(f)

    print("读回成功，共 %d 页：%s" % (len(loaded), [d["page"] for d in loaded]))
    print("-" * 92)
    for d in loaded:
        ex = " / ".join(str(len(x)) for x in d["explain"])
        print("p%-3d %-12s light=%-5s one_line=%2d  explain=%s  points=%d  quiz=%d  pitfall=%d"
              % (d["page"], d["topic"], d["light"], len(d["one_line"]), ex,
                 len(d["points"]), len(d["quiz"]), len(d["pitfall"])))
    print("-" * 92)
    probs = check(loaded)
    if probs:
        print("发现 %d 个问题：" % len(probs))
        for p in probs:
            print("  -", p)
    else:
        print("自检通过：字数、字段、题数全部符合 SPEC。")
    total = sum(len(d["one_line"]) + sum(len(x) for x in d["explain"]) for d in loaded)
    print("正文字数合计（one_line + explain）：%d" % total)


if __name__ == "__main__":
    main()
