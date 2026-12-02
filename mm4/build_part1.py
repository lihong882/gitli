# -*- coding: utf-8 -*-
import json, io, sys

OUT = r"C:\Users\li091\Documents\deepseek-harness\default-workspace\mm4\part1.json"

nodes = [
 {"p":2,"d":1,"t":"计算机系统的组成","x":"一台电脑能干活，靠看得见的硬件和看不见的软件","e":"手机：屏幕电池是硬件，微信是软件","img":False},
 {"p":2,"d":2,"t":"硬件系统：主机＋外设","x":"负责运算和存储的那部分是主机，其余与外界打交道","e":"机箱里的主板、CPU、内存属于主机","img":False},
 {"p":2,"d":2,"t":"软件系统：系统＋应用","x":"指挥硬件干活的指令集合，分成两层","e":"Windows是系统软件，浏览器是应用软件","img":False},

 {"p":3,"d":1,"t":"计算机硬件的基本结构","x":"不管台式机还是手机，拆开都逃不出这几类部件","e":"","img":False},
 {"p":3,"d":2,"t":"五大基本组成部件","x":"按功能切成五块：输入、运算、控制、存储、输出","e":"键盘输入→CPU运算→屏幕输出","img":False},
 {"p":3,"d":3,"t":"中央处理器＝运算器＋控制器","x":"运算器和控制器总被合在一起，叫CPU","e":"课件虚线框里圈住的正是这两块","img":False},
 {"p":4,"d":2,"t":"主机与外设","x":"主机装CPU和内存，外设负责对外打交道","e":"硬盘、键盘、显示器都算外部设备","img":False},
 {"p":5,"d":2,"t":"三种外形，同一套结构","x":"台式机、笔记本、手机拆开看，零件种类几乎一样","e":"手机把实体键盘换成屏幕上的虚拟键盘","img":True},

 {"p":6,"d":1,"t":"中央处理器（CPU）","x":"计算机的“大脑”，一边算数一边指挥全场","e":"","img":False},
 {"p":6,"d":2,"t":"运算器（ALU）","x":"专门做算术和逻辑运算的部件","e":"加+、减-、乘*、除/，指标看字长和运算速度","img":False},
 {"p":6,"d":2,"t":"控制器：取指、解释、执行","x":"像指挥员，一步步把指令变成各部件动作","e":"先取指令，再解释含义，最后控制执行","img":False},
 {"p":6,"d":2,"t":"寄存器（register）","x":"CPU内部的临时高速存储单元，比内存还快","e":"分通用寄存器和专用寄存器两类","img":False},

 {"p":7,"d":1,"t":"存储器（memory）","x":"存程序和数据的地方，分内存和外存两层","e":"","img":False},
 {"p":7,"d":2,"t":"RAM：可读可写、断电即丢","x":"正在运行的程序和数据都住这里，一断电就清空","e":"没保存的Word文档，断电就没了","img":False},
 {"p":7,"d":2,"t":"ROM：只能读、断电不丢","x":"出厂就写好的内容，断电也留着","e":"存系统引导程序和基本I/O程序","img":False},
 {"p":8,"d":2,"t":"静态SRAM与动态DRAM","x":"DRAM靠电容存电、要不断刷新；SRAM不用刷新","e":"DRAM做内存条，SRAM做缓存Cache","img":True},
 {"p":8,"d":3,"t":"内存单元与地址","x":"每个单元存8位二进制数，靠编号找它","e":"单元编号38F04H、38F05H就是地址","img":False},
 {"p":9,"d":2,"t":"Cache：贴在CPU旁的缓存","x":"越靠近CPU越快越贵：CPU→Cache→内存→外存","e":"分L1、L2、L3三级，L1最快最小","img":True},

 {"p":10,"d":1,"t":"主板与总线","x":"所有部件都插在一块板子上，靠板上线路互相通话","e":"","img":False},
 {"p":11,"d":2,"t":"主板上的插槽与接口","x":"CPU、内存、硬盘、键鼠各有各的插口","e":"CPU芯片插槽、内存条插槽、SATA硬盘接口","img":True},
 {"p":12,"d":2,"t":"三组总线各管一件事","x":"地址总线报门牌，数据总线送货，控制总线发号令","e":"地址总线ABUS、数据总线DBUS","img":True},
 {"p":12,"d":3,"t":"PC、IR、MAR、MDR","x":"分别记着下一条指令的地址、当前指令、访存地址和数据","e":"程序计数器PC里存着下一条指令的地址","img":False},

 {"p":13,"d":1,"t":"程序的执行过程","x":"从人写的代码到CPU能跑的0和1，中间要过几道手","e":"","img":False},
 {"p":13,"d":2,"t":"源码到可执行文件四步","x":"预处理、编译、汇编、链接，一步换一种文件","e":"hello.c→hello.i→hello.s→hello.o→hello","img":True},

 {"p":15,"d":2,"t":"三级语言层层翻译","x":"高级语言像人话，汇编像缩写，机器码才是硬件认的","e":"高级语言程序经编译成汇编，再汇编成机器码","img":True},
 {"p":16,"d":2,"t":"CPU模型机与数据通路","x":"把CPU画成几条大路：数据、地址、控制各走各的","e":"黄色框是CPU，右边是存储器","img":True},
 {"p":17,"d":2,"t":"汇编语言与汇编器","x":"用助记符代替0和1，再由汇编器翻回机器码","e":"助记符mnemonic就是lw、add、store这类写法","img":False},

 {"p":18,"d":1,"t":"指令系统（ISA）","x":"一台CPU认得的所有指令，就是它的“方言”","e":"","img":False},
 {"p":18,"d":2,"t":"ISA：软硬件的分界线","x":"软件只按指令集写，不必管电路怎么实现","e":"同一份程序换个同ISA的CPU照样能跑","img":False},
 {"p":19,"d":2,"t":"为什么要有ISA","x":"早期软件直接对着硬件写，换个型号就跑不起来","e":"同一公司不同计算机产品，软件也不能通用","img":False},
 {"p":23,"d":2,"t":"指令＝操作码＋操作数","x":"前半段说干什么，后半段说要动哪些数据","e":"ADD R6,R2,R6：把R6和R2相加后写回R6","img":True},
 {"p":23,"d":3,"t":"16位指令的字段划分","x":"前4位是操作码，足够区分16条不同的指令","e":"0001 110 010 110 就是ADD R6,R2,R6","img":False},
 {"p":24,"d":2,"t":"完整ISA需要的四类指令","x":"会算、会比、会跳转，还得能停得下来","e":"算数+-*÷、逻辑and/or/not、条件转移、停机","img":False},

 {"p":25,"d":1,"t":"处理器架构","x":"CPU长成什么样，取决于它要处理什么数据","e":"","img":False},
 {"p":25,"d":2,"t":"架构由数据类型决定","x":"要处理的信息越复杂，处理器就得越复杂","e":"处理的数据不同，需要的指令就不同","img":False},
 {"p":26,"d":2,"t":"单核CPU的单操作数架构","x":"一次只取一个操作数，靠寄存器配合ALU算","e":"32位指令：op 6位、rs与rt各5位、imm 16位","img":True},
 {"p":27,"d":2,"t":"主流指令集（IP）","x":"不同厂家各有一套指令集，互相不通用","e":"x86、ARM、MIPS、Power、C6000、RISC-V","img":False},
 {"p":28,"d":2,"t":"RISC-V开放生态","x":"指令集开放，谁都能拿来设计自己的芯片","e":"RISC-V基金会成员众多；华为有灵犀LinxiISA","img":False},
]

