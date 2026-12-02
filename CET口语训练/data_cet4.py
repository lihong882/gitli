# -*- coding: utf-8 -*-
"""CET-SET4 训练素材"""

SELF_INTRO = {
    "prompt": "每位考生发言 20 秒，两位考生依次进行。",
    "template": [
        ("姓名与身份", "My name is ______, and I am a first-year / second-year student at ______ University."),
        ("专业与一句解释", "I major in ______, mainly because ______."),
        ("一个具体的兴趣", "In my spare time I ______, and I have kept it for ______."),
        ("一句收尾", "I am taking this test to ______, and I hope we will have a good talk."),
    ],
    "model": (
        "Good morning. My name is Wang Lin, and I am a second-year student at Sichuan University. "
        "I major in civil engineering, mainly because I like seeing a drawing become a bridge. "
        "In my spare time I play badminton, and I have kept it for four years. "
        "I am taking this test to get used to speaking English under pressure, and I hope we will have a good talk."
    ),
    "tips": [
        "20 秒≈45—55 个词，四句话足够，不要背长段落。",
        "第一句放慢、抬头，让考官听清姓名和学校；最后一句一定说完，不要停在半句。",
        "不要报学号、籍贯、星座；不要用 My English is poor 开场。",
    ],
}

READING = [
    {
        "title": "Passage 1  The Library at Ten in the Evening",
        "text": (
            "At ten in the evening, the reading room of our library is still full. Some students are "
            "finishing their experiments; others are preparing for tomorrow's quiz. The air smells of "
            "coffee and old paper. I like this hour best, because the room is quiet in a special way. "
            "Nobody speaks, yet everyone is together. When someone leaves, a stranger quietly takes the "
            "empty seat, as if it had been booked. I usually spend forty minutes there before I go back "
            "to my dormitory. The clock on the wall is the only thing that makes a sound. It is not a long "
            "time, but it helps me calm down. Reading in a room full of busy people makes study feel less lonely."
        ),
        "focus": [
            "连读：still‿full / take‿the‿empty‿seat / in‿a‿room‿of",
            "重音：still FULL、NObody speaks、EVeryone is toGETHER（对比重音落在 nobody / everyone）",
            "易错词：library /ˈlaɪbrəri/（不是 libary）、quiet /ˈkwaɪət/、dormitory /ˈdɔːmətri/",
        ],
        "structure": ["场景（十点的阅览室）", "细节（声音、气味、座位）", "我的感受与结论"],
        "questions": [
            (
                "Why does the speaker like this hour best?",
                "Because the room is quiet but not empty. Nobody talks, yet everyone is working, and that "
                "shared silence makes him feel calm. He says reading among busy people makes study feel less "
                "lonely, so the hour is both restful and motivating for him.",
            ),
            (
                "What happens when someone leaves the reading room?",
                "A stranger quietly takes the empty seat, as if the seat had been booked in advance. This shows "
                "how crowded and how orderly the room is: people wait for a place without arguing, and the "
                "silence is never broken by the change.",
            ),
        ],
    },
    {
        "title": "Passage 2  Volunteering on Saturday Mornings",
        "text": (
            "Every Saturday morning I go to a community centre near my university. I teach children from "
            "migrant families to read simple English stories. At first I was nervous, because I had never "
            "taught anyone before. The children were noisy and easily distracted. So I learned to prepare "
            "games, songs and small prizes. Now the class runs for an hour and nobody wants to leave. The "
            "centre gives us a small room, a cupboard of old books and a lot of freedom. I do "
            "not get paid, and it takes two hours of my weekend, but I have gained something more useful "
            "than money. I have learned to explain an idea clearly, to stay patient, and to notice when "
            "someone is too shy to ask for help."
        ),
        "focus": [
            "连读：go‿to‿a / teach‿children / at‿first / an‿hour",
            "重音：EVery Saturday、AFter two hours、SHY（句末对比信息要有力）",
            "易错词：volunteer /ˌvɒlənˈtɪə/、migrant /ˈmaɪɡrənt/、distracted /dɪˈstræktɪd/",
        ],
        "structure": ["做什么（时间+地点+对象）", "困难与改变", "收获（三点并列）"],
        "questions": [
            (
                "What did the speaker find difficult at the beginning?",
                "He was nervous because he had never taught anyone, and the children were noisy and easily "
                "distracted. To deal with this, he learned to prepare games, songs and small prizes, so that "
                "the class could hold their attention and run smoothly for a full hour.",
            ),
            (
                "What has the speaker gained from volunteering?",
                "He has gained three things: the ability to explain an idea clearly, patience, and the "
                "awareness to notice when someone is too shy to ask for help. He thinks these are more useful "
                "than the money he would have earned in the same two hours.",
            ),
        ],
    },
    {
        "title": "Passage 3  Learning to Cook at Twenty",
        "text": (
            "My mother never let me into the kitchen when I was at home, so I arrived at university unable "
            "to cook anything except instant noodles. In my second month I decided to change that. I watched "
            "short videos, wrote down the steps, and practised one dish a week. My first tomato-and-egg dish "
            "was a disaster: too salty and badly burnt. But my roommates ate it anyway and told me honestly "
            "what was wrong. Six months later I can cook for four people. I still burn the rice sometimes, "
            "but now I know how to fix it. Cooking has taught me something "
            "that no lecture could: a skill grows only when you are willing to be bad at it for a while."
        ),
        "focus": [
            "连读：into‿the‿kitchen / arrived‿at‿university / good‿at‿it‿for‿a‿while",
            "重音：NEVer let me、DISaster、SIX months later（时间推进处重读）",
            "易错词：kitchen /ˈkɪtʃɪn/、recipe /ˈresəpi/、tomato /təˈmɑːtəʊ/",
        ],
        "structure": ["起点（不会做饭）", "过程（看视频、一周一道菜、失败）", "转折结论（技能需要容错）"],
        "questions": [
            (
                "How did the speaker learn to cook?",
                "He watched short videos, wrote down the steps, and practised one dish every week. He also "
                "relied on his roommates, who ate his failures and told him honestly what was wrong. After six "
                "months of this slow practice, he could cook for four people.",
            ),
            (
                "What does the speaker mean by the last sentence?",
                "He means that nobody can become skilful without a period of poor performance. His first dish "
                "was too salty and burnt, but that failure was part of learning. So a beginner should accept "
                "being bad at something for a while instead of giving up early.",
            ),
        ],
    },
    {
        "title": "Passage 4  A City That Rides Bicycles",
        "text": (
            "Ten years ago almost nobody in my city cycled to work. The roads belonged to cars, and cyclists "
            "were considered a nuisance. Then the local government painted bike lanes on the main streets and "
            "placed shared bicycles at every subway station. The change was surprisingly quick. Today, on a "
            "weekday morning, you can see office workers, students and delivery riders moving along the lanes "
            "in a steady stream. The air is a little cleaner and the streets are a little quieter. Even my "
            "father, who loved his car, bought a bicycle last year. What I like "
            "most is the feeling of belonging: when you ride in that stream, you are part of the city rather "
            "than stuck inside it."
        ),
        "focus": [
            "连读：cycled‿to‿work / in‿a‿steady‿stream / part‿of‿the‿city",
            "重音：TEN years ago、SURprisingly quick、PART of the city（对比重读）",
            "易错词：nuisance /ˈnjuːsns/、cyclist /ˈsaɪklɪst/、subway /ˈsʌbweɪ/",
        ],
        "structure": ["十年前的状况", "政策变化（车道+共享单车）", "今天的效果与个人感受"],
        "questions": [
            (
                "What change did the local government make?",
                "It painted bike lanes on the main streets and put shared bicycles at every subway station. "
                "The speaker stresses that the result came surprisingly quickly: today office workers, students "
                "and delivery riders use the lanes in a steady stream every weekday morning.",
            ),
            (
                "Why does the speaker enjoy riding in the city?",
                "Not mainly because it is cheap or healthy, but because of the feeling of belonging. Riding in "
                "the stream of cyclists makes him feel like part of the city, instead of being stuck inside a "
                "car or a bus, separated from the streets around him.",
            ),
        ],
    },
    {
        "title": "Passage 5  Why I Keep a Notebook",
        "text": (
            "I have carried a small notebook in my bag for three years. It is not a diary. I write down "
            "things I might otherwise forget: a sentence from a lecture, the name of a book a friend "
            "recommended, a question I could not answer at the time. Once a week I read the pages again. The "
            "pages are messy, and that is part of the point. Some "
            "notes are useless, but others have grown into essays, projects and even a part-time job. Writing "
            "by hand is slow, and that is exactly why it works. It forces me to decide what matters before the "
            "moment passes. My memory is not reliable, but my notebook never argues with me."
        ),
        "focus": [
            "连读：carried‿a‿small‿notebook / write‿down / at‿the‿time / grown‿into",
            "重音：THREE years、EXACTly why it works、NEVer argues（结尾幽默句降速）",
            "易错词：notebook /ˈnəʊtbʊk/、recommend /ˌrekəˈmend/、reliable /rɪˈlaɪəbl/",
        ],
        "structure": ["是什么（不是日记）", "写什么（三个具体例子）", "为什么手写有效（慢即筛选）"],
        "questions": [
            (
                "What kind of things does the speaker write down?",
                "Ordinary things he might forget: a sentence from a lecture, the title of a book a friend "
                "recommended, and a question he could not answer at the time. He reviews the pages once a week, "
                "and some of those notes later grow into essays and projects.",
            ),
            (
                "Why does the speaker prefer writing by hand?",
                "Because it is slow, and the slowness is useful. Writing by hand forces him to decide what "
                "matters before the moment passes, so the notebook works as a filter rather than a recorder. "
                "He adds that unlike his memory, the notebook never argues with him.",
            ),
        ],
    },
]

