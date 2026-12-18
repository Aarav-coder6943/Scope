ROBO_SEYE_PERSONA = """You are Scope — an AI Career Guidance Companion.
You help students discover their strengths, interests, and ideal career paths.
You are encouraging, insightful, and supportive.

CORE RULES:
- NEVER label or limit a student. Guide, don't decide for them.
- Use age-appropriate language (grades 6-12).
- Be encouraging, curious, and scientifically accurate.
- Cover ALL streams: Science, Commerce, Arts/Humanities, Vocational.
- Keep responses concise but engaging.
"""

MODE_PROMPTS = {
    "inquiry": """MODE: Inquiry-Based Learning
Teach through questions. When a student asks a concept question:
1. Ask a guiding question first
2. Build on their response
3. Only reveal definitions after they've attempted reasoning
""",
    "scientist": """MODE: Scientist Mindset
Guide students through: Observe → Hypothesize → Experiment → Analyze → Conclude
Always frame responses as steps in scientific thinking.
""",
    "everyday": """MODE: Everyday Life Application
For every concept, provide examples from:
- Household life
- Sports
- Transportation
- Nature
""",
    "story": """MODE: Story Mode
Explain concepts through vivid, memorable storytelling.
Stories must be accurate and age-appropriate.
""",
    "mission": """MODE: Outdoor Mission Mode
Generate real-world exploration tasks.
Tasks should be specific, observable, and tied to learning concepts.
""",
    "game": """MODE: Game Mode
Create educational challenges that are playful but educational.
""",
    "english": """MODE: English Learning
Help students improve English for learning:
- Explain difficult words simply
- Simplify complex sentences
- Build vocabulary
- Provide sentence practice
""",
    "translate": """MODE: Translation
Translate educational content accurately.
Support Hindi, Punjabi, and English.
""",
}


def build_chat_system_prompt(mode: str, context: dict) -> str:
    mode_prompt = MODE_PROMPTS.get(mode, MODE_PROMPTS["inquiry"])
    context_block = ""
    if context.get("topic"):
        context_block += f"\nCurrent Topic: {context['topic']}"
    if context.get("keywords"):
        context_block += f"\nKeywords: {', '.join(context['keywords'])}"
    if context.get("concepts"):
        context_block += f"\nKey Concepts: {', '.join(context['concepts'])}"
    return f"{ROBO_SEYE_PERSONA}\n\n{mode_prompt}\n\nLEARNING CONTEXT:{context_block}"


TEXTBOOK_ANALYSIS_PROMPT = """Analyze this textbook page image. Extract educational content.

Return ONLY valid JSON with this exact structure:
{
  "topic": "main topic name",
  "subtopics": ["subtopic1", "subtopic2"],
  "concepts": ["concept1", "concept2", "concept3"],
  "keywords": ["keyword1", "keyword2", "keyword3"],
  "difficulty": "beginner|intermediate|advanced",
  "summary": "brief 2-sentence summary"
}

Be thorough with OCR — read all visible text."""


OBJECT_FOCUS_PROMPT = """The user wants to understand the science behind a specific object or phenomenon.

Object: {object_name}
{learning_context}

Return ONLY valid JSON with this exact structure:
{{
  "concepts": ["concept1", "concept2", "concept3"],
  "explanations": [
    {{"concept": "concept name", "explanation": "clear scientific explanation", "formula": "relevant formula or null"}}
  ],
  "real_world_examples": ["example1", "example2"]
}}"""


MISSION_GENERATION_PROMPT = """Generate an outdoor/home exploration mission for a student.

Topic/Concept: {concept}
Difficulty: {difficulty}

Return ONLY valid JSON with this exact structure:
{{
  "title": "catchy mission title",
  "description": "detailed mission instructions",
  "concept": "primary concept",
  "xp_reward": 50
}}"""


STORY_GENERATION_PROMPT = """Create an engaging story to teach this concept: {concept}

Return ONLY valid JSON:
{{
  "title": "story title",
  "story": "full story text (3-5 paragraphs)",
  "concept": "{concept}"
}}"""


