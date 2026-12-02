# -*- coding: utf-8 -*-
"""生成 jidao/content/batch4.json（第 39-50 页讲解文案），并做字数/字段校验。"""
import json
import os

OUT_DIR = r"C:\Users\li091\Documents\deepseek-harness\default-workspace\jidao\content"
OUT = os.path.join(OUT_DIR, "batch4.json")

data = [
    {
        "page": 39,
        "topic": "第一代：电子管",
        "en": "First Generation (1951-1959)",
        "one_line": "第一代计算机靠真空管算数，靠磁鼓和磁带存取数据。",
        "explain": [
            "第一代的标志是真空管（vacuum tube）：它像一只会发光的灯泡，能控制电流，但又大、又烫、又容易坏。",
            "磁鼓（magnetic drum）那时当内存用：圆柱要转到读写头底下才能读写，像等旋转木马转到你面前才能取东西。",
            "外存从读卡机换成磁带机，磁带只能顺着往下读，这叫连续（sequential）存储，想直接跳到中间拿一条都不行。",
        ],
        "points": [
            {"term": "真空管", "en": "vacuum tube", "say": "第一代的计算元件，又大又热又不可靠，是那代的标志。"},
            {"term": "磁鼓", "en": "magnetic drum", "say": "鼓面旋转、读写头不动，靠转着找位置，曾用作主存。"},
            {"term": "磁带", "en": "magnetic tape", "say": "磁带机取代读卡机，只能顺序读写，属连续辅助存储。"},
        ],
        "pitfall": "磁带不能随机读；磁鼓也不是今天的硬盘。",
        "quiz": [
            {"q": "第一代（1951—1959）计算机的标志性元件是什么？", "type": "choice",
             "options": ["A. 晶体管", "B. 真空管", "C. 集成电路", "D. 大规模集成电路"],
             "answer": "B", "why": "这一代把真空管当开关元件，晶体管要到 1959 年后的第二代才登场。"},
            {"q": "幻灯片把磁带机归为哪一类存储？", "type": "choice",
             "options": ["A. 随机存取的外存", "B. 连续（sequential）存取的外存", "C. 内存储器", "D. 高速缓存"],
             "answer": "B", "why": "磁带必须顺着卷带顺序读，跳不到中间，所以叫连续存储。"},
            {"q": "第二代出现前，替换读卡机、只能顺序读写的外存设备是____。", "type": "fill",
             "options": [], "answer": "磁带", "why": "幻灯片写的是 read card readers → magnetic tape drives。"},
        ],
        "light": False,
    },
    {
        "page": 40,
        "topic": "第二代：晶体管",
        "en": "Second Generation (1959-1965)",
        "one_line": "晶体管换掉真空管，磁芯换掉磁鼓，磁盘换掉磁带。",
        "explain": [
            "1959 到 1965 年是第二代，标志是晶体管（transistor）：用半导体制成，比真空管快、小、耐用、便宜，机器不用整天修。",
            "内存换成磁芯（magnetic core），信息随时可取；外存换成磁盘（magnetic disk），数据能直接定位，不必像磁带那样慢慢等。",
            "这一代还出现了通道和中断装置：处理器不必干等慢速外设，可以边算边等输入输出，整机效率明显上去了。",
        ],
        "points": [
            {"term": "晶体管", "en": "transistor", "say": "半导体制成的开关元件，取代真空管，快、小、耐用、便宜。"},
            {"term": "磁芯", "en": "magnetic core", "say": "用小磁环存 0 和 1 做主存，信息可以即时取用。"},
            {"term": "磁盘", "en": "magnetic disk", "say": "取代磁带的外存，能直接跳到目标位置读写。"},
            {"term": "通道与中断", "en": "channel / interrupt", "say": "让处理器和慢速外设并行工作，不必空等。"},
        ],
        "pitfall": "磁芯是内存，磁盘是外存，别被中文名带偏。",
        "quiz": [
            {"q": "第二代计算机用什么元件取代了真空管？", "type": "choice",
             "options": ["A. 集成电路", "B. 晶体管", "C. 磁芯", "D. 继电器"],
             "answer": "B", "why": "晶体管替换真空管，体积、发热和故障率都大幅下降。"},
            {"q": "幻灯片说磁盘取代磁带，最关键的改进是？", "type": "choice",
             "options": ["A. 容量更大", "B. 数据可以直接存取", "C. 不需要电", "D. 只能顺序读"],
             "answer": "B", "why": "原文是 data can be accessed directly，即不必顺序等待。"},
            {"q": "第二代的内存储器用的是____存储器。", "type": "fill",
             "options": [], "answer": "磁芯", "why": "磁芯取代磁鼓做主存，信息可即时取用。"},
        ],
        "light": False,
    },
    {
        "page": 41,
        "topic": "第三代：集成电路",
        "en": "Third Generation (1965-1971)",
        "one_line": "集成电路取代电路板，终端让人用上键盘和屏幕。",
        "explain": [
            "1965 到 1971 年是第三代，标志是集成电路（integrated circuit）：把许多晶体管和连线做在一片硅上，替掉整块电路板。",
            "代表机型是 IBM 360 系列。内存储器改用半导体存储器，淘汰了磁芯；输入设备添了键盘，输出设备添了显示器。",
            "终端（terminal）就是一块键盘加一块屏幕，它本身不承担主要计算，只是把人和主机连起来，于是有了主机分时系统。",
        ],
        "points": [
            {"term": "集成电路", "en": "integrated circuit", "say": "把许多元件和连线做在一小片硅上，替代整块电路板。"},
            {"term": "终端", "en": "terminal", "say": "带键盘和屏幕的输入输出设备，本身不干主要计算。"},
            {"term": "分时系统", "en": "time-sharing", "say": "多个终端轮流占用主机，每人分到一小段时间片。"},
        ],
        "pitfall": "终端不是一台完整电脑，它只是主机的窗口。",
        "quiz": [
            {"q": "第三代计算机的标志性技术是？", "type": "choice",
             "options": ["A. 真空管", "B. 晶体管", "C. 集成电路", "D. 大规模集成电路"],
             "answer": "C", "why": "幻灯片明确写特征就是集成电路，晶体管退居存储等用途。"},
            {"q": "幻灯片把哪一系列计算机作为第三代的标志？", "type": "choice",
             "options": ["A. IBM 360 系列", "B. Apple II", "C. Sun 工作站", "D. Dell 服务器"],
             "answer": "A", "why": "原文是以 IBM 公司研制成功的 360 系列计算机为标志。"},
            {"q": "第三代用____存储器淘汰了磁芯存储器。", "type": "fill",
             "options": [], "answer": "半导体", "why": "半导体存储器取代磁芯，体积和成本都更优。"},
        ],
        "light": False,
    },
    {
        "page": 42,
        "topic": "第四代：大规模集成",
        "en": "Fourth Generation (1971-?)",
        "one_line": "芯片越做越大，电脑从机房走进桌面和口袋。",
        "explain": [
            "1971 年之后是第四代，关键是超大规模集成电路（large-scale integration）：芯片技术上去了，一片硅片能装下成千上万个元件。",
            "于是个人计算机（PC）和工作站（workstation）出现了，苹果、Sun、戴尔这类新公司崛起，计算机成了可以在市场上买的商品。",
            "再往后是笔记本、平板和智能手机，人手一台可携带的“计算机”，算力从机房彻底搬进了口袋里。",
        ],
        "points": [
            {"term": "大规模集成电路", "en": "large-scale integration", "say": "一片芯片集成成千上万元件，是第四代的硬件基础。"},
            {"term": "个人计算机", "en": "PC", "say": "面向个人购买使用的计算机，从这一时期开始普及。"},
            {"term": "工作站", "en": "workstation", "say": "性能更强的专业桌面机，常用来做设计和科学计算。"},
            {"term": "便携设备", "en": "laptop / tablet / smart phone", "say": "笔记本、平板、智能手机，人人一台的便携计算机。"},
        ],
        "pitfall": "第四代在幻灯片里写作 1971-?，说明还没结束。",
        "quiz": [
            {"q": "第四代计算机的硬件基础是什么？", "type": "choice",
             "options": ["A. 真空管", "B. 晶体管", "C. 集成电路", "D. 大规模集成电路"],
             "answer": "D", "why": "原文写 Large-scale Integration，芯片技术进步极大。"},
            {"q": "幻灯片举出的第四代新兴公司是哪一组？", "type": "choice",
             "options": ["A. IBM、NEC、富士通", "B. Apple、Sun、Dell", "C. 三星、LG、索尼", "D. 联想、华为、浪潮"],
             "answer": "B", "why": "原文只列了 Apple、Sun、Dell 三家，其余公司未出现。"},
            {"q": "幻灯片把笔记本、平板和____并列为个人便携计算机。", "type": "fill",
             "options": [], "answer": "智能手机", "why": "原文 Laptops, Tablet Computers, and Smart Phones。"},
        ],
        "light": False,
    },
    {
        "page": 43,
        "topic": "并行计算与连网",
        "en": "Parallel Computing and Networking",
        "one_line": "一台算不快就多台一起算，再把机器连成网络共享资源。",
        "explain": [
            "并行计算（parallel computing）走的是“人多好干活”：让相互连接的中央处理器和／或存储单元一起工作，从而提高处理速度。",
            "连网（networking）走的是另一条路：以太网（Ethernet）把小型计算机连起来共享资源，1980 年代后期出现文件服务器，把一批 PC 串在一起。",
            "ARPANET 和局域网（LAN）一步步发展成了 Internet。并行是“一起算”，连网是“一起用”，两者合起来撑起了今天的数据中心。",
        ],
        "points": [
            {"term": "并行计算", "en": "parallel computing", "say": "多个处理单元或存储单元互联同时干活，用来提高速度。"},
            {"term": "以太网", "en": "Ethernet", "say": "把小型计算机连起来共享资源的网络技术。"},
            {"term": "局域网", "en": "LAN", "say": "一个范围内互连的计算机网络，与 ARPANET 汇成 Internet。"},
        ],
        "pitfall": "并行是同时算同一件事，连网是共享资源，别混。",
        "quiz": [
            {"q": "按这页的说法，并行计算靠什么提高处理速度？", "type": "choice",
             "options": ["A. 提高单个 CPU 主频", "B. 互联更多的处理单元或存储单元", "C. 减少内存容量", "D. 换更大的机箱"],
             "answer": "B", "why": "原文说靠互连的处理器和／或存储单元来提速。"},
            {"q": "幻灯片说 1980 年代后期把一批 PC 连在一起的是什么？", "type": "choice",
             "options": ["A. 文件服务器", "B. 共享打印机", "C. 磁带机", "D. 哑终端"],
             "answer": "A", "why": "原文 File servers connect PCs in the late 1980s。"},
            {"q": "由 ARPANET 和 LAN 发展而来的全球网络叫____。", "type": "fill",
             "options": [], "answer": "因特网", "why": "幻灯片写 ARPANET and LANs → Internet。"},
        ],
        "light": False,
    },
    {
        "page": 44,
        "topic": "高性能计算的四条路",
        "en": "",
        "one_line": "高性能计算机有四条路：并行、分布式、集群、云。",
        "explain": [
            "这页是个目录：高性能计算机不是某一台神机，而是四种做法——并行计算、分布式计算、集群计算、云计算，后面四页各讲一种。",
            "它们的共同目标都是把“一台机器不够用”变成“很多台一起用”，区别在机器怎么组织、任务怎么分、资源归谁管。",
            "先记住四个名字和大致分工，后面看到定义就不容易乱：并行靠处理器互联，分布式靠网络分工，集群像捆成一台，云按需租用。",
        ],
        "points": [
            {"term": "并行计算", "en": "parallel computing", "say": "多个处理器或存储单元同时工作，主要解决算得快的问题。"},
            {"term": "分布式计算", "en": "distributed computing", "say": "多台机器通过网络分工，各算一块再把结果合并。"},
            {"term": "集群计算", "en": "cluster computing", "say": "多台服务器对外表现成一台机器，强调可靠、可用、可管。"},
            {"term": "云计算", "en": "cloud computing", "say": "把资源汇成资源池，用户通过网络按需取用。"},
        ],
        "pitfall": "这四种不是互斥的等级，云里常常用到集群。",
        "quiz": [
            {"q": "这一页列出的高性能计算形态中，不包括哪一项？", "type": "choice",
             "options": ["A. 并行计算", "B. 分布式计算", "C. 集群计算", "D. 单片计算"],
             "answer": "D", "why": "四种是并行、分布式、集群、云计算，没有“单片计算”这一说。"},
        ],
        "light": True,
    },
    {
        "page": 45,
        "topic": "并行计算",
        "en": "Parallel Computing",
        "one_line": "并行计算就是同时用多份计算资源去解同一个问题。",
        "explain": [
            "并行计算（parallel computing）的定义很直白：同时使用多种计算资源、解决同一个计算问题的过程，关键在“同时”两个字。",
            "做法是把工作分离成离散的部分，各部分能同时推进；多个程序指令也能随时并及时执行，就像食堂开好几个窗口打饭。",
            "判断是不是真并行，看耗时：多计算资源下的总耗时要明显少于单个资源。如果拆完反而没变快，多半是拆分方式或瓶颈有问题。",
        ],
        "points": [
            {"term": "并行计算", "en": "parallel computing", "say": "同时使用多种计算资源求解同一问题的过程。"},
            {"term": "离散部分", "en": "discrete parts", "say": "把大工作切成互不依赖的小块，才可能同时开工。"},
            {"term": "耗时判据", "en": "elapsed time", "say": "多资源解题耗时少于单资源，是并行的直接判据。"},
        ],
        "pitfall": "拆出来的部分要能同时处理，串成一串就不算并行。",
        "quiz": [
            {"q": "按这页定义，并行计算强调的是？", "type": "choice",
             "options": ["A. 使用更贵的机器", "B. 同时使用多种计算资源", "C. 缩短程序代码", "D. 只用一颗 CPU"],
             "answer": "B", "why": "定义关键词是“同时使用多种计算资源解决计算问题”。"},
            {"q": "下面哪一条不是幻灯片列出的并行计算特征？", "type": "choice",
             "options": ["A. 把工作分离成离散部分", "B. 可同时执行多个程序指令", "C. 多资源耗时少于单资源", "D. 必须使用同一型号的机器"],
             "answer": "D", "why": "幻灯片只讲了三点特征，从未要求机器型号一致。"},
            {"q": "并行计算的前提是把工作分离成____部分。", "type": "fill",
             "options": [], "answer": "离散", "why": "只有彼此独立的小块，才能交给不同资源同时算。"},
        ],
        "light": False,
    },
    {
        "page": 46,
        "topic": "分布式计算",
        "en": "Distributed Computing",
        "one_line": "分布式计算把大任务切块，分给联网的多台机器算完再合并。",
        "explain": [
            "分布式计算是一门计算机科学，研究分布式系统：若干台通过网络互联的计算机，互相配合去完成一个共同的目标（项目）。",
            "过程分三步：把需要大量计算的项目数据分割成小块，由多台计算机分别计算，最后上传结果统一合并得出结论。",
            "它和并行的差别在“散”：机器可以异地、配置不同，靠网络协调，代价是通信和同步更麻烦，还要有人负责分任务。",
        ],
        "points": [
            {"term": "分布式计算", "en": "distributed computing", "say": "研究分布式系统的学科，靠多机配合完成一个共同目标。"},
            {"term": "分布式系统", "en": "distributed system", "say": "若干台通过网络互联、互相配合的计算机组成的系统。"},
            {"term": "三步流程", "en": "split / compute / merge", "say": "数据切块、多机分别计算、上传结果统一合并。"},
        ],
        "pitfall": "分布式强调多机联网协作，不只是多核并行。",
        "quiz": [
            {"q": "按这页定义，分布式系统的必要条件是？", "type": "choice",
             "options": ["A. 机器都放在同一机柜", "B. 若干计算机通过网络互联", "C. 每台机器型号相同", "D. 只用一台服务器"],
             "answer": "B", "why": "原文强调若干通过网联的计算机互相配合。"},
            {"q": "按这页的三步流程，最后一步是什么？", "type": "choice",
             "options": ["A. 把数据分割成小块", "B. 多台计算机分别计算", "C. 上传结果统一合并得出结论", "D. 断开网络"],
             "answer": "C", "why": "流程顺序是切块、分算、合并，合并才是收尾。"},
            {"q": "分布式计算中，需要大量计算的项目数据要先分割成____。", "type": "fill",
             "options": [], "answer": "小块", "why": "切成小块才能分给多台机器分别计算。"},
        ],
        "light": False,
    },
    {
        "page": 47,
        "topic": "集群计算",
        "en": "Cluster Computing",
        "one_line": "集群把一堆服务器伪装成一台，图的是可靠和好管。",
        "explain": [
            "集群（cluster）的定义有点绕：一组相互独立的服务器，在网络中表现为单一的系统，并且以单一系统的模式被管理。",
            "对客户来说它就像一台机器，看不见背后有几台服务器，却能拿到高可靠性的服务：坏一台，别的顶上。",
            "所以集群的卖点是三个“高”：高可靠性、高可用性、高可管理性。它不是为了让单次计算更快，而是让服务不停、好维护。",
        ],
        "points": [
            {"term": "集群", "en": "cluster", "say": "多台独立服务器对外表现为一个系统，并被统一管理。"},
            {"term": "单一系统", "en": "single system", "say": "用户只看到一个系统，看不到背后的多台服务器。"},
            {"term": "三个优点", "en": "reliability / availability", "say": "高可靠性、高可用性、高可管理性。"},
        ],
        "pitfall": "集群的目标是稳定可用，不是单纯追求算得快。",
        "quiz": [
            {"q": "集群对外的表现是什么？", "type": "choice",
             "options": ["A. 每台机器分别登录", "B. 表现为单一系统并被统一管理", "C. 只当备份用", "D. 必须同城部署"],
             "answer": "B", "why": "原文说以单一系统的模式加以管理，对外就是一台。"},
            {"q": "这页列出的集群优点不包括？", "type": "choice",
             "options": ["A. 高可靠性", "B. 高可用性", "C. 高可管理性", "D. 零成本"],
             "answer": "D", "why": "幻灯片只列了三个“高”，没有成本方面的说法。"},
            {"q": "集群的优点是高可靠性、高可用性和高____性。", "type": "fill",
             "options": [], "answer": "可管理", "why": "第三点是高可管理性，指整组机器能像一台那样维护。"},
        ],
        "light": False,
    },
    {
        "page": 48,
        "topic": "云计算",
        "en": "Cloud Computing",
        "one_line": "云计算就是把算力做成资源池，按需通过网络取用。",
        "explain": [
            "云计算（cloud computing）是一种资源交付和使用模式：通过网络获得应用所需的资源。你不用买机器，用多少取多少。",
            "核心是把大量联网的计算资源统一管理和调度，构成一个计算资源池，向用户按需服务。像自来水，拧开就有，不必自己打井。",
            "产业上分三级：云软件、云平台、云设备。手机里的网盘和在线文档属于云软件，机房里的服务器属于云设备。",
        ],
        "points": [
            {"term": "云计算", "en": "cloud computing", "say": "通过网络按需获取计算资源的交付与使用模式。"},
            {"term": "资源池", "en": "resource pool", "say": "把大量联网资源统一调度，形成按需分配的资源池。"},
            {"term": "三级分层", "en": "cloud software / platform / device", "say": "云软件、云平台、云设备。"},
        ],
        "pitfall": "云不是没有服务器，只是服务器换到别人机房。",
        "quiz": [
            {"q": "云计算最根本的特征是什么？", "type": "choice",
             "options": ["A. 必须本地安装", "B. 通过网络按需获得资源", "C. 只能用一台服务器", "D. 不需要操作系统"],
             "answer": "B", "why": "定义就是通过网络获得所需资源的交付与使用模式。"},
            {"q": "幻灯片把云计算产业分成哪三级分层？", "type": "choice",
             "options": ["A. 硬件、软件、服务", "B. 云软件、云平台、云设备", "C. 输入、处理、输出", "D. 前端、后端、中间件"],
             "answer": "B", "why": "原文三级分层写得很明确：云软件、云平台、云设备。"},
            {"q": "云计算的核心是把计算资源汇成资源____，按需服务。", "type": "fill",
             "options": [], "answer": "池", "why": "统一管理调度后形成计算资源池，再按需分给用户。"},
        ],
        "light": False,
    },
    {
        "page": 49,
        "topic": "计算思维与学科融合",
        "en": "",
        "one_line": "计算思维正在和化学、制造、神经、金融、社科合流。",
        "explain": [
            "这页也是个目录：计算化学、制造业、计算神经学、计算金融、计算社会科学，五个方向说明计算机早已不只是工具。",
            "它们的共同套路是先给现象建计算模型，再用机器去算，最后回到本学科解释结果——计算思维就这样渗进别的学科。",
            "所以学计算机不等于只会写代码；能把问题抽象成可计算的形式，才是这门课真正想给你的能力。",
        ],
        "points": [
            {"term": "计算思维", "en": "computational thinking", "say": "把问题抽象成可计算的形式，再交给机器求解的思路。"},
            {"term": "学科融合", "en": "interdisciplinary", "say": "计算机与化学、制造、神经、金融、社科交叉成新方向。"},
            {"term": "建模求解", "en": "modeling", "say": "先用计算模型描述现象，再靠算力求解、回到学科解释。"},
        ],
        "pitfall": "融合不是把别的学科改成计算机，而是互相借方法。",
        "quiz": [
            {"q": "这一页列出的融合方向中，不包括下列哪一项？", "type": "choice",
             "options": ["A. 计算化学", "B. 计算金融", "C. 计算神经学", "D. 计算文学"],
             "answer": "D", "why": "五项是计算化学、制造业、计算神经学、计算金融、计算社会科学。"},
        ],
        "light": True,
    },
    {
        "page": 50,
        "topic": "计算化学",
        "en": "Computational Chemistry",
        "one_line": "计算化学是不做实验、靠算来预测物质性质的化学。",
        "explain": [
            "计算化学（computational chemistry）是“实验之外的化学”：不做试管，靠计算获得物质的各种性质。",
            "本质上它的研究方法就是建立模型：把分子和反应抽象成可计算的模型，交给计算机去算，再回到化学里解释。",
            "应用面很广：材料、催化、生物化学等领域都用它先筛一遍候选方案，省下大量试错实验。",
        ],
        "points": [
            {"term": "计算化学", "en": "computational chemistry", "say": "通过计算获得物质性质的化学，可替代部分实验。"},
            {"term": "建模", "en": "modeling", "say": "把真实体系抽象成可计算的模型，是它的核心方法。"},
            {"term": "应用领域", "en": "materials / catalysis", "say": "材料、催化、生物化学等研究领域。"},
        ],
        "pitfall": "计算化学不是不要实验，而是先缩小实验范围。",
        "quiz": [
            {"q": "按幻灯片说法，计算化学的本质研究方法是？", "type": "choice",
             "options": ["A. 反复做实验", "B. 建立模型进而处理", "C. 只做数据统计", "D. 依靠随机猜测"],
             "answer": "B", "why": "原文说本质上是一种建立模型进而处理的方法。"},
            {"q": "计算化学的应用领域不包括？", "type": "choice",
             "options": ["A. 材料", "B. 催化", "C. 生物化学", "D. 天文观测"],
             "answer": "D", "why": "幻灯片只列了材料、催化、生物化学三个领域。"},
            {"q": "计算化学被形容为“____之外的化学”。", "type": "fill",
             "options": [], "answer": "实验", "why": "它靠计算代替部分实验来获得物质性质。"},
        ],
        "light": False,
    },
]