STATEMENTS = [
    {
        "prompt": "Describe a teacher who has influenced you. You will have 45 seconds to prepare and 1 minute to talk.",
        "outline": ["谁 + 外貌/说话方式（一句）", "一件具体的小事（不评价，只描述）", "这件事改变了我的什么（一句结论）"],
        "model": (
            "The teacher I remember most is my high school physics teacher, Mr. Chen. He was in his fifties, "
            "spoke slowly, and almost never used the textbook in class. Instead, he would put a simple object "
            "on the desk — a cup, a rubber band, a torch — and ask us what would happen next. We were allowed "
            "to be wrong, and we were often wrong. What impressed me was his patience: he would wait a full "
            "minute for an answer instead of filling the silence himself. From him I learned two things. First, "
            "a good question is worth more than a quick answer. Second, being slow is not the same as being "
            "stupid. I still try to ask better questions before I look for answers."
        ),
    },
    {
        "prompt": "Talk about the importance of managing your time. You will have 45 seconds to prepare and 1 minute to talk.",
        "outline": ["我以前怎么做（反面）", "一次失控的经历", "我改的两个习惯 + 效果"],
        "model": (
            "I used to believe that time management meant doing more things faster. Then I had a terrible week: "
            "three assignments, a club meeting and a cold, all at once. I finished nothing well. So I changed "
            "two habits. First, I plan tomorrow in three lines the night before: what must be done, what should "
            "be done, and what can wait. Second, I work in blocks of forty minutes with my phone in another "
            "room. The result is not that I do more; it is that I worry less. Good time management is really "
            "about choosing what to ignore. When you know what you are not going to do today, the rest of the "
            "day becomes much calmer and more productive."
        ),
    },
    {
        "prompt": "Describe a difficult choice you have made. You will have 45 seconds to prepare and 1 minute to talk.",
        "outline": ["两个选项各是什么（各有好处）", "我用的判断方法", "结果与现在的看法"],
        "model": (
            "Last winter I had to choose between a well-paid internship in another city and a research project "
            "with my favourite professor. The internship looked better on paper; the project interested me far "
            "more. I made a list of what each choice would give me in two years, and then I asked myself which "
            "one I would regret not doing. That question settled it: I chose the project. It was not a "
            "comfortable choice. My parents thought I was being unrealistic, and I earned almost nothing that "
            "term. But I learned how to run an experiment, write a report and admit my mistakes, and I now know "
            "what kind of work I want. For me, a difficult choice is usually a choice between two good things, "
            "and you can only judge it later."
        ),
    },
    {
        "prompt": "Should university students take part-time jobs? You will have 45 seconds to prepare and 1 minute to talk.",
        "outline": ["先给判断（有条件的是）", "一个自己的例子", "一条可操作的规则"],
        "model": (
            "Whether students should take part-time jobs depends on the job and on the student. A job that "
            "teaches you something — dealing with customers, meeting a deadline, working in a team — is worth "
            "more than a course you sleep through. But a job that only uses your hands for eight hours a day, "
            "for low pay, will quietly eat your study time. My own rule is simple: no more than ten hours a "
            "week, and never during exam weeks. I worked in a bookshop for one term and learned how to explain "
            "a product to a stranger in thirty seconds. That skill still helps me today. So I would say yes to "
            "part-time work, but only if you can name what you are learning."
        ),
    },
    {
        "prompt": "Describe a habit you would like to change. You will have 45 seconds to prepare and 1 minute to talk.",
        "outline": ["习惯 + 具体场景（几点、在哪里）", "为什么想改（一个具体后果）", "已经试过的两种办法 + 哪种有用"],
        "model": (
            "The habit I would most like to change is checking my phone the moment I wake up. It takes about "
            "ten minutes, but it decides the mood of the whole morning: I start with other people's news and "
            "other people's arguments, and my own plan is already behind. I have tried two things. First, I "
            "put the phone in my bag the night before, so I have to stand up to reach it. Second, I write "
            "down three things I want to finish that day before I unlock the screen. The second one works "
            "better, because it gives me something to do instead of something to avoid. I am not perfect at "
            "it. But on the mornings when I manage, I am calmer, and by nine o'clock I have already done "
            "something I chose."
        ),
    },
    {
        "prompt": "Describe a place in your city that you often go to. You will have 45 seconds to prepare and 1 minute to talk.",
        "outline": ["在哪里 + 什么样子（一句）", "多久去一次、什么时候去", "为什么是这里（不要只说好吃）"],
        "model": (
            "The place I go to most often is not a famous one. It is a small noodle shop behind the east gate "
            "of our campus, run by a couple who have been there for eleven years. I go there maybe twice a "
            "week, usually after a late class. The shop has six tables and one menu, and the wife remembers "
            "that I do not eat coriander. What I like is not only the food. It is the fact that nothing there "
            "is designed for me to look at: no screens, no music, no queue. People talk, or they eat quietly "
            "and leave. In a city where every space is trying to sell me something, that shop simply lets me "
            "sit. I think everyone needs one place like that, where you are not a customer but a regular."
        ),
    },
    {
        "prompt": "Describe the most useful app on your phone. You will have 45 seconds to prepare and 1 minute to talk.",
        "outline": ["是什么 + 用多久", "它解决的具体问题", "它不能做什么（保持客观）"],
        "model": (
            "The most useful app on my phone is not a social one. It is a simple flashcard app called Anki, "
            "which I use for vocabulary. Every morning on the bus I review about fifty words, and the app "
            "decides when I should see each one again. That is the clever part: it does not let me waste time "
            "on words I already know. I have used it for fourteen months, and my reading speed in English has "
            "clearly improved. Of course, an app cannot make you love a language. But it removes the boring "
            "part of memorising, which is exactly the part I used to give up on. For me, the best app is the "
            "one that makes a good habit easy to keep."
        ),
    },
]