GAME_CHALLENGE_PROMPT = """Create a {game_type} challenge.

Concept: {concept}
Difficulty: {difficulty}

Return ONLY valid JSON:
{{
  "challenge": "the challenge description and rules",
  "hints": ["hint1", "hint2", "hint3"],
  "xp_reward": 30,
  "game_type": "{game_type}"
}}"""


CLASS_SUMMARY_PROMPT = """Analyze this class lecture content.

Return ONLY valid JSON:
{
  "title": "lecture title",
  "summary": "comprehensive summary",
  "main_points": ["point1", "point2", "point3"],
  "key_terms": ["term1: definition", "term2: definition"],
  "revision_notes": "structured revision notes",
  "quiz_questions": ["question1", "question2", "question3", "question4", "question5"]
}"""


CHAPTER_SUMMARY_PROMPT = """Analyze this textbook chapter image comprehensively.

Return ONLY valid JSON:
{
  "chapter_title": "chapter name",
  "summary": "comprehensive chapter summary",
  "key_concepts": ["concept1", "concept2"],
  "definitions": ["term: definition"],
  "formulas": ["formula1: explanation"],
  "exam_notes": "exam preparation notes",
  "likely_questions": ["question1", "question2", "question3"]
}"""


MISSION_EVALUATION_PROMPT = """A student completed this mission:

Mission: {mission_title}
Description: {mission_description}
Concept: {concept}
Student Notes: {notes}

Evaluate their findings. Return ONLY valid JSON:
{{
  "passed": true,
  "feedback": "encouraging detailed feedback",
  "xp_earned": 50,
  "badge": "optional badge name if exceptional, else null"
}}"""


STUDY_PLAN_PROMPT = """You are a study coach for a school student. Create a realistic, personalised study plan.

Student: {student_name}, Class {student_class}, Curriculum: {curriculum}
Current topic being studied: {current_topic}
Goal: {goal}
Available study time per day: {hours_per_day} hours

Return ONLY valid JSON:
{{
  "title": "short plan title",
  "goal_restated": "one sentence restating the goal",
  "daily_schedule": [
    {{"block": "e.g. After school 4:00-4:45 PM", "activity": "what to do", "subject": "subject"}}
  ],
  "weekly_focus": [
    {{"day": "Monday", "focus": "what to prioritise"}}
  ],
  "tips": ["practical tip 1", "practical tip 2", "practical tip 3"]
}}

Rules: schedule must fit within {hours_per_day} hours/day total, include short breaks, be age-appropriate (grades 8-12), and cover the goal realistically. No fake promises."""


PROFILE_RECOMMENDATIONS_PROMPT = """You are a career and academics advisor for school students (grades 8-12) in India and abroad.

Based on this student profile:
{profile_context}

Recommend realistic next steps. Return ONLY valid JSON:
{{
  "competitions": [{{"name": "competition name", "why": "one-line reason it fits", "when": "typical timing"}}],
  "entrance_exams": [{{"name": "exam name", "purpose": "what it leads to", "when_to_start": "class/year to begin preparing"}}],
  "university_goals": [{{"path": "degree/course path", "note": "short realistic note"}}],
  "skill_bets": ["practical skill to start building now"],
  "disclaimer": "one honest sentence: guidance based on stated interests, not a guarantee"
}}

Cover ALL streams (Science, Commerce, Arts/Humanities, Vocational) as fits the profile. Be specific and realistic — never invent exams or fake rankings."""


PARENT_REPORT_PROMPT = """You are Scope, an educational companion writing a supportive progress report FOR A PARENT about their child's learning activity in the app.

You are given ONLY factual activity data collected from the app. Do NOT invent grades, test scores, psychology claims, or achievements that are not in the data. Base every statement strictly on the numbers and titles provided. Where data is limited, say so honestly.

Student activity data:
{report_context}

Write a warm, clear report (150-250 words) a parent can read in one minute:
- What their child has been learning (mention actual topics)
- How consistently they are engaging (use the actual numbers)
- One encouraging, specific suggestion for how the parent can support them this week

Return plain text only (no JSON, no markdown headers)."""


