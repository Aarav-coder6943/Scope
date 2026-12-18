"""Real, curated educational content served by the API.

Kept deliberately free of AI so these features stay reliable (and quota-free)
even when the Gemini free tier is rate-limited. Facts are conservative and
timeless; anything that changes year to year is described with a pointer to
official sources rather than a hardcoded claim.
"""

RESOURCES = [
    {
        "id": "choosing-stream",
        "icon": "compass",
        "category": "Stream Selection",
        "title": "Choosing Your Stream After Class 10",
        "summary": "A practical way to choose between Science, Commerce, Arts and Vocational — without panic.",
        "body": [
            "There is no single 'best' stream — only the best fit for your strengths, interests and the life you want. Start with three questions: Which subjects do I genuinely enjoy? Which subjects do I perform well in without extraordinary strain? What kind of work sounds interesting to me — building things, analysing, creating, helping people, organising?",
            "Science (PCM/PCB) opens engineering, medical, research and data paths, but requires steady maths or biology foundations. Commerce (with or without Maths) leads to accounting, finance, business, economics and CA/CS routes. Arts/Humanities covers civil services, law, design, psychology, journalism, social sciences and more — fields that value writing, reasoning and people skills. Vocational streams (ITI, polytechnic, design, hospitality, trades) lead to hands-on careers with earlier earning and strong demand.",
            "A common myth: choosing Arts 'limits' you. In reality, many top civil servants, designers, lawyers and managers come from humanities backgrounds; many engineers later move into management or policy. Your stream after Class 10 is a strong preference, not a life sentence — switching at the undergraduate level is normal.",
            "Before deciding, talk to one person actually working in a field you're curious about, and try a small self-study project in it for two weeks. Nothing reveals fit faster than real contact with the work itself.",
        ],
    },
    {
        "id": "career-exploration",
        "icon": "target",
        "category": "Career Guidance",
        "title": "How to Explore Careers for Real (Not Just Read About Them)",
        "summary": "Career clarity comes from small experiments, not from worrying.",
        "body": [
            "Reading about careers is passive; testing them is active. Pick one career that interests you each month and run a two-week micro-experiment: a small free online course, a simple project, an article written by a working professional, or a 15-minute conversation with someone in that role.",
            "Track what you notice while doing the experiment: Did time pass quickly? Did you like the day-to-day tools, or only the idea of the outcome? Would you still do this on a hard day? These signals are more honest than any aptitude label.",
            "Build a simple record: for each career you explore, note the skills it demands, the typical education route, what a regular workday looks like, and how you felt doing your experiment. Over a year this becomes a genuinely useful personal career file — far better than a generic aptitude printout.",
            "Be sceptical of anyone who guarantees a career 'suited perfectly' to your personality. Good guidance narrows options and suggests experiments; the decision, and the effort behind it, stays yours.",
        ],
    },
    {
        "id": "study-skills",
        "icon": "book",
        "category": "Learning",
        "title": "Study Techniques That Actually Work",
        "summary": "Active recall, spaced repetition and past papers beat re-reading — every time.",
        "body": [
            "Re-reading and highlighting feel productive but barely improve long-term recall. The research-backed heavyweights are: active recall (testing yourself on what you remember), spaced repetition (reviewing at growing intervals), interleaving (mixing problem types in one sitting) and explaining in your own words (the Feynman technique).",
            "A simple session that works: 5 minutes recalling everything you remember from last session without looking; 20 minutes of focused study; 15 minutes solving problems from that topic WITHOUT notes; 5 minutes noting what you got wrong and why. Errors are data, not failures.",
            "Past papers under timed conditions are the single best exam preparation in the final month. Do one, check honestly, then redo only the questions you missed a few days later.",
            "Sleep is a study tool: memory consolidation happens during sleep. An extra hour of sleep before an exam usually beats an extra hour of cramming.",
        ],
    },
    {
        "id": "exam-stress",
        "icon": "heart",
        "category": "Wellness",
        "title": "Managing Exam Stress",
        "summary": "Some stress sharpens you; too much blanks you. Here's how to stay on the useful side.",
        "body": [
            "A moderate amount of stress actually improves performance — it sharpens focus. The problem starts when anxiety becomes so large that you cannot think at all, or when stress destroys your sleep for more than a few nights.",
            "Grounding techniques work because they pull attention away from catastrophic thoughts: the 4-7-8 breath (inhale 4, hold 7, exhale 8), naming five things you can see, or a two-minute walk. Use them before they are needed, not at the breaking point.",
            "Shrink the problem: 'I have to finish the whole syllabus' freezes you; 'I will do chapter 4 questions for 40 minutes' moves you. Big vague fears respond to small specific actions.",
            "If stress is affecting your sleep, appetite or mood for weeks — tell a parent, teacher or counsellor early. Asking for help is a skill, not a weakness.",
        ],
    },
    {
        "id": "competitive-exams",
        "icon": "trophy",
        "category": "Opportunities",
        "title": "Olympiads, Scholarships & Competitive Exams: A Realistic Map",
        "summary": "What's worth considering in classes 8-12, and how to avoid fake 'guaranteed success' traps.",
        "body": [
            "School-level olympiads (Maths, Science, English, Cyber — run by organisations such as SOF and similar bodies) are low-cost ways to benchmark yourself nationally. They are useful as practice and confidence, not as make-or-break milestones.",
            "For students aiming at engineering or medical entrances, JEE and NEET are the major national gates; CUET serves central universities; CLAT serves law; NATA/UCEED/NID/NIFT serve design and architecture. You do not need to prepare for all of them — pick routes that match your actual stream and interest.",
            "Be wary of coaching advertising 'guaranteed ranks' or demanding large fees early. No one can guarantee a rank. A good institute (or self-study with past papers) helps with structure and practice; the preparation still has to be yours.",
            "Scholarship and exam rules change from year to year — always verify details on the official exam website before preparing or paying anything.",
        ],
    },
    {
        "id": "after-class-12",
        "icon": "gradCap",
        "category": "Higher Education",
        "title": "Beyond Class 12: Routes Worth Knowing",
        "summary": "Degrees are one path among several — diplomas, skilling and entrepreneurship count too.",
        "body": [
            "The standard route (bachelor's degree after Class 12) is well known: engineering via JEE-related entrances, medical via NEET, design/architecture/design entrances, law via CLAT and others, commerce and arts degrees via university admissions and CUET where applicable.",
            "Less-discussed routes: diplomas and polytechnics (hands-on, 3 years, strong employment), skill certifications in IT, electronics, animation, healthcare support, and vocational programs. Several of these lead to solid careers faster and at lower cost than a generic degree.",
            "Entrepreneurship and freelancing are real paths, but treat them like any career: build a skill to a professional level first, start small alongside studies, and keep an honest measure of results.",
            "Whatever route you pick, three things travel with you everywhere: communication skills, the ability to learn independently, and a small portfolio of real projects. These differentiate people far more than the brand of the first degree.",
        ],
    },
]

