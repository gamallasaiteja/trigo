# MINDematics S01E01 "The History of Business" - revised, trimmed narration (v2).
# Each entry drives one block of the video. 'stamps' maps a line index to
# on-screen milestone chips that appear when that line is spoken.

TITLE = "THE HISTORY OF BUSINESS"
SUBTITLE = "HOW TRADE BUILT THE MODERN WORLD"
CREATOR = "SAI TEJA GAMALLA"

SCRIPT = [
    # ---------------------------------------------------------------- PROLOGUE
    dict(kind="seg", scene="prologue", chapter="PROLOGUE", shots=['wake', 'vanish', 'alone', 'survive', 'idea', 'juggle', 'tript', 'grow', 'business'], lines=[
        "Imagine waking up tomorrow in a world without businesses.",
        "No supermarkets. No restaurants. No banks. No smartphones.",
        "If you wanted food, you might have to grow it yourself. If you wanted clothes, you might have to make them.",
        "For much of human history, survival depended on what individuals and their communities could produce.",
        "But somewhere along the way, humanity discovered something extraordinary.",
        "We didn't have to do everything ourselves.",
        "We could specialise. We could exchange. We could collaborate.",
        "And from these simple ideas emerged something that would transform civilisation.",
        "Business.",
    ]),
    dict(kind="seg", scene="world8", chapter="PROLOGUE", shots=['delivery', 'split', 'rewind'], lines=[
        "Today, a product made thousands of kilometres away can arrive at your door within days. And some corporations are valued at trillions of dollars.",
        "So how did humanity go from exchanging grain and tools to global corporations, financial markets and artificial intelligence?",
        "To find out, we need to travel back thousands of years.",
    ]),
    dict(kind="title"),

    # ---------------------------------------------------------------- CHAPTER 1
    dict(kind="chapter", num="CHAPTER 1", title="The beginning of business", dates="10,000 BCE – 3000 BCE"),
    dict(kind="seg", scene="world1", chapter="CH 1 · THE BEGINNING OF BUSINESS", shots=['plant', 'domestic', 'surplus', 'trades'], lines=[
        "Around twelve thousand years ago, humanity began one of the most significant transformations in its history: the Agricultural Revolution.",
        "Communities began cultivating crops, domesticating animals and settling in permanent places.",
        "Agriculture introduced an important economic possibility. Surplus.",
        "When not everyone had to spend all their time producing food, people could specialise. Some became farmers. Others became potters, builders, weavers and toolmakers.",
    ], stamps={0: [("c. 10,000 BCE", "Agricultural Revolution")]}),
    dict(kind="seg", scene="specialise", chapter="CH 1 · THE BEGINNING OF BUSINESS", shots=['twovill', 'swap', 'division'], lines=[
        "Imagine two villagers. One is good at growing wheat. The other is good at making tools.",
        "Instead of each producing everything, they specialise and exchange. Both benefit.",
        "Economists call this the division of labour.",
    ]),
    dict(kind="seg", scene="world2", chapter="CH 1 · THE BEGINNING OF BUSINESS", shots=['market', 'citygrow'], lines=[
        "Exchange itself was not new. What agriculture enabled was larger, more permanent and more complex economic systems.",
        "Villages grew into towns. Towns grew into cities.",
    ], stamps={1: [("c. 4000 BCE", "Growth of early cities")]}),
    dict(kind="seg", scene="tablet", chapter="CH 1 · THE BEGINNING OF BUSINESS", shots=['scribe', 'accounts', 'sheet', 'measure'], lines=[
        "By around 3300 BCE, in Mesopotamia, people were recording grain, livestock and other goods on clay tablets.",
        "Some of humanity's earliest surviving written records were not poems or stories. They were accounts.",
        "Thousands of years before spreadsheets, humans were already keeping books.",
        "But as trade became more complex, we needed a better way to measure value.",
    ], stamps={0: [("c. 3300 BCE", "Early written economic records")]}),

    # ---------------------------------------------------------------- CHAPTER 2
    dict(kind="chapter", num="CHAPTER 2", title="The invention of money", dates="3000 BCE – 500 CE"),
    dict(kind="seg", scene="barter", chapter="CH 2 · THE INVENTION OF MONEY", lines=[
        "Imagine you are a farmer with a bag of wheat, and you need shoes.",
        "But the shoemaker doesn't need wheat. The shoemaker needs a tool.",
        "So first you must find a toolmaker who wants wheat, trade for a tool, and only then trade for shoes.",
        "Economists call this the double coincidence of wants. Ancient societies also relied on credit and obligations, but the example shows a problem that money helps solve.",
    ]),
    dict(kind="seg", scene="functions", chapter="CH 2 · THE INVENTION OF MONEY", lines=[
        "Across civilisations, people used grain, silver, shells and precious metals to represent value.",
        "Money came to serve three functions: a medium of exchange, a unit of account, and a store of value.",
    ], stamps={0: [("Mesopotamia", "Commodity money & units of account")]}),
    dict(kind="seg", scene="coins", chapter="CH 2 · THE INVENTION OF MONEY", lines=[
        "In the late seventh century BCE, in Lydia, in what is now Türkiye, some of the earliest known coins appeared, struck from electrum, a natural alloy of gold and silver.",
        "Money let people accumulate wealth, extend credit and finance the future.",
    ], stamps={0: [("c. 7th century BCE", "Early electrum coinage in Lydia")]}),
    dict(kind="seg", scene="hammurabi", chapter="CH 2 · THE INVENTION OF MONEY", lines=[
        "Rules mattered too. Around 1750 BCE, the Code of Hammurabi in Babylon set out provisions on debts, wages and contracts.",
        "Money helped people exchange value. Rules helped set expectations. And soon, business would cross borders.",
    ], stamps={0: [("c. 1750 BCE", "Hammurabi's commercial laws")]}),

    # ---------------------------------------------------------------- CHAPTER 3
    dict(kind="chapter", num="CHAPTER 3", title="When business crossed borders", dates="Ancient world – 1500 CE"),
    dict(kind="seg", scene="trademap", chapter="CH 3 · WHEN BUSINESS CROSSED BORDERS", lines=[
        "Long before aeroplanes or the internet, humanity built international commercial networks.",
        "The Silk Roads linked Asia, the Middle East and Europe. The Indian Ocean linked East Africa, Arabia, India, Southeast Asia and China.",
        "Silk, spices, textiles and ceramics travelled enormous distances, because something common in one region could be precious in another.",
    ], stamps={1: [("Ancient – medieval", "Silk Roads & Indian Ocean trade")]}),
    dict(kind="seg", scene="world3", chapter="CH 3 · WHEN BUSINESS CROSSED BORDERS", lines=[
        "But long-distance trade raised hard questions. How do you finance a voyage? How do you pay someone thousands of kilometres away? What if your ship sinks?",
        "Over centuries, merchants answered with credit, partnerships, bills of exchange and insurance.",
    ], stamps={1: [("Medieval era", "Merchant partnerships, banking & insurance")]}),
    dict(kind="seg", scene="ledger", chapter="CH 3 · WHEN BUSINESS CROSSED BORDERS", lines=[
        "In 1494, the Italian mathematician Luca Pacioli published a description of double-entry bookkeeping. He did not invent it, but he helped spread it.",
        "Businesses could now track what they owned, what they owed, and how every transaction changed their position.",
        "Yet one limit remained. How large could a business grow on the wealth of one merchant, or one family?",
    ], stamps={0: [("1494", "Double-entry bookkeeping described")]}),

    # ---------------------------------------------------------------- CHAPTER 4
    dict(kind="chapter", num="CHAPTER 4", title="The birth of the corporation", dates="1600 – 1750"),
    dict(kind="seg", scene="world4", chapter="CH 4 · THE BIRTH OF THE CORPORATION", lines=[
        "In 1600, the English East India Company was chartered. In 1602, the Dutch East India Company, the VOC, was founded: a landmark in the evolution of the modern corporation.",
        "Picture a fleet bound for the other side of the world. The voyage is expensive, it may take years, and the ships may never return.",
    ], stamps={0: [("1600", "English East India Company"), ("1602", "Dutch East India Company (VOC)")]}),
    dict(kind="seg", scene="jointstock", chapter="CH 4 · THE BIRTH OF THE CORPORATION", lines=[
        "But if hundreds of investors each contribute a little, together they can finance what none could afford alone, and each owns a share.",
        "When those shares can be traded, as they were in Amsterdam, ownership can change hands while the enterprise carries on.",
        "Capital could be pooled, risk could be spread, and ownership could separate from management.",
    ], stamps={1: [("1602 onwards", "Active share trading in Amsterdam")]}),
    dict(kind="seg", scene="power", chapter="CH 4 · THE BIRTH OF THE CORPORATION", lines=[
        "But this chapter has a darker side. These companies raised armies, governed territory, took part in colonial exploitation, and profited from coercion and slavery.",
        "The history of business is also a history of power: who controls markets, who benefits, and who bears the costs.",
        "Capital had changed how businesses were financed. Machines were about to change how they produced.",
    ]),

    # ---------------------------------------------------------------- CHAPTER 5
    dict(kind="chapter", num="CHAPTER 5", title="The Industrial Revolution", dates="1760 – 1900"),
    dict(kind="seg", scene="world5", chapter="CH 5 · THE INDUSTRIAL REVOLUTION", lines=[
        "For thousands of years, production depended on human and animal muscle.",
        "Beginning in eighteenth-century Britain, that changed. Machines transformed textiles. Steam engines supplied power. Factories gathered workers and machinery under one roof.",
        "In 1769, James Watt patented a major improvement to the steam engine. By 1830, steam railways were connecting factories to distant markets.",
        "Industrialisation reshaped society. People moved to cities, wage labour spread, and whole industries were born, along with harsh working conditions, pollution and new inequalities.",
        "The law changed too. Britain's limited-liability acts of 1855 and 1856 let shareholders limit their losses to what they had invested, making investment attractive to many more people.",
    ], stamps={1: [("c. 1760", "Industrial Revolution")],
               2: [("1769", "Watt's steam engine patent"), ("1825 / 1830", "Stockton & Darlington; Liverpool & Manchester railways")],
               4: [("1855–56", "British limited-liability legislation")]}),
    dict(kind="seg", scene="billion", chapter="CH 5 · THE INDUSTRIAL REVOLUTION", lines=[
        "In 1901, U.S. Steel was formed with a capitalisation of over one billion dollars, widely recognised as the world's first billion-dollar corporation.",
        "But owning machines and employing thousands of people raised a new question. How do you manage it all?",
    ]),

    # ---------------------------------------------------------------- CHAPTER 6
    dict(kind="chapter", num="CHAPTER 6", title="The science of management", dates="1900 – 1950"),
    dict(kind="seg", scene="assembly", chapter="CH 6 · THE SCIENCE OF MANAGEMENT", lines=[
        "In 1911, Frederick Winslow Taylor published The Principles of Scientific Management, arguing that work could be measured and improved. Critics said it treated workers like parts of a machine.",
        "Between 1913 and 1914, Ford introduced the moving assembly line at Highland Park. Instead of workers moving around the car, the car moved past the workers.",
    ], stamps={0: [("1911", "Scientific Management")], 1: [("1913", "Ford's moving assembly line")]}),
    dict(kind="seg", scene="forddata", chapter="CH 6 · THE SCIENCE OF MANAGEMENT", lines=[
        "The time to assemble a Model T fell from about twelve and a half hours to about ninety-three minutes. A reduction of nearly eighty-eight percent.",
        "Ford had not just built a car. It had built a better system for building cars.",
        "Innovation is not always a new product. Sometimes, it is a better way of producing, delivering or organising.",
    ]),
    dict(kind="seg", scene="world6", chapter="CH 6 · THE SCIENCE OF MANAGEMENT", lines=[
        "Through the twentieth century, management became a profession, with departments for finance, marketing, operations and strategy. The professional manager had arrived.",
        "And these organisations were about to expand across the planet.",
    ], stamps={0: [("1914", "Ford's $5 working day"), ("20th century", "Professional management")]}),

    # ---------------------------------------------------------------- CHAPTER 7
    dict(kind="chapter", num="CHAPTER 7", title="Business goes global", dates="1947 – 1995"),
    dict(kind="seg", scene="world7", chapter="CH 7 · BUSINESS GOES GLOBAL", lines=[
        "One of the most important innovations in modern business was not a computer or a smartphone. It was a metal box.",
        "In 1956, a converted tanker called the Ideal X sailed from Newark to Houston carrying fifty-eight containers, a voyage associated with the entrepreneur Malcom McLean.",
        "Before containers, cargo was loaded piece by piece. Standard boxes could move between ships, trucks and trains with far less handling.",
    ], stamps={1: [("1956", "Ideal X container voyage")]}),
    dict(kind="seg", scene="supply", chapter="CH 7 · BUSINESS GOES GLOBAL", lines=[
        "Businesses could design in one country, source components from another, and sell somewhere else entirely. A modern smartphone may involve hundreds of suppliers across many countries.",
        "Trade rules expanded alongside: the General Agreement on Tariffs and Trade in 1947, and the World Trade Organization in 1995.",
        "Containers had transformed the movement of goods. Another revolution was transforming the movement of information.",
    ], stamps={1: [("1947", "General Agreement on Tariffs and Trade"), ("1995", "World Trade Organization established")]}),

    # ---------------------------------------------------------------- CHAPTER 8
    dict(kind="chapter", num="CHAPTER 8", title="The digital revolution", dates="1969 – 2020"),
    dict(kind="seg", scene="network", chapter="CH 8 · THE DIGITAL REVOLUTION", lines=[
        "In 1969, the first message travelled over ARPANET. In 1989, Tim Berners-Lee proposed the World Wide Web, which opened to the public in 1991.",
        "In 1995, Amazon launched as an online bookstore. Facebook followed in 2004, Amazon Web Services in 2006, Airbnb in 2008, and Uber in 2009.",
    ], stamps={0: [("1969", "ARPANET"), ("1989 / 1991", "World Wide Web proposed / public")],
               1: [("1995", "Amazon launches"), ("2006", "AWS launches"), ("2008 / 2009", "Airbnb / Uber founded")]}),
    dict(kind="seg", scene="platform", chapter="CH 8 · THE DIGITAL REVOLUTION", lines=[
        "Many of these represent a powerful business model: the digital platform.",
        "Airbnb connects hosts and travellers. Uber connects drivers and riders. Rather than owning every resource, a platform coordinates resources owned by others.",
        "Software has another unusual property. Once it is built, an extra digital copy costs very little, so digital businesses can scale very differently from factories.",
    ]),
    dict(kind="seg", scene="world8", chapter="CH 8 · THE DIGITAL REVOLUTION", lines=[
        "Machines transformed physical labour. Computers transformed information. The internet transformed connectivity.",
        "But what if technology could perform tasks that once required human intelligence?",
    ]),

    # ---------------------------------------------------------------- CHAPTER 9
    dict(kind="chapter", num="CHAPTER 9", title="The age of artificial intelligence", dates="2022 – the future"),
    dict(kind="seg", scene="ai", chapter="CH 9 · THE AGE OF ARTIFICIAL INTELLIGENCE", lines=[
        "In November 2022, ChatGPT was released to the public, bringing generative artificial intelligence into the mainstream.",
    ], stamps={0: [("2022", "ChatGPT public release")]}),
    dict(kind="seg", scene="automation", chapter="CH 9 · THE AGE OF ARTIFICIAL INTELLIGENCE", lines=[
        "Machines helped us produce goods. Computers helped us process information. The internet helped us distribute it.",
        "Artificial intelligence is increasingly helping with language, reasoning, creativity and decision-making.",
    ]),
    dict(kind="seg", scene="aiquestions", chapter="CH 9 · THE AGE OF ARTIFICIAL INTELLIGENCE", lines=[
        "Every transformation raises new questions. What happens to workers whose tasks are automated?",
        "Who captures the value that AI creates? Will it open new paths for entrepreneurs, or concentrate power further?",
        "We do not yet know. But history suggests that whenever humanity finds a new way to produce, coordinate or exchange value, business changes with it.",
    ]),

    # ---------------------------------------------------------------- CHAPTER 10
    dict(kind="chapter", num="CHAPTER 10", title="What 12,000 years of business teach us", dates=""),
    dict(kind="seg", scene="recap", chapter="CH 10 · WHAT 12,000 YEARS TEACH US", lines=[
        "Look back at the journey. Agriculture created surplus. Specialisation raised productivity. Money measured value. Trade connected civilisations.",
        "Corporations pooled capital. Machines transformed production. Management transformed coordination. Containers connected supply chains, the internet transformed distribution, and AI is beginning to transform intellectual work.",
    ]),
    dict(kind="seg", scene="ages", chapter="CH 10 · WHAT 12,000 YEARS TEACH US", lines=[
        "Each transformation brought new opportunities, and new challenges.",
        "Yet one principle remains. A sustainable business must create value for others, and capture enough of that value to keep going.",
        "The tools, the scale and the speed have changed. The challenge remains remarkably familiar.",
    ]),

    # ---------------------------------------------------------------- EPILOGUE
    dict(kind="chapter", num="EPILOGUE", title="Business meets governance", dates=""),
    dict(kind="seg", scene="governance", chapter="EPILOGUE · BUSINESS MEETS GOVERNANCE", lines=[
        "But there is another dimension to this story. As businesses evolved, so did governments.",
        "When businesses grew, they needed management. When societies grew, they needed governance. Businesses built financial systems to manage capital. Governments built fiscal systems to manage public resources.",
        "Yet a government is not simply a business, and a citizen is not simply a customer. Governance involves rights, justice, representation and accountability.",
        "Perhaps these two institutions can still learn from each other. Which leaves us with two questions.",
    ]),
    dict(kind="seg", scene="questions", chapter="EPILOGUE · BUSINESS MEETS GOVERNANCE", lines=[
        "First: what is the most transformative innovation in the history of business?",
        "And second: what parallels can we draw between the evolution of business and the evolution of governance?",
    ]),
    dict(kind="seg", scene="closing", chapter="", lines=[
        "Tell us what you think, and why. Challenge our arguments, and each other's.",
        "Because the purpose of Mindematics is not to tell you what to think, but to give you more reasons to think.",
        "Next time: how does a business actually work?",
        "Until then. Learn. Understand. Question. This is Mindematics.",
    ]),
    dict(kind="end"),
]

