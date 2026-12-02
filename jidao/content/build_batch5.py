# -*- coding: utf-8 -*-
"""生成 batch5.json（第 51~63 页讲解文案）并做字段/字数校验。"""
import json
import os

OUT_DIR = r"C:\Users\li091\Documents\deepseek-harness\default-workspace\jidao\content"
OUT_FILE = os.path.join(OUT_DIR, "batch5.json")

pages = []

# ---------- 51 制造业 ----------
pages.append({
    "page": 51,
    "topic": "计算机进入制造业",
    "en": "CAD / CAM / CIMS",
    "one_line": "制造业是计算机最早落地的地方，靠CAD、CAM、CIMS三件套。",
    "explain": [
        "CAD是计算机辅助设计，用软件画图、建模、改方案，把绘图板换成屏幕；CAM是计算机辅助制造，把设计数据直接变成机床的加工指令。",
        "CIMS是计算机集成制造系统，把设计、制造、管理连成一条线，让订单从下单到出厂都在同一套系统里流转。",
        "这三样说明计算机不只是算数工具：它能把一个行业的生产方式整体重写，后面讲的计算金融、计算社会科学是同一套逻辑。",
    ],
    "points": [
        {"term": "计算机辅助设计", "en": "CAD", "say": "用软件画图建模改方案，把绘图板换成屏幕，改一处全图跟着更新。"},
        {"term": "计算机辅助制造", "en": "CAM", "say": "把设计数据直接翻译成机床指令，让机器按图自动加工零件。"},
        {"term": "计算机集成制造系统", "en": "CIMS", "say": "把设计、制造、管理连成一条流水线，订单全程由一套系统调度。"},
    ],
    "pitfall": "CAD只管“设计”，CAM才管“造”，两者别混。",
    "quiz": [
        {"q": "把设计数据变成机床加工指令的技术是哪一项？", "type": "choice",
         "options": ["A. CAD", "B. CAM", "C. CIMS", "D. CPU"], "answer": "B",
         "why": "CAM是计算机辅助制造，负责把图纸变成加工指令；CAD只管设计。"},
        {"q": "CIMS（计算机集成制造系统）最核心的作用是什么？", "type": "choice",
         "options": ["A. 让单台机床转得更快", "B. 把设计、制造、管理连成一个整体",
                     "C. 替工程师想产品创意", "D. 只负责财务记账"], "answer": "B",
         "why": "集成指的是打通各环节的信息，不是单点提速度。"},
        {"q": "制造业里负责“画图建模”的那一环是____（填英文缩写）。", "type": "fill",
         "options": [], "answer": "CAD",
         "why": "CAD即计算机辅助设计，核心是把设计环节搬到软件里。"},
    ],
    "light": False,
})

# ---------- 52 计算神经学 ----------
pages.append({
    "page": 52,
    "topic": "计算神经学",
    "en": "Computational Neuroscience",
    "one_line": "用计算机建模型，反过来弄清大脑怎么处理信息。",
    "explain": [
        "计算神经科学（Computational Neuroscience）是近年兴起的交叉学科，它把大脑活动建成计算模型，用计算机模拟脑如何处理信息。",
        "它的最终目的是说清脑怎样用电信号和化学信号表达、处理信息，并在结构上仿真大脑，研究模型里的变量和数据。",
        "注意它和“造一个会思考的机器”不是一回事：这里是把计算当工具去研究脑，研究对象始终是脑，不是计算机。",
    ],
    "points": [
        {"term": "计算神经科学", "en": "Computational Neuroscience",
         "say": "以数学为基础、以计算机为工具，把大脑活动建成可计算、可仿真的模型。"},
        {"term": "电信号与化学信号", "en": "electrical / chemical signals",
         "say": "幻灯片说这是脑用来表达和处理信息的载体，也是本学科要解释的核心。"},
        {"term": "模型与仿真", "en": "model & simulation",
         "say": "把脑活动写成变量和数据，在计算机里跑起来，再和真实脑数据对照。"},
    ],
    "pitfall": "它研究的是“脑怎么算”，不是“机器有没有意识”。",
    "quiz": [
        {"q": "这页说的“最终目的”更接近哪一项？", "type": "choice",
         "options": ["A. 造出比人脑更快的芯片", "B. 阐明脑如何用电信号和化学信号处理信息",
                     "C. 用计算机替代医生诊断", "D. 做出会考试的程序"], "answer": "B",
         "why": "幻灯片原文的最终目的就是阐明信号层面的信息表达与处理，并建模仿真。"},
        {"q": "这门学科把计算机当什么用？", "type": "choice",
         "options": ["A. 被研究的对象", "B. 研究脑的工具", "C. 脑的替代品", "D. 药物试验对象"],
         "answer": "B",
         "why": "原文是“以计算机为工具”，研究对象是脑，计算机只是手段。"},
        {"q": "计算神经科学以____方法为基础，以计算机为工具。（填两个字）", "type": "fill",
         "options": [], "answer": "数学",
         "why": "原文“以数学方法为基础，以计算机为工具”，两者缺一不可。"},
    ],
    "light": False,
})