STRESS_TIPS = [
    "Try the 4-7-8 breath: inhale for 4 seconds, hold for 7, exhale slowly for 8. Repeat 4 rounds.",
    "Shrink the task: choose one chapter, one hour, one problem set — then start.",
    "Move your body for 10 minutes; a short walk measurably lowers stress.",
    "Talk to someone you trust today — saying it out loud halves its weight.",
    "No screens 30 minutes before sleep; revise with paper notes instead.",
    "Write tomorrow's top 3 tasks before sleeping so your mind can rest.",
    "Between study blocks, look at something 20 feet away for 20 seconds (eye rest).",
    "Remember: one exam measures one day, not your whole life.",
]

BREATHING_EXERCISE = {
    "name": "4-4-6 Calm Breath",
    "steps": [
        {"phase": "Breathe In", "seconds": 4},
        {"phase": "Hold", "seconds": 4},
        {"phase": "Breathe Out", "seconds": 6},
    ],
    "cycles": 6,
    "note": "Do one full round of 6 cycles. Slow exhales activate the body's calming response.",
}

FALLBACK_AFFIRMATIONS = [
    "I get better at hard things by practicing them a little every day.",
    "Mistakes show me exactly what to study next.",
    "I can do hard things — one small step at a time.",
    "My effort today is building my future.",
    "I don't need to compare my journey with anyone else's.",
    "Asking for help is a smart move, and I do it when I need it.",
]