data.sort(key=lambda x: x["page"])

os.makedirs(OUT_DIR, exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

# ---------- 读回验证 ----------
with open(OUT, "r", encoding="utf-8") as f:
    back = json.load(f)

print("json.load OK, 页数 =", len(back))
print("页码顺序 =", [o["page"] for o in back])
print()

REQ = ["page", "topic", "en", "one_line", "explain", "points", "pitfall", "quiz", "light"]
problems = []

for o in back:
    pg = o["page"]
    miss = [k for k in REQ if k not in o]
    if miss:
        problems.append(f"p{pg} 缺字段 {miss}")
    if len(o.get("topic", "")) > 12:
        problems.append(f"p{pg} topic 超长 {len(o['topic'])}")
    if len(o.get("one_line", "")) > 34:
        problems.append(f"p{pg} one_line 超长 {len(o['one_line'])}")
    if len(o.get("pitfall", "")) > 40:
        problems.append(f"p{pg} pitfall 超长 {len(o['pitfall'])}")
    n_ex = len(o.get("explain", []))
    if not (2 <= n_ex <= 3):
        problems.append(f"p{pg} explain 段数 {n_ex}")
    for i, s in enumerate(o.get("explain", []), 1):
        if not (40 <= len(s) <= 85):
            problems.append(f"p{pg} explain[{i}] 字数 {len(s)}")
    n_pt = len(o.get("points", []))
    if not (2 <= n_pt <= 4):
        problems.append(f"p{pg} points 条数 {n_pt}")
    for i, p in enumerate(o.get("points", []), 1):
        if len(p.get("say", "")) > 45:
            problems.append(f"p{pg} points[{i}] say 字数 {len(p['say'])}")
        if not p.get("term") or "en" not in p:
            problems.append(f"p{pg} points[{i}] 缺 term/en")
    n_q = len(o.get("quiz", []))
    lo, hi = (1, 1) if o.get("light") else (2, 3)
    if not (lo <= n_q <= hi):
        problems.append(f"p{pg} quiz 题数 {n_q}（应为 {lo}-{hi}）")
    for i, q in enumerate(o.get("quiz", []), 1):
        if q.get("type") == "choice":
            if len(q.get("options", [])) != 4:
                problems.append(f"p{pg} quiz[{i}] 选项数 {len(q.get('options'))}")
            if q.get("answer") not in "ABCD":
                problems.append(f"p{pg} quiz[{i}] answer 非法")
        else:
            if "____" not in q.get("q", ""):
                problems.append(f"p{pg} quiz[{i}] 填空缺 ____")
        if len(q.get("why", "")) > 50:
            problems.append(f"p{pg} quiz[{i}] why 字数 {len(q['why'])}")

print("页码 topic                 light  one_line字  explain字数            points  quiz")
for o in back:
    ex = "/".join(str(len(s)) for s in o["explain"])
    print(f"{o['page']:>4} {o['topic']:<20} {str(o['light']):<6} {len(o['one_line']):>8} "
          f"{ex:<22} {len(o['points']):>6} {len(o['quiz']):>5}")

print()
if problems:
    print("!!! 需要修正：")
    for p in problems:
        print("  -", p)
else:
    print("全部字段与字数检查通过。")