# ---------- 53 计算金融 ----------
pages.append({
    "page": 53,
    "topic": "计算金融",
    "en": "Computational Finance",
    "one_line": "建模、写算法上机算、回到实务，三步走完才算解决。",
    "explain": [
        "计算金融（Computational Finance）是随计算机技术发展形成的新学科，由物理学、数学、计算机科学与金融学交叉而来，用计算手段解决金融问题。",
        "它固定走三步：先数学建模，再设计计算方案（也就是算法）、编程上机跑出数值结果，最后把数值与理论分析、实务结合给出答案。",
        "为什么金融离不开它？利率、期权价格这类问题手算不出来，只能先写方程，再让计算机反复试算，最后才谈得上决策。",
    ],
    "points": [
        {"term": "计算金融", "en": "Computational Finance",
         "say": "物理学、数学、计算机科学与金融学交叉的新学科，用计算手段解决金融问题。"},
        {"term": "三个环节", "en": "modeling → algorithm → answer",
         "say": "数学建模、设计算法上机算、结合理论实务给答案，三步缺一不可。"},
        {"term": "算法", "en": "algorithm",
         "say": "幻灯片把它解释为“设计计算方案”，即让计算机一步步算出结果的办法。"},
    ],
    "pitfall": "算出数值不等于结束，还得回到实际问题解释它。",
    "quiz": [
        {"q": "按这页的三个环节，算出数值结果之后还要做什么？", "type": "choice",
         "options": ["A. 直接当成最终答案", "B. 与理论分析、实务结合给出答案或修正模型",
                     "C. 立刻换一台更快的计算机", "D. 把数据全部删掉重来"], "answer": "B",
         "why": "第三个环节是把数值结果和理论、实务对上，必要时反过来改模型。"},
        {"q": "计算金融主要由哪几门学科交叉而来？", "type": "choice",
         "options": ["A. 物理、数学、计算机科学、金融学", "B. 化学、生物、医学、金融学",
                     "C. 法律、历史、经济、计算机", "D. 数学、艺术、管理、计算机"], "answer": "A",
         "why": "幻灯片列出的是物理学、数学、计算机科学与金融学四者交叉。"},
        {"q": "第二个环节里“设计计算方案”，简称就是设计____。", "type": "fill",
         "options": [], "answer": "算法",
         "why": "幻灯片括号里写明“设计计算方案（简称算法）”。"},
    ],
    "light": False,
})