# --- validation ---
problems = []
fields = {"p","d","t","x","e","img"}
prev = 0
for i, n in enumerate(nodes):
    if set(n) != fields:
        problems.append(f"#{i} 字段不对: {sorted(n)}")
    if not isinstance(n["p"], int) or n["p"] < prev:
        problems.append(f"#{i} 页码未升序: {n['p']}")
    prev = n["p"]
    if n["d"] not in (1,2,3):
        problems.append(f"#{i} 层级非法: {n['d']}")
    if not (1 <= len(n["t"]) <= 18):
        problems.append(f"#{i} 标题 {len(n['t'])} 字: {n['t']}")
    if len(n["x"]) > 60:
        problems.append(f"#{i} 解释 {len(n['x'])} 字: {n['t']}")
    if len(n["e"]) > 45:
        problems.append(f"#{i} 例子 {len(n['e'])} 字: {n['t']}")
    if n["d"] == 2 and not n["x"]:
        problems.append(f"#{i} d2 缺解释: {n['t']}")
    if not isinstance(n["img"], bool):
        problems.append(f"#{i} img 非布尔")

d1 = [(n["p"], n["t"]) for n in nodes if n["d"] == 1]
imgs = [n["p"] for n in nodes if n["img"]]

print("节点数:", len(nodes))
print("d1 数:", len(d1), d1)
print("img 数:", len(imgs), imgs)
print("d 分布:", {k: sum(1 for n in nodes if n["d"] == k) for k in (1,2,3)})
if problems:
    print("!! 问题:")
    for p in problems:
        print("  -", p)
else:
    print("校验通过")
    with io.open(OUT, "w", encoding="utf-8") as f:
        json.dump(nodes, f, ensure_ascii=False, indent=2)
    with io.open(OUT, encoding="utf-8") as f:
        back = json.load(f)
    assert back == nodes
    print("写回验证 OK:", OUT, "共", len(back), "个节点")
