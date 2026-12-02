# -*- coding: utf-8 -*-
"""生成 jidao/content/batch1.json（第一章 page 1~13）并自检字数/字段。"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE, "content")
OUT_FILE = os.path.join(OUT_DIR, "batch1.json")

data = [
    {
        "page": 1,
        "topic": "课程开篇",
        "en": "Computer Science Illuminated Fifth Edition",
        "one_line": "这门课不教你打字，教你弄懂计算机怎么运转。",
        "explain": [
            "这是封面页：四川大学计算机学院的《计算机导论》，配上课程编号和上课日期，底下那行英文是教材名。",
            "别被“导论”两个字骗了，它不是随便逛逛，而是先把硬件、软件、数据、网络整条线铺一遍，后面每门专业课都从这里长出来。",
            "这一页只要记住一件事：整学期都在回答“一台机器怎么处理信息”，先拿全局地图，再钻细节。",
        ],
        "points": [
            {"term": "导论课", "en": "introduction", "say": "先看全貌再看细节，像开学先领一张校园地图。"},
            {"term": "教材", "en": "textbook", "say": "主教材是英文原版 Computer Science Illuminated 第五版。"},
            {"term": "开课单位", "en": "school", "say": "计算机学院开课，课程编号 304201020。"},
        ],
        "pitfall": "封面日期和课程编号都不是考点，别死记。",
        "quiz": [
            {
                "q": "封面底部的 Computer Science Illuminated 指的是什么？",
                "type": "choice",
                "options": ["A. 课程的中文名", "B. 本课使用的英文教材", "C. 任课老师的名字", "D. 学院的英文缩写"],
                "answer": "B",
                "why": "它是教材书名，第五版；课程名是“计算机导论”。",
            }
        ],
        "light": True,
    },
    {
        "page": 2,
        "topic": "参考书籍",
        "en": "",
        "one_line": "三本书分工不同：一本讲系统，两本讲全貌。",
        "explain": [
            "这一页列了三本参考书：左边《深入理解计算机系统》，中间和右边都是《计算机科学概论》，中间那本正是我们的教材。",
            "为什么摆三本？同一件事有三种讲法：CSAPP 从程序员视角看机器，概论书从学科地图看全貌，对照着读更容易通。",
            "用法建议：上课跟教材章节走，遇到“机器为什么这样设计”再去翻 CSAPP，别一上来就硬啃大部头。",
        ],
        "points": [
            {"term": "主教材", "en": "textbook", "say": "《计算机科学概论》第五版，即 Computer Science Illuminated。"},
            {"term": "拓展读物", "en": "reference", "say": "《深入理解计算机系统》偏工程细节，当工具书查。"},
            {"term": "对照读法", "en": "cross reading", "say": "同一个概念看两种讲法，理解比背定义牢。"},
        ],
        "pitfall": "参考书不必全买，但教材要人手一本并跟着翻。",
        "quiz": [
            {
                "q": "三本书里，章节顺序与本课直接对应的那一本是？",
                "type": "choice",
                "options": ["A. 《深入理解计算机系统》", "B. 《计算机科学概论》第五版", "C. 第三本概论类影印书", "D. 没有，三本都不对应"],
                "answer": "B",
                "why": "本课 PPT 页脚就是这本书的英文名，章节一一对应。",
            }
        ],
        "light": True,
    },
    {
        "page": 3,
        "topic": "课程安排",
        "en": "",
        "one_line": "前半学期四章，半期期中测试卡在第四章后。",
        "explain": [
            "课程安排写得很清楚：第1章计算机绪论、第2章数据表达与计算、第3章计算机体系结构、第4章操作系统，最后是半期期中测试。",
            "这个顺序不是随手排的：先认识整台机器，再学数据怎么表示、硬件怎么组织、操作系统怎么管资源，一层压一层。",
            "复习按章切块就行，每章结束画一张分层图，期中前把四张图叠起来，就是这门课前半段的骨架。",
        ],
        "points": [
            {"term": "章节顺序", "en": "syllabus", "say": "绪论→数据表达→体系结构→操作系统，由外到内。"},
            {"term": "期中测试", "en": "midterm", "say": "安排在第4章之后，考的是前四章的整体理解。"},
        ],
        "pitfall": "期中只考前四章，但后面的课全建在这四章上。",
        "quiz": [
            {
                "q": "按课程安排，半期期中测试排在第几章之后？",
                "type": "choice",
                "options": ["A. 第2章", "B. 第3章", "C. 第4章", "D. 第5章"],
                "answer": "C",
                "why": "安排表最后一行就是“第4章 操作系统”后面的期中测试。",
            }
        ],
        "light": True,
    },
    {
        "page": 4,
        "topic": "第一章路线图",
        "en": "",
        "one_line": "第一章三节：计算系统、计算历史、计算工具。",
        "explain": [
            "这是第一章的目录页：1.1 计算系统、1.2 计算的历史、1.3 计算工具与计算科学；左下角“第一部分 基础篇”说明全课从这里起步。",
            "三节的逻辑是先结构后来路：先拆开看一台计算机由哪些层组成，再回头看这些层是怎么被人类一层层造出来的。",
            "最后一节落在“计算作为工具和作为学科有什么区别”，这决定了你以后是当使用者还是当建设者。",
        ],
        "points": [
            {"term": "计算系统", "en": "computing system", "say": "拆开看硬件、软件、数据怎么配合干活。"},
            {"term": "计算的历史", "en": "history of computing", "say": "从算盘到电子计算机，看需求怎么推技术走。"},
            {"term": "工具与学科", "en": "tool vs discipline", "say": "前者用计算机办事，后者研究计算本身。"},
        ],
        "pitfall": "三节不是并列罗列，是从结构到历史再到定位。",
        "quiz": [
            {
                "q": "第一章里，专门讲“计算机由哪些部分组成”的是哪一节？",
                "type": "choice",
                "options": ["A. 1.1 计算系统", "B. 1.2 计算的历史", "C. 1.3 计算工具与计算科学", "D. 章末小结"],
                "answer": "A",
                "why": "1.1 讲系统构成与分层；1.2 讲历史，1.3 讲学科定位。",
            }
        ],
        "light": True,
    },
    {
        "page": 5,
        "topic": "本章学习目标",
        "en": "Chapter Goals",
        "one_line": "三个目标：会分层、懂抽象、知历史。",
        "explain": [
            "这页把第一章的目标写成三句英文：描述计算机系统的分层（layers）、描述抽象（abstraction）及其与计算的关系、描述硬件和软件的历史（history）。",
            "红字标出的三个词就是本章三根柱子：分层是结构，抽象是方法，历史是来路，考试和后面的课都绕着它们转。",
            "读原文时抓住 describe 这个词：目标是让你能用自己的话讲清楚，而不是把定义默写一遍。",
        ],
        "points": [
            {"term": "分层", "en": "layers", "say": "把复杂系统切成一层层，每层只管自己的事。"},
            {"term": "抽象", "en": "abstraction", "say": "丢掉细节只留关键特征，是最核心的计算思维。"},
            {"term": "历史", "en": "history", "say": "硬件软件互相推动，懂来路才看得懂现状。"},
        ],
        "pitfall": "三个目标都要求能“描述”，光认识单词不算过关。",
        "quiz": [
            {
                "q": "Chapter Goals 里没有列出的目标是下面哪一条？",
                "type": "choice",
                "options": ["A. 描述计算机系统的分层", "B. 描述抽象概念及其与计算的关系", "C. 描述硬件和软件的历史", "D. 描述编程语言的语法规则"],
                "answer": "D",
                "why": "语法属于后续章节，本章目标只有分层、抽象、历史三条。",
            },
            {
                "q": "本章要求描述计算机系统的____、抽象的概念以及硬件和软件的历史。",
                "type": "fill",
                "options": [],
                "answer": "分层",
                "why": "原文第一条就是 Describe the layers of a computer system。",
            },
            {
                "q": "为什么幻灯片要把 abstraction 用红字单独强调？",
                "type": "short",
                "options": [],
                "answer": "因为它是贯穿全书的核心方法，后面每章的分层设计都要靠它。",
                "why": "红字是作者标出的关键词，抽象是理解后面所有章节的钥匙。",
            },
        ],
        "light": False,
    },
    {
        "page": 6,
        "topic": "目标续：角色与分野",
        "en": "Chapter Goals",
        "one_line": "用户角色变了，程序员分两类，计算有两副面孔。",
        "explain": [
            "第二页目标接着讲三组区分：计算机用户的角色在变（changing role）、系统程序员和应用程员的区别、计算作为工具与作为学科的区别。",
            "角色之变很好懂：以前你是被动使用者，现在你得会配置、会写点脚本、会让机器替你干活，而不是只会点图标。",
            "系统程序员造轮子，应用程序员拿轮子做产品；你多半从应用侧入门，但必须懂系统侧定下的规矩。",
        ],
        "points": [
            {"term": "系统程序员", "en": "systems programmer", "say": "写操作系统、编译器这类给程序用的程序。"},
            {"term": "应用程序员", "en": "applications programmer", "say": "用现成工具做面向用户的产品，如网站、App。"},
            {"term": "计算作为学科", "en": "computing as a discipline", "say": "研究计算本身的规律，而不只是拿它办事。"},
        ],
        "pitfall": "“区分”不等于“对立”，两类程序员常在同一个项目里配合。",
        "quiz": [
            {
                "q": "按本章说法，写操作系统和编译器的人属于哪一类？",
                "type": "choice",
                "options": ["A. 应用程序员", "B. 系统程序员", "C. 普通计算机用户", "D. 硬件工程师"],
                "answer": "B",
                "why": "系统程序员产出供其他程序使用的底层软件，如操作系统。",
            },
            {
                "q": "“用 Excel 统计全班成绩”和“研究哪种排序算法更快”，分别对应？",
                "type": "choice",
                "options": ["A. 计算作为工具 / 计算作为学科", "B. 计算作为学科 / 计算作为工具", "C. 两者都是工具", "D. 两者都是学科"],
                "answer": "A",
                "why": "前者拿计算办事，后者研究计算本身的规律。",
            },
            {
                "q": "把计算机当办事手段叫计算____，研究计算规律叫计算学科。",
                "type": "fill",
                "options": [],
                "answer": "工具",
                "why": "tool 指拿计算机办事，discipline 指研究计算本身。",
            },
        ],
        "light": False,
    },
    {
        "page": 7,
        "topic": "计算系统是动态的",
        "en": "Computing Systems Are Dynamic",
        "one_line": "计算系统＝硬件＋软件＋数据，而且它在动。",
        "explain": [
            "这一页给计算系统下定义：它是动态的（dynamic），用来解决问题、并与所处环境交互；由硬件、软件和它们管理的数据三部分构成。",
            "“动态”是关键：关机的电脑只是一堆零件，跑起来才有输入、处理、输出的循环，像外卖平台不停接单、派单、结算。",
            "页末还留了个问题：硬件和软件到底差在哪？答案就在下一页，先自己停下来想三秒，再翻页去对照。",
        ],
        "points": [
            {"term": "动态实体", "en": "dynamic", "say": "系统在运行中不断接收输入、处理、输出。"},
            {"term": "三要素", "en": "hardware/software/data", "say": "硬件是身子，软件是指令，数据是被处理的对象。"},
        ],
        "pitfall": "数据也是系统的一部分，别只记硬件和软件两样。",
        "quiz": [
            {
                "q": "按本页定义，计算系统由哪三部分构成？",
                "type": "choice",
                "options": ["A. 硬件、软件、它们管理的数据", "B. CPU、内存、硬盘", "C. 输入、输出、显示器", "D. 程序、算法、网络"],
                "answer": "A",
                "why": "原文说由硬件、软件以及它们管理的数据构成，B、C 只是其中一小块。",
            },
            {
                "q": "本页强调计算系统是一种____实体，用于解决问题并与环境交互。",
                "type": "fill",
                "options": [],
                "answer": "动态",
                "why": "原句 Computing systems are dynamic 是本页的标题句。",
            },
            {
                "q": "为什么说一台关机的电脑不太像“完整的计算系统”？",
                "type": "short",
                "options": [],
                "answer": "因为它没在运行，无法接收输入、处理数据、产生输出，也就谈不上与环境交互。",
                "why": "动态性来自运行中的输入—处理—输出循环，静态的零件不构成完整系统。",
            },
        ],
        "light": False,
    },
    {
        "page": 8,
        "topic": "硬件与软件",
        "en": "Hardware and Software",
        "one_line": "硬件摸得着，软件是指令，两者缺一不可。",
        "explain": [
            "硬件（hardware）是计算系统的物理元件：打印机、电路板、线路、键盘这些实实在在能摸到的东西。",
            "软件（software）是提供给计算机执行的指令所组成的程序集合，摸不着，却决定硬件每一步干什么。",
            "打个比方：硬件是厨房和锅，软件是菜谱；锅再好，没有菜谱也做不出菜，换了菜谱同一口锅能做不同菜。",
        ],
        "points": [
            {"term": "硬件", "en": "hardware", "say": "物理元件，能摸到：电路板、键盘、打印机。"},
            {"term": "软件", "en": "software", "say": "程序与指令的集合，告诉硬件每一步做什么。"},
        ],
        "pitfall": "操作系统是软件，不是硬件；别把“系统”当硬件。",
        "quiz": [
            {
                "q": "下面哪一项属于软件？",
                "type": "choice",
                "options": ["A. 键盘", "B. 电路板", "C. 操作系统", "D. 打印机"],
                "answer": "C",
                "why": "其余三项都是物理元件；操作系统是指令的集合。",
            },
            {
                "q": "软件是提供给计算机执行的____的集合。",
                "type": "fill",
                "options": [],
                "answer": "指令",
                "why": "software 是提供指令给计算机执行的程序集合。",
            },
            {
                "q": "硬件与软件的关系，最准确的描述是哪一条？",
                "type": "choice",
                "options": ["A. 硬件决定一切，软件可有可无", "B. 软件只是硬件的说明书", "C. 硬件提供能力，软件决定用它做什么", "D. 两者完全独立，互不影响"],
                "answer": "C",
                "why": "硬件是物理载体，软件指挥它干活；同一硬件换软件就是新工具。",
            },
        ],
        "light": False,
    },
    {
        "page": 9,
        "topic": "计算系统的分层",
        "en": "Layers of a Computing System",
        "one_line": "六层套娃：信息在最里，通信在最外。",
        "explain": [
            "这是本章最关键的一张图：由里到外是信息、硬件、程序设计、操作系统、应用、通信六个同心层，每层都包住里面那层。",
            "右边标着各层对应的章节，比如数据表达在第2~3章、操作系统在第10~11章、安全在第17章，说明整本书就按这张图展开。",
            "分层的意义是每层只管好自己：写网页的人不必懂晶体管怎么开关，就像寄快递只填单，不必知道货车怎么跑。",
        ],
        "points": [
            {"term": "信息", "en": "Information", "say": "最内层，被管理的数据，如文档、照片、账户。"},
            {"term": "程序设计", "en": "Programming", "say": "把人的意图翻译成机器能执行的步骤。"},
            {"term": "通信", "en": "Communications", "say": "最外层，让多台计算机之间交换数据。"},
            {"term": "分层", "en": "layers", "say": "外层依赖内层，内层不必知道外层的存在。"},
        ],
        "pitfall": "越靠外越接近人，越靠内越接近物理器件。",
        "quiz": [
            {
                "q": "按这张分层图，最外面那一层是？",
                "type": "choice",
                "options": ["A. 硬件", "B. 操作系统", "C. 通信", "D. 信息"],
                "answer": "C",
                "why": "图最外圈标 Communications，最内圈才是 Information。",
            },
            {
                "q": "应用程序（Applications）主要依赖下面哪一层提供的服务？",
                "type": "choice",
                "options": ["A. 通信层", "B. 操作系统", "C. 信息层", "D. 以上都不是"],
                "answer": "B",
                "why": "应用跑在操作系统之上，由它分配内存、文件和设备。",
            },
            {
                "q": "分层图最内层、被硬件和软件共同管理的是____。",
                "type": "fill",
                "options": [],
                "answer": "信息",
                "why": "Information 在最里层，是硬件与软件共同处理的对象。",
            },
        ],
        "light": False,
    },
    {
        "page": 10,
        "topic": "抽象：丢掉细节",
        "en": "Abstraction",
        "one_line": "抽象＝删掉复杂细节，只留能用的简化模型。",
        "explain": [
            "抽象（abstraction）的定义是“删除了复杂细节的心理模型”，也就是你脑子里对某个东西的简化版本，而不是实物本身。",
            "你不需要知道手机摄像头每个像素怎么读电压，只要知道按快门就出照片，这就是抽象在替你挡掉细节。",
            "幻灯片特意强调这是核心概念、全书会反复出现，因为分层能成立，全靠每层对外只暴露一层抽象接口。",
        ],
        "points": [
            {"term": "抽象", "en": "abstraction", "say": "去掉复杂细节，只保留使用所需的特征。"},
            {"term": "心理模型", "en": "mental model", "say": "人脑中对事物的简化理解，不必等于真实结构。"},
        ],
        "pitfall": "抽象不是“含糊”，而是有意丢掉与当前目的无关的细节。",
        "quiz": [
            {
                "q": "本页给抽象的定义，强调的是哪一点？",
                "type": "choice",
                "options": ["A. 把东西画得简单好看", "B. 删除复杂细节的心理模型", "C. 一种特定的编程语言", "D. 把所有信息都隐藏起来"],
                "answer": "B",
                "why": "关键词是 removes complex details，即删掉细节。",
            },
            {
                "q": "抽象是删除了复杂____的心理模型。",
                "type": "fill",
                "options": [],
                "answer": "细节",
                "why": "定义要删掉的正是 complex details 这些复杂细节。",
            },
            {
                "q": "为什么说“会用手机拍照”本身就是一种抽象？",
                "type": "short",
                "options": [],
                "answer": "因为使用者不必了解传感器和图像处理的细节，只要按快门就能得到照片。",
                "why": "抽象就是对外只暴露简单操作，把内部复杂过程挡在使用者之外。",
            },
        ],
        "light": False,
    },
    {
        "page": 11,
        "topic": "内部视图：发动机舱",
        "en": "Internal View",
        "one_line": "掀开引擎盖全是管子，这就是机器的内部视角。",
        "explain": [
            "这页只有一张照片：汽车发动机舱，标题叫 internal view，即内部视图。密密麻麻的管路、线束、油液壶盖，没人要求你逐个认出来。",
            "老师放这张图的用意是做反衬：如果必须搞懂每个零件才敢开车，那就没人敢上路；计算机也一样，绝大多数人不必懂到这一层。",
            "下一页马上给出同一辆车的驾驶座视角，两页要连着看，才能明白“内部”和“抽象”是一对。",
        ],
        "points": [
            {"term": "内部视图", "en": "internal view", "say": "掀开外壳看到的实现细节，零件多、耦合紧。"},
            {"term": "放图用意", "en": "contrast", "say": "先让你感受复杂，再说明人不必掌握这一层。"},
        ],
        "pitfall": "内部视图不代表“更高级”，它只是另一个观察角度。",
        "quiz": [
            {
                "q": "Internal View 这张发动机舱照片，主要想表达什么？",
                "type": "choice",
                "options": ["A. 汽车比计算机更复杂", "B. 机器内部细节繁多，使用者不必全部掌握", "C. 发动机就是计算机的类比", "D. 硬件维修比编程更重要"],
                "answer": "B",
                "why": "它是为下一页的驾驶座视角做反衬，引出“抽象”。",
            }
        ],
        "light": True,
    },
    {
        "page": 12,
        "topic": "抽象视图：仪表盘",
        "en": "Abstract View",
        "one_line": "开车只看仪表盘，这就是抽象视图的日常版。",
        "explain": [
            "还是那辆车，换成驾驶座视角，标题叫 abstract view，即抽象视图：你面前只有方向盘、速度表、空调出风口和音响旋钮。",
            "老师放这张图的用意很直接：驾驶员靠仪表盘上几个数字就能安全开车，根本不需要知道发动机舱里正在发生什么。",
            "计算机同理：点“保存”你只看到一个进度条，背后是文件系统、磁盘和缓存在忙。分层与抽象让复杂系统变得可用。",
        ],
        "points": [
            {"term": "抽象视图", "en": "abstract view", "say": "只看对外接口和关键指标，如仪表盘上的车速。"},
            {"term": "信息隐藏", "en": "information hiding", "say": "把内部细节藏起来，只暴露使用者需要的部分。"},
            {"term": "用意", "en": "why this photo", "say": "用开车类比说明：简化接口才能操控复杂系统。"},
        ],
        "pitfall": "抽象视图不等于底层不出问题，藏起来的细节照样会影响你。",
        "quiz": [
            {
                "q": "用“开车只看仪表盘”来类比计算机，主要想说明什么？",
                "type": "choice",
                "options": ["A. 计算机和汽车一样需要加油", "B. 靠简化的接口就能操控复杂系统", "C. 仪表盘比发动机更重要", "D. 计算机也会发生交通事故"],
                "answer": "B",
                "why": "仪表盘就是抽象视图：只给关键信息，隐藏内部实现。",
            }
        ],
        "light": True,
    },
    {
        "page": 13,
        "topic": "数据处理器模型",
        "en": "Data Processor Model",
        "one_line": "输入→计算机→输出，够简单，但太笼统。",
        "explain": [
            "这页给出最朴素的计算模型：数据输入（Input Data）送进计算机（Computer），再输出数据（Output Data），中间那个方框是个黑盒。",
            "幻灯片紧接着自我批评：这个模型太笼统（too general），它没说明处理的具体类型，也没说能不能同时做几种不同的处理。",
            "这正好解释了为什么还要学分层的细节：黑盒模型够用来说清“计算机在干什么”，却不够用来设计一台计算机。",
        ],
        "points": [
            {"term": "数据处理器", "en": "data processor", "say": "把输入变成输出的黑盒，不解释内部怎么做。"},
            {"term": "模型局限", "en": "too general", "say": "没说处理类型，也没说能否同时做多种处理。"},
        ],
        "pitfall": "“太笼统”不是错，只是不够用，不能当完整模型。",
        "quiz": [
            {
                "q": "本页认为 Data processor model 的主要问题是什么？",
                "type": "choice",
                "options": ["A. 输入和输出画反了", "B. 太笼统，未说明处理类型", "C. 把计算机画得太小", "D. 缺少键盘和显示器"],
                "answer": "B",
                "why": "原文说 too general，且未指定处理类型与能否并行处理。",
            },
            {
                "q": "数据处理器模型的流程是：输入数据→计算机→____数据。",
                "type": "fill",
                "options": [],
                "answer": "输出",
                "why": "三段式 Input Data、Computer、Output Data 是本页图的骨架。",
            },
            {
                "q": "既然这个模型太笼统，为什么还要先学它？",
                "type": "short",
                "options": [],
                "answer": "因为它抓住了输入—处理—输出的本质，是理解更细模型的第一步。",
                "why": "先有最小可用模型，再逐层补细节，正是本章的思路。",
            },
        ],
        "light": False,
    },
]

data.sort(key=lambda x: x["page"])

os.makedirs(OUT_DIR, exist_ok=True)
with open(OUT_FILE, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)


def clen(s):
    return len(s)


# ---------- 读回验证 ----------
with open(OUT_FILE, "r", encoding="utf-8") as f:
    back = json.load(f)

problems = []
REQUIRED = ["page", "topic", "en", "one_line", "explain", "points", "pitfall", "quiz", "light"]

print("文件：", OUT_FILE)
print("对象数：", len(back))
print("页码升序：", [o["page"] for o in back])
print("-" * 78)

for o in back:
    for k in REQUIRED:
        if k not in o:
            problems.append("p%s 缺字段 %s" % (o["page"], k))
    if clen(o["topic"]) > 12:
        problems.append("p%s topic 超长 %d" % (o["page"], clen(o["topic"])))
    if clen(o["one_line"]) > 34:
        problems.append("p%s one_line 超长 %d" % (o["page"], clen(o["one_line"])))
    if not (2 <= len(o["explain"]) <= 3):
        problems.append("p%s explain 段数 %d" % (o["page"], len(o["explain"])))
    for i, seg in enumerate(o["explain"]):
        if not (40 <= clen(seg) <= 85):
            problems.append("p%s explain[%d] 字数 %d" % (o["page"], i, clen(seg)))
    if not (2 <= len(o["points"]) <= 4):
        problems.append("p%s points 条数 %d" % (o["page"], len(o["points"])))
    for pt in o["points"]:
        if clen(pt["say"]) > 45:
            problems.append("p%s point『%s』say 超长 %d" % (o["page"], pt["term"], clen(pt["say"])))
        if set(pt.keys()) != {"term", "en", "say"}:
            problems.append("p%s point 字段异常 %s" % (o["page"], list(pt.keys())))
    if clen(o["pitfall"]) > 40:
        problems.append("p%s pitfall 超长 %d" % (o["page"], clen(o["pitfall"])))
    need = 1 if o["light"] else 2
    qn = len(o["quiz"])
    if qn < need or qn > 3:
        problems.append("p%s quiz 题数 %d（light=%s，要求 %d~3）" % (o["page"], qn, o["light"], need))
    for q in o["quiz"]:
        if set(q.keys()) != {"q", "type", "options", "answer", "why"}:
            problems.append("p%s quiz 字段异常 %s" % (o["page"], list(q.keys())))
        if q["type"] == "choice":
            if len(q["options"]) != 4:
                problems.append("p%s choice 选项数 %d" % (o["page"], len(q["options"])))
            if q["answer"] not in ("A", "B", "C", "D"):
                problems.append("p%s choice answer=%s" % (o["page"], q["answer"]))
        else:
            if q["options"]:
                problems.append("p%s %s 题不该有 options" % (o["page"], q["type"]))
        if clen(q["why"]) > 50:
            problems.append("p%s quiz why 超长 %d" % (o["page"], clen(q["why"])))
        if not q["q"]:
            problems.append("p%s quiz 题干为空" % o["page"])

    segs = " | ".join(str(clen(s)) for s in o["explain"])
    print(
        "p%-3s %-10s light=%-5s one_line=%2d  explain=[%s]  points=%d  quiz=%d"
        % (o["page"], o["topic"], o["light"], clen(o["one_line"]), segs, len(o["points"]), len(o["quiz"]))
    )

print("-" * 78)
print("问题数：", len(problems))
for p in problems:
    print("  !", p)