# ---------- 54 计算社会科学 ----------
pages.append({
    "page": 54,
    "topic": "计算社会科学",
    "en": "Computational Social Science",
    "one_line": "计算思维搬进人文社科，核心是数据挖掘与机器学习。",
    "explain": [
        "计算社会科学讲的主要是计算社会学：把计算思维与人文关怀融合，为社科研究开辟新路，被视为工程计算、生物生命计算之后的新前沿。",
        "它的核心因素不是算力，而是计算思维的渗透；核心技术在幻灯片上点得很明确——数据挖掘与机器学习，从海量行为数据里找规律。",
        "研究范围概括为主体性、条件性和交互性三条主线，说白了就是研究人本身、人所处的条件，以及人和人之间的互动关系。",
    ],
    "points": [
        {"term": "计算社会学", "en": "computational sociology",
         "say": "计算思维与人文社科融合的产物，核心是让计算思维渗透进社会研究。"},
        {"term": "数据挖掘与机器学习", "en": "data mining & machine learning",
         "say": "这页点明的两项核心技术：从数据里挖规律，让模型自己学会规律。"},
        {"term": "三条主线", "en": "subjectivity / condition / interaction",
         "say": "研究范围概括为主体性、条件性和交互性因素三条主线。"},
    ],
    "pitfall": "核心是“计算思维的渗透”，不是把电脑搬进文科楼。",
    "quiz": [
        {"q": "这页点明的两项核心技术是什么？", "type": "choice",
         "options": ["A. 数据挖掘与机器学习", "B. 芯片设计与制造", "C. 分时操作系统", "D. 汇编语言翻译"],
         "answer": "A",
         "why": "幻灯片“核心技术”一栏写的就是数据挖掘与机器学习。"},
        {"q": "研究范围被概括为哪三条主线？", "type": "choice",
         "options": ["A. 主体性、条件性、交互性", "B. 输入、处理、输出",
                     "C. 硬件、软件、网络", "D. 设计、制造、管理"], "answer": "A",
         "why": "原文是“概括为主体性、条件性和交互性因素三条主线”。"},
        {"q": "为什么说它的核心因素是计算思维的渗透？", "type": "short",
         "options": [], "answer": "因为它是用计算的方式提出和验证社会问题，而不只是用电脑存资料。",
         "why": "工具只是外壳，思维方式才是它区别于传统社会学的关键。"},
    ],
    "light": False,
})

# ---------- 55 元器件发展 ----------
pages.append({
    "page": 55,
    "topic": "元器件越做越小",
    "en": "Vacuum tube → Transistor → IC → VLSI",
    "one_line": "从电子管到VLSI，元件越做越小，机器越算越快。",
    "explain": [
        "这页按“能表示、能自动存储、能自动执行”三个角度回顾元器件：最早是电子管，它能自动控制0和1的变化；接着是晶体管。",
        "再往后是集成电路，把许多元件做在同一块芯片上，能自动实现一定变换；最后是超大规模集成电路VLSI，集成度到了最高的那一档。",
        "结果就是右边那五条同向变化：体积更小、可靠性更高、电路规模更大、速度更快、功能更强，今天手机能握在手里就是这条线的终点。",
    ],
    "points": [
        {"term": "电子管", "en": "vacuum tube",
         "say": "最早的自动计算元件，能自动控制0和1的变化，但体积大、易坏、费电。"},
        {"term": "晶体管", "en": "transistor",
         "say": "取代电子管的元件，体积小、可靠性高、耗电少，是集成电路的基础。"},
        {"term": "集成电路", "en": "integrated circuit",
         "say": "把许多元件做在同一块芯片上，可自动实现一定变换的元件。"},
        {"term": "超大规模集成电路", "en": "VLSI",
         "say": "集成度最高的那一档，一块芯片上集成海量元件，速度快、体积小。"},
    ],
    "pitfall": "顺序别记反：电子管→晶体管→集成电路→VLSI。",
    "quiz": [
        {"q": "按这页的箭头，元器件发展顺序正确的是？", "type": "choice",
         "options": ["A. 晶体管→电子管→集成电路→VLSI", "B. 电子管→晶体管→集成电路→VLSI",
                     "C. 集成电路→电子管→晶体管→VLSI", "D. 电子管→集成电路→晶体管→VLSI"],
         "answer": "B",
         "why": "箭头从左到右正是电子管、晶体管、集成电路、VLSI 四级。"},
        {"q": "VLSI 的中文含义是？", "type": "choice",
         "options": ["A. 超大规模集成电路", "B. 超导逻辑开关", "C. 可变长指令集", "D. 虚拟存储接口"],
         "answer": "A",
         "why": "Very Large Scale Integration，幻灯片标注为超大规模集成电路。"},
        {"q": "把许多元件做在同一块芯片上的器件叫____电路。", "type": "fill",
         "options": [], "answer": "集成",
         "why": "集成电路的“集成”就是把大量元件做在一小块硅片上。"},
    ],
    "light": False,
})

