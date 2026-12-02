# -*- coding: utf-8 -*-
"""生成 batch6.json（第 64~74 页讲解文案），并做字段/字数自检。"""
import json
import os

OUT_DIR = r"C:\Users\li091\Documents\deepseek-harness\default-workspace\jidao\content"
OUT = os.path.join(OUT_DIR, "batch6.json")

data = [
    {
        "page": 64,
        "topic": "第四代软件",
        "en": "Structured Programming",
        "one_line": "第四代（1971-1989）：结构化语言加办公软件。",
        "explain": [
            "这一页讲 1971 到 1989 年：除了硬件在进步，软件开始分两条路走，一条是给程序员用的语言，一条是给普通用户用的软件。",
            "结构化程序设计（structured programming）要求把程序拆成顺序、选择、循环三种结构，Pascal 和 C++ 是代表语言，代码不再乱跳。",
            "另一条路是电子表格、文字处理、数据库管理系统——它们让不写代码的人也能拿计算机干活，这正是第四代的主题：软件为使用者服务。"
        ],
        "points": [
            {"term": "结构化程序设计", "en": "structured programming", "say": "把程序拆成顺序、分支、循环三种基本结构，不许乱跳。"},
            {"term": "电子表格", "en": "spreadsheets", "say": "行列格子自动算数，改一个数，其余格子跟着重算。"},
            {"term": "数据库管理系统", "en": "database management systems", "say": "专门存、查、改大批数据，像带索引的巨型档案柜。"}
        ],
        "pitfall": "结构化不是把代码排整齐，而是只允许三种基本控制结构。",
        "quiz": [
            {"q": "幻灯片把哪一组语言列为第四代的结构化程序设计语言？",
             "type": "choice",
             "options": ["A. Pascal 和 C++", "B. Fortran 和 COBOL", "C. Java 和 Python", "D. 汇编和机器码"],
             "answer": "A",
             "why": "这一页 Structured Programming 下面只写了 Pascal 和 C++。"},
            {"q": "让普通人自己算账、做表的第四代软件叫____。",
             "type": "fill",
             "options": [],
             "answer": "电子表格",
             "why": "幻灯片写的是 Spreadsheets，即按行列表格做计算、图表的那种软件。"}
        ],
        "light": False
    },
    {
        "page": 65,
        "topic": "第四代软件的特点",
        "en": "",
        "one_line": "图形界面、鼠标、多媒体，电脑从此好用起来。",
        "explain": [
            "这页把第四代软件的好处摊开：操作系统更强，屏幕上有窗口和图标可以用鼠标点，机器能放声音和图像，应用软件也不再只管一件事。",
            "图形用户界面（graphical user interface，GUI）的关键是看见就点：把背命令的负担换掉，这是电脑从专家工具变成家电的一步。",
            "照片里是恩格巴特（Engelbart）博士，幻灯片说他在美国加利福尼亚大学做出了世界第一只鼠标——鼠标就是为点界面而生的。"
        ],
        "points": [
            {"term": "图形用户界面", "en": "GUI", "say": "用窗口、图标、鼠标点着操作，不用背命令。"},
            {"term": "鼠标", "en": "mouse", "say": "幻灯片把世界上第一只鼠标记在恩格巴特名下。"},
            {"term": "多媒体", "en": "multimedia", "say": "一台机器同时处理文字、声音、图像和视频。"}
        ],
        "pitfall": "鼠标不是第四代的硬件指标，它改变的是人与机器的交互方式。",
        "quiz": [
            {"q": "按这一页，第四代软件引入的主要操作方式是什么？",
             "type": "choice",
             "options": ["A. 打孔纸带输入", "B. 在命令行里敲指令", "C. 用鼠标点击图形界面", "D. 语音对话"],
             "answer": "C",
             "why": "幻灯片第二条明确写引入鼠标和点击式图形界面，命令行是更早的交互方式。"},
            {"q": "幻灯片说世界上第一只鼠标是____博士发明的。",
             "type": "fill",
             "options": [],
             "answer": "恩格巴特",
             "why": "图下注释写的是美国加利福尼亚大学的恩格巴特博士发明了世界上第一只鼠标。"},
            {"q": "为什么说图形界面让计算机离普通人更近？",
             "type": "short",
             "options": [],
             "answer": "它把记忆命令换成了看见就能点，操作门槛大幅降低。",
             "why": "答案要落在“交互方式变了”，而不是“屏幕变彩色了”。"}
        ],
        "light": False
    },
    {
        "page": 66,
        "topic": "第五代：1990年至今",
        "en": "Object-Oriented Design / World Wide Web",
        "one_line": "第五代：Windows 称霸，面向对象，万维网普及。",
        "explain": [
            "1990 年到现在：微软的 Windows 和其他微软软件占了市场，写程序改用面向对象（object-oriented）的思路，万维网把全世界连成一张网。",
            "面向对象设计把数据和操作数据的方法捆成一个对象，再按类的层次组织（幻灯片举 Java 为例），像用积木搭东西，而不是从沙子开始烧砖。",
            "最后一条最容易被忽略：今天的使用者不需要计算机知识。会用手机就会用软件，这份“不懂也能用”是前几代一层层抽象攒出来的。"
        ],
        "points": [
            {"term": "面向对象设计", "en": "object-oriented design", "say": "把数据和方法打包成对象，按类分层复用，如 Java。"},
            {"term": "万维网", "en": "World Wide Web", "say": "跑在互联网上的网页系统，让全球通信变简单。"},
            {"term": "微软", "en": "Microsoft", "say": "Windows 和微软的应用软件主导了个人电脑市场。"}
        ],
        "pitfall": "万维网不是互联网，它只是互联网上的一种服务。",
        "quiz": [
            {"q": "幻灯片把 Java 举成哪种设计方法的例子？",
             "type": "choice",
             "options": ["A. 结构化程序设计", "B. 面向对象设计", "C. 函数式编程", "D. 汇编语言"],
             "answer": "B",
             "why": "Object-Oriented Design 下面写依据数据对象的层次，括号里举例就是 Java。"},
            {"q": "第五代“新用户”的特点是？",
             "type": "choice",
             "options": ["A. 必须会写程序", "B. 必须懂二进制", "C. 不需要计算机知识", "D. 必须用命令行"],
             "answer": "C",
             "why": "幻灯片原文是 Today's user needs no computer knowledge。"},
            {"q": "1990 年至今主导个人电脑市场的操作系统叫____。",
             "type": "fill",
             "options": [],
             "answer": "Windows",
             "why": "微软那一栏写 Windows 操作系统及其他软件占据市场。"}
        ],
        "light": False
    },
    {
        "page": 67,
        "topic": "第五代的四个标志",
        "en": "",
        "one_line": "第五代四件事：微软、面向对象、万维网、C/S 与 B/S。",
        "explain": [
            "这页把上一页的四条压成中文提纲，是本章时间线的收尾：微软崛起、面向对象出现、万维网普及、软件架构从集中走向分布。",
            "客户机/服务器（client/server，C/S）模式里，你的电脑管界面，另一台服务器管数据和计算；浏览器/服务器（B/S）模式把客户端换成浏览器，装个浏览器就能用。",
            "从“一台主机带一群哑终端”到“每人一台机器再连服务器”，责任被分到两头，这又是分层思想在系统层面的翻版。"
        ],
        "points": [
            {"term": "C/S 模式", "en": "client/server", "say": "客户机管界面，服务器管数据和计算，两边分工。"},
            {"term": "B/S 模式", "en": "browser/server", "say": "客户端只留浏览器，打开网页就能用整套系统。"},
            {"term": "集中式主机模式", "en": "centralized mainframe", "say": "一台大机器带许多终端，计算全压在主机上。"}
        ],
        "pitfall": "C/S 与 B/S 不是互斥的上下两代，B/S 是 C/S 的特例。",
        "quiz": [
            {"q": "B/S 模式与 C/S 模式最关键的区别是什么？",
             "type": "choice",
             "options": ["A. 不需要服务器", "B. 客户端用浏览器代替专门程序", "C. 不需要网络", "D. 只能处理文字"],
             "answer": "B",
             "why": "B/S 把客户端换成浏览器，服务器端的职责并没有取消，所以 A、C 都错。"},
            {"q": "软件体系结构从集中式主机模式转向分布式模式，简称____模式。",
             "type": "fill",
             "options": [],
             "answer": "C/S",
             "why": "幻灯片写的是客户机/服务器模式（C/S）或浏览器/服务器模式（B/S）。"}
        ],
        "light": False
    },
    {
        "page": 68,
        "topic": "计算工具与计算学科",
        "en": "Computing as a Tool",
        "one_line": "计算是工具：系统程序员造工具，应用程序员用工具。",
        "explain": [
            "这一页是全章的转折：前面讲计算机怎么来的，从这里开始讲它作为工具怎么被用起来，以及围绕它长出的一门学科。",
            "图的逻辑是一条链：系统程序员（systems programmer）造工具，应用程序员（applications programmer）拿这些工具写领域程序。",
            "链条末端是没有计算机背景的用户，他们只面对打包好的软件。越往下游，使用者越不需要懂原理，这就是工具化的价值。"
        ],
        "points": [
            {"term": "系统程序员", "en": "systems programmer", "say": "造工具的人，写操作系统、编译器这类底层软件。"},
            {"term": "应用程序员", "en": "applications programmer", "say": "用别人造好的工具，写面向具体行业和场景的程序。"},
            {"term": "领域专用程序", "en": "domain-specific programs", "say": "只为某个行业做的软件，如挂号、排课、报税系统。"}
        ],
        "pitfall": "系统程序员不等于修电脑的，区别在于是否在造软件工具。",
        "quiz": [
            {"q": "按这一页的图，系统程序员的主要产出是什么？",
             "type": "choice",
             "options": ["A. 领域专用程序", "B. 供别人使用的工具", "C. 芯片和电路板", "D. 用户手册"],
             "answer": "B",
             "why": "图中标注 builds tools；领域专用程序是应用程序员的产出，别把两个角色弄反。"},
            {"q": "图的末端是“没有____背景的用户”。",
             "type": "fill",
             "options": [],
             "answer": "计算机",
             "why": "图中黄色椭圆写 User with No Computer Background。"},
            {"q": "为什么说应用程序员是站在系统程序员肩膀上的？",
             "type": "short",
             "options": [],
             "answer": "他们直接使用系统程序员造好的工具来开发领域程序。",
             "why": "关键是“复用别人造的工具”，而不是“自己写得更快”。"}
        ],
        "light": False
    },
    {
        "page": 69,
        "topic": "计算作为一门学科",
        "en": "Computing as a Discipline",
        "one_line": "这门学科的核心追问：什么能被高效地自动化。",
        "explain": [
            "这页给学科下定义：计算学科追问的是“什么可以被高效地自动化”。注意括号里的 efficiently，有事可做不等于值得用机器做。",
            "它要求四项能力：算法思维（algorithmic thinking）、表示（representation）、编程（programming）、设计（design）。",
            "这四项不是四门课，而是反复调用的能力：想清步骤、找对表示、把世界变成数据、写对代码、搭好整体结构。"
        ],
        "points": [
            {"term": "算法思维", "en": "algorithmic thinking", "say": "把一件事拆成有限、明确、能一步步执行的步骤。"},
            {"term": "表示", "en": "representation", "say": "把现实信息变成计算机能存能算的形式，如数字、字符。"},
            {"term": "设计", "en": "design", "say": "决定系统怎么分层、模块怎么划分，让整体能长大。"}
        ],
        "pitfall": "自动化不等于什么都能自动化，还要算效率与代价。",
        "quiz": [
            {"q": "幻灯片把学科的核心追问概括成哪句话？",
             "type": "choice",
             "options": ["A. 计算机能算多快", "B. 什么可以被高效地自动化", "C. 怎样造更小的芯片", "D. 怎样让程序更短"],
             "answer": "B",
             "why": "原文是 What can be (efficiently) automated。"},
            {"q": "下列哪一项不属于这一页的四项必备技能？",
             "type": "choice",
             "options": ["A. 算法思维", "B. 表示", "C. 编程", "D. 硬件维修"],
             "answer": "D",
             "why": "四项是算法思维、表示、编程、设计，都属于动脑和动手造软件，没有维修。"},
            {"q": "四项技能中，负责把现实信息变成计算机可处理形式的是____。",
             "type": "fill",
             "options": [],
             "answer": "表示",
             "why": "representation 解决“现实世界怎么变成 0 和 1 以及结构”，是编程之前的活。"}
        ],
        "light": False
    },
    {
        "page": 70,
        "topic": "学科归属之问",
        "en": "Computing as a Discipline",
        "one_line": "计算机科学算数学、科学还是工程？先自己站个队。",
        "explain": [
            "这页只有一句提问：计算机科学（computer science）到底算数学、算科学，还是算工程？幻灯片不给答案，是要你先想。",
            "三方都有道理：它借数学的证明与模型，用科学的假设与实验，也像工程那样造出能用的东西，争论本身就是理解学科边界的方式。",
            "带着这个问题往后翻，你会发现不同章节偏向不同一侧：算法偏数学，体系结构偏工程，人机交互偏实验。"
        ],
        "points": [
            {"term": "数学", "en": "mathematical", "say": "关心可证明的性质，如算法正确性、时间复杂度的界。"},
            {"term": "科学", "en": "scientific", "say": "靠假设和实验验证，如测不同界面下人的操作速度。"},
            {"term": "工程", "en": "engineering", "say": "目标是造出可靠可用的系统，讲究取舍、成本和进度。"}
        ],
        "pitfall": "学科内部本来就分成多个方向，不必非此即彼。",
        "quiz": [
            {"q": "关于“计算机科学属于哪一类”，这一页的态度是什么？",
             "type": "choice",
             "options": ["A. 明确属于数学", "B. 明确属于工程", "C. 抛给学生讨论，不给结论", "D. 与三者都无关"],
             "answer": "C",
             "why": "整页只有一个 What do you think 式的提问，没有给出任何判断。"}
        ],
        "light": True
    },
    {
        "page": 71,
        "topic": "系统领域的例子",
        "en": "Examples of Systems Areas",
        "one_line": "系统领域六件事：算法、语言、体系结构、OS、软工、HCI。",
        "explain": [
            "系统领域（systems areas）指的是支撑“造计算机、造软件”本身的那批方向，这一页列六个，相当于后面几章的目录。",
            "算法与数据结构管怎么算得快、怎么存；程序设计语言管人和机器怎么沟通；体系结构是硬件怎么搭；操作系统管资源；软件工程管大项目不烂尾。",
            "最后一条人机通信（human-computer communication）研究界面怎么让人用得顺，它和前面“造工具”那条链正好接上。"
        ],
        "points": [
            {"term": "体系结构", "en": "architecture", "say": "处理器、内存、总线怎么组织，决定机器能力上限。"},
            {"term": "软件工程", "en": "software engineering", "say": "用工程办法管大项目，控制进度、质量和成本。"},
            {"term": "人机通信", "en": "human-computer communication", "say": "研究界面与交互，让人少费劲地把系统用起来。"}
        ],
        "pitfall": "算法与数据结构常一起出现，但一个是步骤、一个是存法。",
        "quiz": [
            {"q": "下列哪一项属于这一页列出的系统领域？",
             "type": "choice",
             "options": ["A. 数值与符号计算", "B. 图形与视觉计算", "C. 操作系统", "D. 计算科学"],
             "answer": "C",
             "why": "A、B、D 都出现在下一页的应用领域里；系统领域指支撑软件本身的方向。"},
            {"q": "研究人和计算机怎么打交道的方向叫人机____。",
             "type": "fill",
             "options": [],
             "answer": "通信",
             "why": "幻灯片原文是 Human-Computer Communication，中文常译人机通信或人机交互。"},
            {"q": "为什么“算法与数据结构”要放在一起学？",
             "type": "short",
             "options": [],
             "answer": "算法要在某种数据结构上跑，存法不同，快慢就不同。",
             "why": "答案要体现两者的配合关系，只说“都很重要”不算答对。"}
        ],
        "light": False
    },
    {
        "page": 72,
        "topic": "应用领域的例子",
        "en": "Examples of Application Areas",
        "one_line": "应用领域六块：算数值、查数据、做判断、画图、联网、模拟。",
        "explain": [
            "应用领域（application areas）是“拿计算机去解决别的行业的问题”，这一页列六类，基本覆盖了就业市场上最常见的去处。",
            "数值与符号计算算方程、推公式；数据库与信息检索管查资料；智能系统让机器做判断；图形与视觉计算做图像和三维；网络计算管分布式；计算科学用计算做实验。",
            "注意计算科学（computational science）不是计算机科学，它是用计算去研究物理、生物、气候，计算机在里面只是工具。"
        ],
        "points": [
            {"term": "信息检索", "en": "information retrieval", "say": "从海量文本里挑出你要的那几条，如搜索和查文献。"},
            {"term": "智能系统", "en": "intelligent systems", "say": "能学习、推理、做决策的程序，如推荐和图像识别。"},
            {"term": "计算科学", "en": "computational science", "say": "用计算模拟代替部分实验，研究气候、材料、生命。"}
        ],
        "pitfall": "计算科学不是计算机科学，前者拿计算去研究别的学科。",
        "quiz": [
            {"q": "下列哪一项属于应用领域而不是系统领域？",
             "type": "choice",
             "options": ["A. 程序设计语言", "B. 智能系统", "C. 操作系统", "D. 体系结构"],
             "answer": "B",
             "why": "系统领域支撑造软件本身，智能系统是拿计算机去解决具体问题。"},
            {"q": "从大量文本中快速找出所需信息，这门技术叫信息____。",
             "type": "fill",
             "options": [],
             "answer": "检索",
             "why": "对应幻灯片上的 Databases and Information Retrieval。"},
            {"q": "数值与符号计算的差别，最接近下面哪一种？",
             "type": "choice",
             "options": ["A. 算数字和推公式", "B. 存数据和查数据", "C. 画图和识别图", "D. 联网和脱网"],
             "answer": "A",
             "why": "numerical 求数值，symbolic 推公式，后者处理式子而非只是数。"}
        ],
        "light": False
    },
    {
        "page": 73,
        "topic": "计算机伦理问题",
        "en": "Ethical Issues",
        "one_line": "伦理是学科的第十条线：先把四个问题摆出来。",
        "explain": [
            "这页把道德问题（ethical issues）单独拎出来，标题叫第十条线（the tenth strand）：在技术课程之外，还要有一条讲伦理与社会影响的线索。",
            "四个问题分别是：这条线索是什么、Project ImpactCS 做过什么、结果如何、以及计算机伦理这个词为什么含糊。",
            "含糊正是关键：计算机伦理既可能指从业者该守的职业操守，也可能指技术对社会的影响，谈之前先分清谈的是哪一种。"
        ],
        "points": [
            {"term": "第十条线", "en": "the tenth strand", "say": "技术课程之外另加的一条伦理与社会影响线索。"},
            {"term": "计算机伦理", "en": "computer ethics", "say": "既指从业者操守，也指技术的社会影响，含义含糊。"},
            {"term": "Project ImpactCS", "en": "Project ImpactCS", "say": "把伦理内容系统纳入计算机课程的项目，本页只提问。"}
        ],
        "pitfall": "伦理不是背规范条文，它常是几种价值之间的权衡。",
        "quiz": [
            {"q": "幻灯片把伦理称为 the tenth strand，这里的 strand 指什么？",
             "type": "choice",
             "options": ["A. 第十代计算机", "B. 课程体系中另加的一条伦理线索", "C. 第十种编程语言", "D. 第十个应用领域"],
             "answer": "B",
             "why": "strand 本义是“股、缕”，这里指课程结构里并行的一条线，不是代际也不是语言。"},
            {"q": "按这一页，computer ethics 这个词含糊，主要因为什么？",
             "type": "choice",
             "options": ["A. 英文拼写不统一", "B. 既可指职业操守也可指技术的社会影响", "C. 没有权威定义文件", "D. 只有中文里才含糊"],
             "answer": "B",
             "why": "含糊来自“该由人负责”和“技术本身的影响”两层意思混在一个词里。"}
        ],
        "light": False
    },
    {
        "page": 74,
        "topic": "章末趣味问答",
        "en": "Do you know?",
        "one_line": "章末彩蛋：五个问题勾你回教材里找答案。",
        "explain": [
            "这是第一章的“你知道么”式收尾，五个问题都不是考点，而是钩子：车库起家的公司、拒过乔布斯和沃兹尼亚克的公司、反恐用的数学分支、Room to Read、最早的计算机系。",
            "它的用意是让人发现计算机史里塞满了人和故事：一家公司被拒两次还是做成了，一门数学能用在安检上，一个公益组织用书改变教育。",
            "读教材时可以把这类边栏当休息站，顺手记住一两个故事，比硬背年代更容易在考试里想起来。"
        ],
        "points": [
            {"term": "车库创业", "en": "launched in a garage", "say": "指在车库里起家的计算机公司，本页只提问不回答。"},
            {"term": "Room to Read", "en": "Room to Read", "say": "幻灯片列出的公益组织名，问它究竟是做什么的。"},
            {"term": "最早的计算机系", "en": "first CS Departments", "say": "问它们何时何地成立，答案在教材的边栏里。"}
        ],
        "pitfall": "这一页没有给出任何答案，别把它当知识点背。",
        "quiz": [
            {"q": "这一页在教材里起的作用最接近哪一种？",
             "type": "choice",
             "options": ["A. 本章考点清单", "B. 引发兴趣的趣味问答", "C. 实验操作步骤", "D. 参考文献列表"],
             "answer": "B",
             "why": "五问全是开放式提问且不给答案，属于引子式内容，不是考点清单。"}
        ],
        "light": True
    }
]