CHANGES = [
    "Runtime: narration tightened to ~1,700 words; with the scratch voice, pauses and title cards the cut runs 17:11 (target 15–18 min). A faster human read will need visual holds rather than more words.",
    "Epilogue: business/government parallels reduced from four pairs to two (Episode 6 covers the rest).",
    "Chapter 4: the four 'power' questions folded into one sentence.",
    "Chapter 5: railway dates (1825, 1830) moved to on-screen milestones; narration keeps 'by 1830'.",
    "Chapter 2: the three functions of money are summarised in one line and detailed on screen.",
    "Chapter 2: Lydian coins now 'late seventh century BCE' and 'electrum'.",
    "Chapter 2: shoemaker example made gender-neutral ('The shoemaker needs a tool').",
    "Chapter 6: Ford's moving line dated 'between 1913 and 1914' (phased in from late 1913).",
    "Chapter 7: WTO (1995) and GATT (1947) are now narrated; chapter dates widened to 1947–1995.",
    "Chapter 7: added a transition into Chapter 8, matching the other chapters.",
    "Chapter 8: Douyin (2016) cut — not narrated, and overlaps Episode 3's network-effects material.",
    "Prologue: brand-name list (Amazon, Uber) trimmed; brands now appear where they are dated (Ch 8).",
]