# ---------- 56 新型计算机 ----------
pages.append({
    "page": 56,
    "topic": "四类新型计算机",
    "en": "DNA / Quantum / Optical / Nano Computers",
    "one_line": "除了硅芯片，还有DNA、量子、光、纳米四条新路。",
    "explain": [
        "这页列了四类新型计算机：DNA计算机、量子计算机、光计算机、纳米计算机，它们的共同点是换掉“硅芯片加电信号”这套老底子。",
        "名字其实就是介质：DNA计算机用生物分子，量子计算机用量子态，光计算机用光子代替电子，纳米计算机把器件缩到纳米尺度。",
        "它们目前大多还在实验室阶段，方向却很明确——当硅芯片逼近物理极限，就换一种介质继续把计算往下做。",
    ],
    "points": [
        {"term": "DNA计算机", "en": "DNA computing",
         "say": "用生物大分子DNA做存储和运算，靠生化反应一次并行处理大量组合。"},
        {"term": "量子计算机", "en": "quantum computer",
         "say": "用量子比特的叠加与纠缠运算，能同时展开大量可能状态。"},
        {"term": "光计算机", "en": "optical computer",
         "say": "用光子代替电子来传递和运算，速度快、并行度高、抗电磁干扰。"},
        {"term": "纳米计算机", "en": "nanocomputer",
         "say": "把器件尺寸缩到纳米量级，用分子甚至原子充当开关。"},
    ],
    "pitfall": "这四类多数还在研究阶段，不是已经普及的产品。",
    "quiz": [
        {"q": "下列哪一项不属于这页列出的新型计算机？", "type": "choice",
         "options": ["A. DNA计算机", "B. 量子计算机", "C. 光计算机", "D. 分时计算机"],
         "answer": "D",
         "why": "分时是操作系统的使用方式，不是一种新的计算介质。"},
        {"q": "这四类新型计算机的共同思路是？", "type": "choice",
         "options": ["A. 继续提高硅芯片主频", "B. 换存储与运算的介质，突破硅的物理极限",
                     "C. 把多台电脑连成一台", "D. 减少外设数量降低成本"], "answer": "B",
         "why": "四者的差别在介质，共同点都是绕开硅芯片这条老路。"},
    ],
    "light": False,
})

# ---------- 57 第一代软件 1951-1959 ----------
pages.append({
    "page": 57,
    "topic": "第一代：机器语言",
    "en": "Machine Language & Assembly Language",
    "one_line": "第一代（1951-1959）：机器语言打底，汇编语言登场。",
    "explain": [
        "第一代软件（1951-1959）的程序是用二进制0和1写的机器语言（machine language）：机器直接认得，人写起来极痛苦。",
        "汇编语言（assembly language）随后出现，用助记符代替0和1，再由翻译器翻成机器语言，程序员不必再背二进制编码。",
        "程序员也随之分成两拨：系统程序员写汇编器这类工具，应用程序员拿汇编语言去解题，工具和使用者从此分了家。",
    ],
    "points": [
        {"term": "机器语言", "en": "machine language",
         "say": "用二进制0和1写的程序，机器能直接执行，人却几乎无法阅读和修改。"},
        {"term": "汇编语言", "en": "assembly language",
         "say": "用助记符表示指令，再由翻译器转成机器语言，比0和1好写得多。"},
        {"term": "翻译器", "en": "translator (assembler)",
         "say": "系统程序员写的汇编器，专门把助记符程序翻成机器语言。"},
        {"term": "程序员分工", "en": "application / systems programmers",
         "say": "应用程序员用语言解题，系统程序员造工具，两类人从此分开。"},
    ],
    "pitfall": "汇编语言不是机器语言，必须经翻译器才能执行。",
    "quiz": [
        {"q": "第一代里汇编语言的出现解决了什么问题？", "type": "choice",
         "options": ["A. 让程序不再需要翻译", "B. 用助记符代替0和1，不必直接背二进制",
                     "C. 让程序可以跨平台运行", "D. 把程序自动变成数据库"], "answer": "B",
         "why": "幻灯片说汇编程序用助记符写，再由翻译器转成机器语言。"},
        {"q": "按这页，谁负责写汇编器（assembler）？", "type": "choice",
         "options": ["A. 应用程序员", "B. 系统程序员", "C. 最终用户", "D. 硬件厂商"],
         "answer": "B",
         "why": "图注写明汇编器由系统程序员编写，应用程序员只负责使用它。"},
        {"q": "系统程序员写的____器，负责把汇编语言翻成机器语言。", "type": "fill",
         "options": [], "answer": "汇编",
         "why": "它的名字就叫汇编器，也就是幻灯片里的 translator。"},
    ],
    "light": False,
})