os.makedirs(OUT_DIR, exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

# ---- 读回验证 ----
with open(OUT, "r", encoding="utf-8") as f:
    back = json.load(f)

req = ["page", "topic", "en", "one_line", "explain", "points", "pitfall", "quiz", "light"]
problems = []
print("页数:", len(back), "页码顺序:", [o["page"] for o in back])
for o in back:
    miss = [k for k in req if k not in o]
    if miss:
        problems.append(f"p{o.get('page')} 缺字段 {miss}")
    n_topic = len(o["topic"])
    n_line = len(o["one_line"])
    if n_topic > 12:
        problems.append(f"p{o['page']} topic {n_topic} 字超 12")
    if n_line > 34:
        problems.append(f"p{o['page']} one_line {n_line} 字超 34")
    if len(o["pitfall"]) > 40:
        problems.append(f"p{o['page']} pitfall {len(o['pitfall'])} 字超 40")
    n_exp = len(o["explain"])
    if not (2 <= n_exp <= 3):
        problems.append(f"p{o['page']} explain 段数 {n_exp} 不在 2~3")
    for i, e in enumerate(o["explain"], 1):
        if not (40 <= len(e) <= 85):
            problems.append(f"p{o['page']} explain[{i}] {len(e)} 字不在 40~85")
    n_pt = len(o["points"])
    if not (2 <= n_pt <= 4):
        problems.append(f"p{o['page']} points 条数 {n_pt} 不在 2~4")
    for i, p in enumerate(o["points"], 1):
        if len(p["say"]) > 45:
            problems.append(f"p{o['page']} points[{i}] say {len(p['say'])} 字超 45")
        for k in ("term", "en", "say"):
            if not p.get(k):
                problems.append(f"p{o['page']} points[{i}] 缺 {k}")
    n_q = len(o["quiz"])
    lo, hi = (1, 3) if o["light"] else (2, 3)
    if not (lo <= n_q <= hi):
        problems.append(f"p{o['page']} quiz {n_q} 题不在 {lo}~{hi} (light={o['light']})")
    for i, q in enumerate(o["quiz"], 1):
        if q.get("type") not in ("choice", "fill", "short"):
            problems.append(f"p{o['page']} quiz[{i}] type 非法")
        if not q.get("q") or not q.get("answer") or not q.get("why"):
            problems.append(f"p{o['page']} quiz[{i}] 缺 q/answer/why")
        if len(q["why"]) > 50:
            problems.append(f"p{o['page']} quiz[{i}] why {len(q['why'])} 字超 50")
        if q["type"] == "choice":
            if len(q.get("options", [])) != 4:
                problems.append(f"p{o['page']} quiz[{i}] 选项不是 4 个")
            if q["answer"] not in "ABCD" or len(q["answer"]) != 1:
                problems.append(f"p{o['page']} quiz[{i}] answer 不是 A/B/C/D")
        else:
            if "____" not in q["q"] and q["type"] == "fill":
                problems.append(f"p{o['page']} quiz[{i}] fill 缺 ____")

for o in back:
    print(f"--- p{o['page']} | {o['topic']} | light={o['light']} | "
          f"one_line={len(o['one_line'])}字 | "
          f"explain={'/'.join(str(len(e)) for e in o['explain'])} | "
          f"points={len(o['points'])} | quiz={len(o['quiz'])} | pitfall={len(o['pitfall'])}字")

print("\n问题数:", len(problems))
for p in problems:
    print("  !", p)
print("\nOK" if not problems else "\n需修改")