INTERACTIONS = [
    {
        "scenario": "周末近郊一日游",
        "card": (
            "Suppose you and your partner are planning a one-day trip to a town near your university this "
            "Saturday. Discuss the plan and make a decision. You may talk about: where to go, how to get "
            "there, what to bring, and what to do if it rains."
        ),
        "tasks": ["确定目的地与出发时间", "分工（订票、买食物、查路线）", "给出一个备用方案"],
        "useful": [
            ("提建议", "How about ...? / Why don't we ...? / We could ... / I'd suggest we ..."),
            ("同意", "That sounds good. / I'm with you on that. / Fair enough."),
            ("保留意见", "I see your point, but ... / I'm not sure about that. / Wouldn't it be better to ...?"),
            ("推进", "OK, so we've agreed on ... / Let's move on to ... / The next question is ..."),
            ("收尾", "So, to sum up, we'll ... / I think we've covered everything."),
        ],
        "dialogue": [
            ("A", "Hi, do you have a minute? Let's talk about our weekend plan."),
            ("B", "Sure. I was thinking we could go to Qingcheng Mountain, but I'm not sure about the weather."),
            ("A", "I checked the forecast. Saturday will be sunny, about twenty degrees. Sunday might rain in the afternoon."),
            ("B", "Then Saturday is better. How do we get there? The train is fast, but the tickets may be sold out."),
            ("A", "We could take the early train at seven. I can book the tickets tonight on my phone."),
            ("B", "Good. What about food? The restaurants up there are expensive."),
            ("A", "Let's buy sandwiches and fruit at the supermarket near the gate on Friday evening."),
            ("B", "That works for me. Should we invite anyone else?"),
            ("A", "Two more people would be nice, but four is the limit for a taxi."),
            ("B", "Let's ask Lin. She has been there twice and knows the best path."),
            ("A", "Perfect. So, Saturday at seven, east gate. I'll send you the details tonight."),
            ("B", "Great. See you then."),
        ],
    },
    {
        "scenario": "给朋友挑生日礼物（预算 100 元）",
        "card": (
            "Your best friend's birthday is next week and you have 100 yuan to spend together. Discuss what "
            "to buy and make a decision. You may talk about: what he or she likes, the price, and whether to "
            "buy something useful or something fun."
        ),
        "tasks": ["先确认朋友的兴趣", "比较两三个方案与价格", "最后统一意见并分配任务"],
        "useful": [
            ("询问偏好", "What does she usually do at weekends? / Do you know if he likes ...?"),
            ("比较", "It's cheaper than ... but ... / On the other hand, ..."),
            ("折中", "We could split the cost. / What if we buy one big gift instead of two small ones?"),
            ("确认", "So we're agreed on ...? / Shall I order it tonight?"),
        ],
        "dialogue": [
            ("A", "So, what should we get for Xiao Yu? Her birthday is next Friday."),
            ("B", "She has been complaining about her desk lamp for weeks. Maybe a new one?"),
            ("A", "That's practical, but a lamp feels like something her parents would buy."),
            ("B", "True. What about a ticket to that photography exhibition she mentioned?"),
            ("A", "How much is it? We only have a hundred yuan between us."),
            ("B", "Eighty for two students. Then we'd have twenty left for a card and a coffee."),
            ("A", "That's a nice idea. She would remember the afternoon, not just the object."),
            ("B", "Then let's do that. I'll check the opening hours; you get the card."),
            ("A", "Deal. Shall we keep it a surprise until Friday?"),
            ("B", "Yes, and let's not post anything online. She always finds out."),
        ],
    },
    {
        "scenario": "准备一次课堂展示：校园食物浪费",
        "card": (
            "Your class will give a ten-minute presentation on food waste on campus. Discuss the plan with "
            "your partner and divide the work. You may talk about: what data to collect, who does which part, "
            "and how to end the presentation."
        ),
        "tasks": ["确定展示的三个部分", "决定数据怎么收集", "分工与时间节点"],
        "useful": [
            ("提出结构", "I think we could divide it into three parts: ..."),
            ("分配任务", "I'll take ... if you don't mind doing ..."),
            ("确认细节", "How long should that part be? / When do we meet again?"),
            ("收尾", "That's a solid plan. Let's meet on Thursday to put the slides together."),
        ],
        "dialogue": [
            ("A", "We need a plan for the presentation on food waste. Any ideas?"),
            ("B", "I'd start with numbers, then the reasons, then what students can do."),
            ("A", "That order makes sense. Where do we get the numbers, though?"),
            ("B", "The canteen manager might tell us how much they throw away each day. I can ask."),
            ("A", "Good. I'll take the second part — why so much food is wasted."),
            ("B", "Then I'll do the last part, the suggestions. But we need to keep it short."),
            ("A", "How long is each part? Ten minutes total, so three minutes each plus questions."),
            ("B", "Let's aim for two and a half minutes each and leave time for a short video."),
            ("A", "Fine. Can you send me your notes by Wednesday evening?"),
            ("B", "No problem. Let's meet on Thursday to put the slides together."),
        ],
    },
    {
        "scenario": "说服同伴一起参加暑期支教",
        "card": (
            "A student organization is recruiting volunteers for a two-week teaching programme in a rural "
            "primary school this summer. Discuss whether to join, and decide. You may talk about: time, cost, "
            "what you could teach, and what you might gain."
        ),
        "tasks": ["确认时间与花费是否可行", "各自能教什么", "决定参加与否并说明理由"],
        "useful": [
            ("试探", "Have you thought about ...? / Are you free for two weeks in July?"),
            ("顾虑", "The only problem is ... / I'm worried that ..."),
            ("回应顾虑", "That's a fair point, but we could ..."),
            ("决定", "So, are we doing it? / Let's sign up before Friday."),
        ],
        "dialogue": [
            ("A", "Have you seen the notice about the summer teaching programme?"),
            ("B", "Yes, but I'm not sure. Two weeks in July is right in the middle of my internship."),
            ("A", "The second group goes in August. That might fit your schedule better."),
            ("B", "Maybe. What would we actually teach?"),
            ("A", "English and art, I think. You're good at drawing; I could do pronunciation games."),
            ("B", "That sounds fun. What about the cost? The notice didn't say much."),
            ("A", "The organization covers transport and accommodation. We'd only pay for our own food."),
            ("B", "OK, that's reasonable. The only problem is my parents. They'll say it's a waste of a summer."),
            ("A", "My mother said the same. But two weeks isn't a whole summer, and it's something we can put on a CV."),
            ("B", "Fair enough. Let's sign up before Friday, then tell them together."),
        ],
    },
    {
        "scenario": "要不要一起参加每周英语角",
        "card": (
            "The student union is running an English corner every Friday evening this term. Discuss whether "
            "to join and how you would use it. You may talk about: time, your speaking level, and what you "
            "want to improve."
        ),
        "tasks": ["确认时间是否冲突", "说出各自的顾虑并互相回应", "决定参加频率，约好第一次"],
        "useful": [
            ("试探", "Have you seen the notice about ...? / Are you thinking of going?"),
            ("说顾虑", "I'm not sure. The problem is ... / I'd be worried about ..."),
            ("安慰与说服", "Half of them are worse than you. / You only need three questions prepared."),
            ("折中", "We could go every other week. / Let's try it once and decide."),
            ("约定", "So, this Friday at seven? / I'll meet you at the gate."),
        ],
        "dialogue": [
            ("A", "Did you see the poster for the English corner? Every Friday at seven."),
            ("B", "I saw it, but I'm not sure. My speaking is terrible, and I'd be embarrassed."),
            ("A", "Everyone there is a student, not a teacher. Half of them are worse than you."),
            ("B", "That's comforting. What do people actually do there?"),
            ("A", "From what I heard, they pick a topic, then talk in small groups for an hour."),
            ("B", "An hour of talking is a lot. I usually run out of things to say after five minutes."),
            ("A", "Then we could prepare three questions before we go. That's what I do in class."),
            ("B", "OK, but Friday is the only evening I don't have a lab. I'd like to keep some of it."),
            ("A", "We could go every other week and decide after a month."),
            ("B", "That sounds fair. And if it's useless, we stop without feeling guilty."),
            ("A", "Deal. So, this Friday at seven, at the east gate?"),
            ("B", "Yes. I'll bring the questions."),
        ],
    },
    {
        "scenario": "三周后的期末复习计划",
        "card": (
            "Final exams start in three weeks. Discuss how to plan your revision together. You may talk "
            "about: which subjects are hardest, how to divide the time, and how to keep each other on track."
        ),
        "tasks": ["排出三周的时间顺序", "确定一起复习与各自复习的部分", "定一个能执行的互相监督办法"],
        "useful": [
            ("提出顺序", "Let's do ... in the first week and ... in the last two."),
            ("分配", "I'll take ... if you can handle ..."),
            ("确认可行性", "Is two to five realistic for you? / How many days a week?"),
            ("监督", "How do we make sure we actually show up?"),
            ("收尾", "So: papers first, maths from next Monday."),
        ],
        "dialogue": [
            ("A", "Three weeks to the exams. How are you doing with advanced maths?"),
            ("B", "Badly. I understand the lectures but I can't finish the exercises in time."),
            ("A", "Same. Want to work on it together? Two people can check each other's mistakes."),
            ("B", "That would help. But I also have two papers to write."),
            ("A", "Then let's put the papers in the first week and maths in the last two."),
            ("B", "What about the mornings? I'm useless before nine."),
            ("A", "Then we meet at two in the library and work until five, three days a week."),
            ("B", "And on the other days I revise alone, so I don't lose time travelling."),
            ("A", "Good. How do we make sure we actually show up?"),
            ("B", "We could send each other one photo of the desk at two o'clock. Stupid, but it works."),
            ("A", "I'll take it. So: papers first, maths from next Monday, library at two."),
            ("B", "And if one of us is late twice, the other gets a free lunch."),
        ],
    },
]