# ---------- 58 第一代软件 ----------
pages.append({
    "page": 58,
    "topic": "第一代软件的样子",
    "en": "First Generation Software",
    "one_line": "机器语言写、后期加汇编、一个人包一个项目。",
    "explain": [
        "第一代软件有三个特征：用机器语言编写；在这个时代的末期出现了汇编语言；开发方式是个体化的，一个人从头写到尾。",
        "幻灯片用算2+6做对照：机器语言是三行0和1（1011000000000110……），汇编语言是 MOV AL,6、ADD AL,2、MOV #5,AL 三行。",
        "这组对照想让你体会：同样是加法，机器语言几乎没法读，汇编语言至少能看出“装入6、加2、存回”这几步意思。",
    ],
    "points": [
        {"term": "机器语言程序", "en": "machine code",
         "say": "全是二进制串，算2+6要写三行0和1，机器能跑但人很难看懂。"},
        {"term": "汇编语言程序", "en": "assembly code",
         "say": "用MOV、ADD等助记符，同样算2+6只需三行，可读性大幅提升。"},
        {"term": "个体化开发", "en": "individual development",
         "say": "这个阶段没有团队和流程，一个程序员独立完成整个软件。"},
    ],
    "pitfall": "别以为第一代只有机器语言，末期已出现汇编语言。",
    "quiz": [
        {"q": "这页用“计算2+6”的两种写法想说明什么？", "type": "choice",
         "options": ["A. 汇编语言算得更快", "B. 汇编语言比机器语言易读易写，但本质仍是同一件事",
                     "C. 机器语言不需要寄存器", "D. 加法只能用机器语言写"], "answer": "B",
         "why": "同一个加法两种表达，差别在读写的难易，不在运算能力。"},
        {"q": "第一代软件的开发方式是？", "type": "choice",
         "options": ["A. 软件作坊分工协作", "B. 个体化开发，一人包一个软件",
                     "C. 软件工程化管理", "D. 数据库统一管理"], "answer": "B",
         "why": "作坊和工程化是后面第三代的说法，第一代是个体化开发。"},
        {"q": "汇编语言用MOV、ADD这类____符代替二进制指令。", "type": "fill",
         "options": [], "answer": "助记",
         "why": "助记符（mnemonics）正是汇编语言可读性的来源。"},
    ],
    "light": False,
})

# ---------- 59 第二代 1959-1965 ----------
pages.append({
    "page": 59,
    "topic": "第二代：高级语言",
    "en": "High-level Languages",
    "one_line": "第二代（1959-1965）：Fortran等高级语言登场。",
    "explain": [
        "第二代（1959-1965）的标志是高级语言（high-level language）：语句写得像英语，Fortran、COBOL、Lisp 是这一代的代表。",
        "右边那张套娃图是本页重点：机器语言在最里层，外面是汇编语言，最外层是高级语言，一层比一层远离硬件、一层比一层好写。",
        "分工也固定下来了：系统程序员写高级语言的翻译器，应用程序员用高级语言解题；越往外层人越省力，机器则要多做翻译。",
    ],
    "points": [
        {"term": "高级语言", "en": "high-level language",
         "say": "语句接近英语和数学写法，如Fortran、COBOL、Lisp，人写起来省力。"},
        {"term": "翻译器", "en": "translator",
         "say": "系统程序员为高级语言写的翻译程序，把高级语句变成机器可执行的指令。"},
        {"term": "套娃式分层", "en": "layers",
         "say": "机器语言在最内层，汇编语言包一层，高级语言在最外层，越外越好写。"},
    ],
    "pitfall": "高级语言不是“更高级的机器”，它仍要靠翻译器落地。",
    "quiz": [
        {"q": "这页的套娃圆环，从内到外依次是？", "type": "choice",
         "options": ["A. 高级语言→汇编语言→机器语言", "B. 机器语言→汇编语言→高级语言",
                     "C. 汇编语言→机器语言→高级语言", "D. 机器语言→高级语言→汇编语言"],
         "answer": "B",
         "why": "内层最贴近机器，外层加的是更容易写的语言。"},
        {"q": "下列哪一项不是这页提到的高级语言？", "type": "choice",
         "options": ["A. Fortran", "B. COBOL", "C. Lisp", "D. ASCII"], "answer": "D",
         "why": "ASCII是字符编码标准，不是编程语言。"},
        {"q": "系统程序员写的程序，专门把高级语言翻成机器语言，它叫____器。", "type": "fill",
         "options": [], "answer": "翻译",
         "why": "这类程序统称翻译器（translator），是系统程序员写给应用程序员用的。"},
    ],
    "light": False,
})