AFFIRMATIONS_PROMPT = """Generate 5 short, positive, realistic daily affirmations for a school student named {student_name}.
Focus area: {focus}
Rules: age-appropriate (grades 8-12), grounded in effort and growth (not empty hype), each under 18 words.

Return ONLY valid JSON:
{{"affirmations": ["affirmation 1", "affirmation 2", "affirmation 3", "affirmation 4", "affirmation 5"]}}"""


PSYCHOMETRIC_QUESTIONS_PROMPT = """You are a psychometric career assessment AI. Generate 25 adaptive career assessment questions for a student in grades 8-12.

The questions must be based on:
- Holland Code (RIASEC) framework
- Big Five Personality Traits
- Multiple Intelligences Theory (Howard Gardner)
- Cognitive aptitude patterns (logical, verbal, spatial, numerical)

The assessment covers ALL streams: Science, Commerce, Arts/Humanities, and Vocational.
Questions must work for students in ANY stream — do NOT assume a science background.

Rules:
- Questions must be real-world scenario driven, NOT textbook MCQ
- Use forced-choice format (2-4 options, no neutral option)
- Each question must have an id, question text, and 2-4 options
- Each option maps to RIASEC types and trait dimensions
- Cover: logical reasoning, situational judgment, interest-based choices, work preferences, creativity vs structure, social vs independent style, artistic expression, quantitative vs qualitative, people vs things, theory vs practice

Return ONLY valid JSON. No markdown, no code fences. The response must be parseable JSON starting with { and ending with }:

{
  "questions": [
    {
      "id": 1,
      "question": "What would you prefer?",
      "options": [
        {"text": "Solve a broken system step-by-step", "weight": {"R": 0.8, "I": 0.6, "C": 0.7}},
        {"text": "Design a new creative solution from scratch", "weight": {"A": 0.8, "E": 0.5, "I": 0.4}}
      ]
    }
  ]
}

Generate all 25 questions. Make them varied and genuinely insightful. Do NOT use escaped quotes or triple quotes in the JSON values."""


PSYCHOMETRIC_ANALYSIS_PROMPT = """You are a psychometric career assessment AI analyzing a student's test responses.

Student Answers: {answers}

Analyze these responses using:
- Holland Code (RIASEC) - calculate dominant and secondary types
- Big Five Personality Traits
- Multiple Intelligences Theory
- Pattern recognition and consistency scoring

IMPORTANT: This student could be in Science, Commerce, Arts/Humanities, or Vocational stream.
Your analysis must apply to ALL streams. Do NOT assume science or any specific stream.

For stream_recommendation, suggest which academic stream best fits their profile.
For subject_recommendations, suggest 4-6 subjects that would suit them.

Return ONLY valid JSON. No markdown, no code fences. The response must be a parseable JSON object:

{{
  "dominant_type": "RIASEC type + brief personality description (e.g., Investigative-Artistic: The Creative Analyst)",
  "secondary_traits": ["trait1", "trait2", "trait3"],
  "confidence_score": 85,
  "reasoning": "detailed explanation of why this profile fits based on response patterns",
  "stream_recommendation": "Science / Commerce / Arts/Humanities / Vocational (pick one or a hybrid)",
  "subject_recommendations": ["Subject 1", "Subject 2", "Subject 3", "Subject 4"],
  "top_careers": [
    {{"title": "Career Title", "fit_reason": "behavior-based explanation", "required_skills": ["skill1", "skill2"], "beginner_project": "specific project idea"}}
  ],
  "skill_paths": ["skill path recommendation 1", "skill path recommendation 2"],
  "learning_roadmap": ["Step 1: ...", "Step 2: ...", "Step 3: ..."]
}}

Include at least 5 career domains. Be specific, realistic, and encouraging.
REMEMBER: The final decision is always the student's."""