# ---------- 60 第二代软件 ----------
pages.append({
    "page": 60,
    "topic": "第二代软件的特征",
    "en": "Second Generation Software",
    "one_line": "高级语言写程序，软件=程序，接着就撞上软件危机。",
    "explain": [
        "第二代软件用高级程序设计语言编写，这时人们把“软件”直接等同于“程序”，开发仍是个体化的，一个人包一个系统。",
        "问题随之爆发：规模一大，个体开发就压不住进度、成本和错误，这就是软件危机（software crisis）这个名字的由来。",
        "同时也出现了装入程序这类系统软件，说明大家开始意识到：除了业务程序，还得有程序专门负责管机器本身。",
    ],
    "points": [
        {"term": "软件等于程序", "en": "software = program",
         "say": "这一代的认识：软件就是那段代码，还没把文档、流程算进软件。"},
        {"term": "个体化开发", "en": "individual development",
         "say": "延续上一代的做法，一人负责整个软件，规模一大就失控。"},
        {"term": "软件危机", "en": "software crisis",
         "say": "软件越做越大，进度、成本、质量全面失控，靠个人硬扛解决不了。"},
        {"term": "系统软件", "en": "systems software",
         "say": "装入程序等支撑程序开始出现，专门负责把程序装进内存并运行。"},
    ],
    "pitfall": "“软件=程序”是这一代的局限，不是今天的定义。",
    "quiz": [
        {"q": "这页说的“软件危机”具体指什么？", "type": "choice",
         "options": ["A. 计算机硬件不够用", "B. 软件规模变大后进度、成本、质量失控",
                     "C. 高级语言太难学", "D. 程序员人数太少"], "answer": "B",
         "why": "危机来自个体化开发撑不住规模，不是硬件或语言本身的问题。"},
        {"q": "这页说第二代对“软件”的理解是？", "type": "choice",
         "options": ["A. 软件等于程序", "B. 软件等于程序加文档加流程",
                     "C. 软件是硬件的一部分", "D. 软件就是数据"], "answer": "A",
         "why": "幻灯片明确写“软件=程序”，这正是后来软件危机的根源之一。"},
        {"q": "第二代出现的____程序，负责把程序装入内存运行。", "type": "fill",
         "options": [], "answer": "装入",
         "why": "原文“出现了装入程序等系统软件”，装入程序是早期系统软件代表。"},
    ],
    "light": False,
})

# ---------- 61 第三代 1965-1971 系统软件 ----------
pages.append({
    "page": 61,
    "topic": "第三代：系统软件",
    "en": "Systems Software",
    "one_line": "第三代（1965-1971）的主角是系统软件和操作系统。",
    "explain": [
        "第三代（1965-1971）的关键词是系统软件（systems software）：实用程序、语言翻译器，还有操作系统。",
        "操作系统干的事，幻灯片说得很直白：决定哪些程序运行、什么时候运行。它是资源的调度员，不是某一个具体应用。",
        "另一半变化是用户与硬件被隔开了：程序员写的程序给不懂编程的普通人用，普通人不必再直接面对机器。",
    ],
    "points": [
        {"term": "系统软件", "en": "systems software",
         "say": "服务机器和其他程序的软件，包括实用程序、语言翻译器和操作系统。"},
        {"term": "实用程序", "en": "utility programs",
         "say": "拷贝、排序、格式化这类日常小工具，让机器更好用。"},
        {"term": "操作系统", "en": "operating system",
         "say": "决定哪些程序运行、什么时候运行，是硬件资源的调度者。"},
        {"term": "用户与硬件分离", "en": "separation between users and hardware",
         "say": "程序写给非程序员用，普通人不必懂机器内部也能上机。"},
    ],
    "pitfall": "操作系统不是应用软件，它管的是“谁运行、何时运行”。",
    "quiz": [
        {"q": "按这页，操作系统的主要职责是？", "type": "choice",
         "options": ["A. 帮用户写业务程序", "B. 决定哪些程序运行、什么时候运行",
                     "C. 把高级语言翻译成机器语言", "D. 直接制造芯片"], "answer": "B",
         "why": "原文是“决定哪些程序运行、何时运行”，翻译和写业务都不归它管。"},
        {"q": "“用户与硬件分离”指的是？", "type": "choice",
         "options": ["A. 用户不能再用计算机", "B. 普通人通过程序使用计算机，不必直接操作硬件",
                     "C. 硬件不再需要操作系统", "D. 程序员不再写程序"], "answer": "B",
         "why": "隔一层是为了让不懂机器的人也能用，不是把人挡在外面。"},
        {"q": "语言翻译器和实用程序都属于____软件。", "type": "fill",
         "options": [], "answer": "系统",
         "why": "这页把它们都归在 Systems Software 之下。"},
    ],
    "light": False,
})

# ---------- 62 第三代 分层全景图（倒置图片页） ----------
pages.append({
    "page": 62,
    "topic": "软件分层全景图",
    "en": "Layers of Software",
    "one_line": "五层套娃：应用包→系统软件→高级语言→汇编→机器语言。",
    "explain": [
        "这页只有一张图（图片方向是倒的）：从外到内五个圈依次是应用软件包、系统软件、高级语言、汇编语言、机器语言。",
        "越往外越贴近人，越往里越贴近机器；每一层都靠里面那层撑着，最里面的机器语言是机器唯一能直接执行的形式。",
        "这张图要会用：以后见到任何一个新软件，先判断它在第几层，就知道它是给用户用、给机器用，还是给程序员用。",
    ],
    "points": [
        {"term": "应用软件包", "en": "application packages",
         "say": "最外层，直接给普通用户解决问题，如办公、浏览器这类成品软件。"},
        {"term": "系统软件", "en": "systems software",
         "say": "第二层，含操作系统与各类工具，支撑上层软件并管理硬件。"},
        {"term": "语言三层", "en": "high-level / assembly / machine",
         "say": "最里面三层是高级语言、汇编语言、机器语言，由外向内逐层翻译。"},
    ],
    "pitfall": "圈的大小代表离人远近，不代表重要性高低。",
    "quiz": [
        {"q": "这张套娃图最里层（最核心）是什么？", "type": "choice",
         "options": ["A. 应用软件包", "B. 系统软件", "C. 高级语言", "D. 机器语言"],
         "answer": "D",
         "why": "最里层是机器语言，其他语言最终都要翻成它才能执行。"},
    ],
    "light": True,
})

# ---------- 63 第三代软件 ----------
pages.append({
    "page": 63,
    "topic": "第三代软件的特征",
    "en": "Third Generation Software",
    "one_line": "分时操作系统、软件作坊、软件工程、数据库一起来了。",
    "explain": [
        "第三代软件出现了分时操作系统：一台机器轮流给多个用户用，每人占一小段时间片，用起来像各自独占一台机器。",
        "开发方式从软件作坊走向软件工程：用工程化方法管理软件开发，结构化程序设计与软件开发成为主流写法。",
        "还出现了数据库技术以及统一管理数据的软件系统，数据终于从各个程序里独立出来，交给专门的系统统一管。",
    ],
    "points": [
        {"term": "分时操作系统", "en": "time-sharing OS",
         "say": "把CPU时间切片轮流分给多个用户，多人同用一台机器而互不干等。"},
        {"term": "软件作坊", "en": "software workshop",
         "say": "第三代初期的开发形态，像手工作坊那样按项目临时组队干活。"},
        {"term": "软件工程", "en": "software engineering",
         "say": "用工程化方法管理软件开发，讲流程、讲分工、讲可维护。"},
        {"term": "数据库技术", "en": "database",
         "say": "出现统一管理数据的软件系统，数据不再散落在各个程序里。"},
    ],
    "pitfall": "分时不是真并行，而是快速轮转，让每人都不觉得在等。",
    "quiz": [
        {"q": "分时操作系统让多个用户同用一台机器，靠的是什么？", "type": "choice",
         "options": ["A. 给每人配一套独立硬件", "B. 把CPU时间切片轮流分配",
                     "C. 给每人装一份操作系统", "D. 让程序运行得更慢"], "answer": "B",
         "why": "分时的关键是时间片轮转，一台机器在一秒内被切成很多小段轮流用。"},
        {"q": "这页哪一项属于“用工程化方法管理软件开发”？", "type": "choice",
         "options": ["A. 软件工程", "B. 软件作坊", "C. 个体化开发", "D. 机器语言编程"],
         "answer": "A",
         "why": "软件工程讲流程、分工与可维护；作坊和个体化都是更早的形态。"},
        {"q": "第三代出现的____技术，让数据由专门的软件系统统一管理。", "type": "fill",
         "options": [], "answer": "数据库",
         "why": "原文“出现数据库技术以及统一管理数据的软件系统”。"},
    ],
    "light": False,
})

# ---------------- 校验 ----------------
LIMITS = {"topic": 12, "one_line": 34, "pitfall": 40, "say": 45, "why": 50}
problems = []

seen = [p["page"] for p in pages]
assert seen == sorted(seen), "页码未升序"
assert len(seen) == len(set(seen)) == 13, f"页码数量异常: {seen}"

for p in pages:
    tag = f"p{p['page']}"
    for k in ("page", "topic", "en", "one_line", "explain", "points",
              "pitfall", "quiz", "light"):
        if k not in p:
            problems.append(f"{tag} 缺字段 {k}")
    if len(p["topic"]) > LIMITS["topic"]:
        problems.append(f"{tag} topic 过长 {len(p['topic'])}")
    if len(p["one_line"]) > LIMITS["one_line"]:
        problems.append(f"{tag} one_line 过长 {len(p['one_line'])}")
    if not (2 <= len(p["explain"]) <= 3):
        problems.append(f"{tag} explain 段数 {len(p['explain'])}")
    for i, para in enumerate(p["explain"], 1):
        if not (40 <= len(para) <= 85):
            problems.append(f"{tag} explain[{i}] 字数 {len(para)} 越界")
    if not (2 <= len(p["points"]) <= 4):
        problems.append(f"{tag} points 条数 {len(p['points'])}")
    for j, pt in enumerate(p["points"], 1):
        if len(pt.get("say", "")) > LIMITS["say"]:
            problems.append(f"{tag} points[{j}] say 过长 {len(pt['say'])}")
        if not pt.get("term") or "en" not in pt:
            problems.append(f"{tag} points[{j}] 缺 term/en")
    if len(p["pitfall"]) > LIMITS["pitfall"]:
        problems.append(f"{tag} pitfall 过长 {len(p['pitfall'])}")
    nq = len(p["quiz"])
    if p["light"]:
        if nq < 1:
            problems.append(f"{tag} light 页缺少 quiz")
    elif not (2 <= nq <= 3):
        problems.append(f"{tag} quiz 题数 {nq}")
    for q in p["quiz"]:
        for k in ("q", "type", "options", "answer", "why"):
            if k not in q:
                problems.append(f"{tag} quiz 缺 {k}")
        if q["type"] == "choice" and len(q["options"]) != 4:
            problems.append(f"{tag} choice 选项数 {len(q['options'])}")
        if q["type"] == "fill" and not (1 <= len(q["answer"]) <= 3):
            problems.append(f"{tag} fill 答案长度 {len(q['answer'])}")
        if len(q["why"]) > LIMITS["why"]:
            problems.append(f"{tag} quiz why 过长 {len(q['why'])}")

os.makedirs(OUT_DIR, exist_ok=True)
with open(OUT_FILE, "w", encoding="utf-8") as f:
    json.dump(pages, f, ensure_ascii=False, indent=2)

# 读回验证
with open(OUT_FILE, "r", encoding="utf-8") as f:
    back = json.load(f)

print("=== json.load 校验 ===")
print("对象数:", len(back), "| 页码:", [p["page"] for p in back])
print()
print("页码 | topic | one_line字数 | explain各段字数 | points | quiz | light")
for p in back:
    print(f'{p["page"]} | {p["topic"]} | {len(p["one_line"])} | '
          f'{[len(x) for x in p["explain"]]} | {len(p["points"])} | {len(p["quiz"])} | {p["light"]}')

print()
if problems:
    print("!!! 有待修正的问题:")
    for x in problems:
        print(" -", x)
else:
    print("全部字段与字数校验通过。")

# 统计总字数
total = sum(len(p["one_line"]) + sum(len(x) for x in p["explain"]) for p in back)
print("正文字数合计:", total, "| 文件大小:", os.path.getsize(OUT_FILE), "bytes")
