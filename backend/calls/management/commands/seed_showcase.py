from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import User
from calls.models import Call, Escalation, Lead, Message
from calls.services import assign_counsellor
from courses.models import Course

FORMAT = {
    "govt_exam": "Classes are live on weekday evenings with a doubt session every Saturday. You get topic-wise notes, weekly sectional tests, full mock tests with analysis, previous year question practice and a monthly current affairs revision. A mentor helps you build a timetable around college or a job.",
    "programming": "Classes are live with code-along sessions and a weekly assignment that is reviewed with written feedback. You build projects step by step, keep them on GitHub, and finish with a capstone you can explain in an interview. Doubt sessions run every weekend.",
    "medical": "Classes focus on NCERT based concepts, diagrams and daily question practice. Each chapter ends with a timed test and an error review, with full length mock tests near the end. Doubt sessions run every weekend.",
    "other": "Classes are live and practical, with an activity or assignment every week and personal feedback from the mentor. Recordings help you revise at your own pace, and the course ends with a final practical review.",
}
GUIDE = {
    "govt_exam": "Study two to three hours daily, revise every Sunday and analyse each mock test. Check eligibility, age limit and exam dates in the official notification.",
    "programming": "You need a laptop with internet. Practise at least one hour daily and type the code yourself instead of copying.",
    "medical": "Finish the related NCERT chapters before class and keep an error notebook.",
    "other": "Give four to five hours a week and complete each weekly activity before the next class.",
}

# name | category | level | fees | weeks | start in days | headline | syllabus | who it is for | extra advice
COURSES = """
UPSC Prelims Foundation|govt_exam|beginner|18999|40|25|Foundation for the Civil Services Preliminary exam|Ancient, medieval and modern history, art and culture, Indian and world geography, polity, economy, environment, science and technology, current affairs, and CSAT comprehension, reasoning and numeracy|Students and graduates planning for civil services|Start with NCERT books and read one newspaper daily. CSAT is qualifying but must not be ignored.
UPSC Mains Answer Writing|govt_exam|experienced|15999|20|15|Structured answer writing practice for Civil Services Mains|General Studies papers one to four, essay, ethics case studies, answer structure, time management and evaluated tests|Aspirants who have covered the basic syllabus or cleared Prelims|Write daily, even when revision is incomplete. Choose your optional subject before joining.
BPSC Complete Preparation|govt_exam|beginner|11999|36|10|Prelims, Mains and interview preparation for Bihar Public Service Commission|Bihar history, geography, economy and current affairs, Indian polity and history, general science, mental ability, essay and answer writing|Graduates aiming for Bihar state administrative services|Give special time to Bihar specific topics. Hindi and English medium students can both join.
SSC-CGL Complete|govt_exam|beginner|7999|32|-215|Full syllabus preparation for SSC CGL with mock tests|Quantitative aptitude, reasoning, English, general awareness and computer knowledge for Tier 1 and Tier 2|Graduates preparing for central government posts|Give one mock test every week and build calculation speed early.
SSC CHSL Target Batch|govt_exam|beginner|5999|24|8|Preparation for SSC CHSL posts after class 12|Arithmetic, reasoning, English grammar and vocabulary, general awareness and typing practice|Class 12 pass students looking for clerical and assistant posts|Practise typing three times a week alongside the written syllabus.
IBPS and SBI Bank PO|govt_exam|learner|8999|28|20|Bank probationary officer preparation from prelims to interview|Data interpretation, reasoning puzzles, English, banking awareness, descriptive writing and interview practice|Graduates targeting officer jobs in public sector banks|Speed matters, so practise sectional tests under a timer.
Railway RRB NTPC|govt_exam|beginner|4999|20|-20|Preparation for Railway non technical popular categories exams|Mathematics, general intelligence and reasoning, general awareness and computer based test practice|Class 12 pass and graduate candidates for railway jobs|Revise static general knowledge in small daily portions.
GATE Computer Science|govt_exam|experienced|13999|36|30|Concept and problem practice for GATE Computer Science|Engineering mathematics, data structures, algorithms, operating systems, DBMS, networks, computer organisation, theory of computation and compilers|Computer science students and graduates aiming for higher study or PSU jobs|Solve previous year questions after every subject.
CTET Teaching Eligibility|govt_exam|beginner|3999|16|12|Preparation for the Central Teacher Eligibility Test|Child development and pedagogy, languages, mathematics, environmental studies, science and social studies|B.Ed and D.El.Ed students who want to teach|Decide between Paper 1 and Paper 2 before joining.
NDA Written and SSB|govt_exam|beginner|9999|28|35|Written exam and SSB interview preparation for the National Defence Academy|Mathematics, general ability, English, group tasks, psychology tests and personal interview|Students in or after class 12 who want to join the defence forces|Start regular physical fitness along with studies.
Python Foundations|programming|beginner|4999|8|12|Python from zero with small projects|Variables, conditions, loops, functions, lists and dictionaries, files, error handling and OOP basics|Students and beginners with no coding experience|Only basic computer use is needed before joining.
Java Full Stack Development|programming|learner|17999|28|14|Job oriented full stack development with Java, Spring Boot and React|Core Java, OOP, collections, SQL, JDBC, Spring Boot, REST APIs, JPA, React, Git and deployment|Students and graduates who know basic programming|Revise loops, functions and classes in any language first.
MERN Full Stack|programming|learner|14999|24|-30|Build complete web applications with MongoDB, Express, React and Node|JavaScript, React, Node, Express, MongoDB, authentication, REST APIs and deployment|Learners who know basic JavaScript|Practise HTML, CSS and JavaScript first.
Java Advanced|programming|experienced|9999|12|-120|Advanced Java for working developers|Collections internals, generics, multithreading, streams, JDBC and Spring basics|Developers who already write Java|Core Java is required.
Data Science and Machine Learning|programming|learner|21999|32|22|Practical data science from analysis to machine learning models|Python, NumPy, pandas, SQL, statistics, visualisation, regression, classification, clustering and model evaluation|Graduates and professionals comfortable with basic mathematics and Python|Revise probability and linear algebra basics.
Data Structures and Algorithms|programming|learner|7999|16|9|Problem solving practice for coding interviews|Arrays, strings, linked lists, stacks, queues, trees, graphs, sorting, searching and dynamic programming|College students and job seekers preparing for coding rounds|Know one programming language well before joining.
Cloud and DevOps with AWS|programming|experienced|16999|20|28|Deploy and run applications with AWS and DevOps tools|Linux, networking, EC2, S3, IAM, Docker, CI/CD, Terraform and monitoring|Developers and system administrators moving to cloud roles|Basic Linux commands help a lot. Watch your cloud usage to avoid charges.
Cyber Security Essentials|programming|beginner|8999|16|40|Defensive security basics for networks and web applications|Networking, Linux, common web risks, passwords and encryption, logs and incident response|Students curious about a security career|Practise only on lab systems given in the course.
Android App Development|programming|learner|10999|20|18|Build Android apps with Kotlin|Kotlin, layouts, Jetpack Compose, navigation, APIs, local storage and app publishing|Learners who know basic programming|An Android phone makes testing easier.
NEET Biology Crash Course|medical|learner|6999|12|7|Focused Biology revision for NEET|Botany, zoology, genetics, human physiology, ecology and practice tests|Class 12 students and repeat aspirants|Read NCERT Biology once before joining.
NEET Full Syllabus|medical|beginner|24999|48|30|Complete Physics, Chemistry and Biology preparation for NEET|Class 11 and 12 Physics, Chemistry and Biology with numericals, revision cycles and full mock tests|Students entering class 12 and droppers|Keep fixed daily hours for all three subjects.
Tally and GST Accounting|finance|beginner|3999|10|6|Practical accounting with Tally Prime and GST|Vouchers, ledgers, inventory, payroll, GST entries, returns and financial reports|Commerce students and job seekers wanting accounts roles|Basic accounting terms help but are not compulsory.
Stock Market and Personal Finance|finance|beginner|2999|8|16|Understand money, saving and markets without tips or promises|Budgeting, emergency fund, insurance, mutual funds, shares, risk and tax basics|Adults who want to manage their own money|This is education only, not investment advice.
Digital Marketing|business|beginner|6999|12|11|Hands on marketing for search and social media|SEO, social media, content, Google Ads, email marketing and analytics|Students, freelancers and small business owners|Pick one real page or business to practise on.
Graphic Design|design|beginner|5999|12|19|Design posters, brand kits and social posts|Colour, typography, layout, Canva, Photoshop, Illustrator basics and portfolio building|Creative students and freelancers|Collect your work into a portfolio from week one.
UI UX Design|design|learner|9999|16|26|Design usable apps and websites in Figma|User research, wireframes, prototypes, design systems, usability testing and case studies|Designers and developers who want product design skills|Bring one app idea to redesign.
Spoken English|language|beginner|2499|12|5|Speak English with confidence in daily life and work|Pronunciation, grammar in use, vocabulary, conversations, presentations and listening|Beginners who understand some English but hesitate to speak|Speak aloud for fifteen minutes every day.
German A1 Beginner|language|beginner|8999|14|33|First level German for study and work plans|Alphabet, pronunciation, basic grammar, daily conversations, reading, writing and exam practice|Students planning study or work in Germany|Revise new words daily.
Communication and Interview Skills|soft_skills|learner|2999|6|18|Speak with confidence and prepare for interviews|Spoken communication, group discussion, resume writing, HR questions and mock interviews|Students and job seekers|Keep your resume ready.
Yoga and Wellness Basics|health|beginner|1999|6|-10|Daily yoga and healthy habits|Asanas, breathing, posture, relaxation, sleep and daily routine|Anyone who wants a healthier routine|Ask a doctor first if you have a health condition.
"""

# name, goal, course, interest, case (reason, status), days ago, summary, lines (caller and agent alternate)
STUDENTS = [
    ("Priya Kumari", "Clear BPSC", "BPSC Complete Preparation", "high", ("guidance", "assigned"), 0,
     "Final year student asking about BPSC preparation in Hindi medium. Told fees are 11999 rupees for 36 weeks and Hindi medium students can join. Wants a counsellor to help plan study with college exams.",
     ["Hello, I want to prepare for BPSC.", "Sure. Are you studying or working right now?", "I am in final year of graduation and I study in Hindi medium.", "Our BPSC course supports Hindi and English medium. Would you like to know the fees?", "Yes, and how long is it?", "The fee is 11999 rupees and the course runs for 36 weeks.", "I have college exams also. Can someone help me make a plan?", "Yes, a counsellor can help with that. May I know your name?", "Priya Kumari.", "Thank you Priya. A counsellor will call back about your study plan."]),
    ("Rahul Verma", "SSC CGL job", "SSC-CGL Complete", "medium", None, 1,
     "Working graduate asked about SSC CGL. Told the batch is already running, recordings are available and fees are 7999 rupees. Will decide after checking his office timing.",
     ["I want to do SSC CGL coaching.", "Our SSC CGL batch is already running. Are you preparing for the first time?", "Yes. I do a job, so I may miss classes.", "Classes have recordings, so you can watch the ones you miss. Which subject worries you most?", "Maths.", "The course covers quantitative aptitude with weekly tests. The fee is 7999 rupees.", "Okay, I will check my office timing and call again.", "Sure Rahul, you can call us any time."]),
    ("Ankit Raj", "Become a Java developer", "Java Full Stack Development", "high", ("payment", "assigned"), 0,
     "Tried to pay for Java Full Stack, money was debited but enrolment did not show. Needs the payment checked and seat confirmed.",
     ["My payment for Java Full Stack is stuck.", "I am sorry about that. Was the money deducted from your account?", "Yes, it was deducted but I did not get any confirmation.", "A counsellor needs to check this. May I know your name?", "Ankit Raj.", "Thank you Ankit. A counsellor is assigned and will call back."]),
    ("Sneha Singh", "UPSC civil services", "UPSC Prelims Foundation", "high", ("guidance", "waiting"), 0,
     "Beginner for UPSC, confused between starting now and after graduation. Told about the foundation course and NCERT start. Wants personal guidance.",
     ["I am in second year. Is it too early for UPSC?", "It is a good time to build your basics. Have you read any NCERT books?", "Only a few history chapters.", "Start with NCERT books and a daily newspaper. Our foundation course runs for 40 weeks.", "I am confused about optional subject. Can I talk to a person?", "Of course. May I know your name?", "Sneha Singh.", "Thank you Sneha. Your request is with our counsellors."]),
    ("Mohammed Arif", "Data science career", "Data Science and Machine Learning", "high", None, 2,
     "Commerce graduate asked if data science suits him. Told basic maths and Python are expected and Python Foundations can be done first. Interested in that route.",
     ["Can a commerce student do data science?", "Yes, if you are comfortable with basic maths. Have you used Python before?", "No, never.", "Then Python Foundations is a better first step. It is 8 weeks and 4999 rupees.", "And after that data science?", "Yes, our data science course runs for 32 weeks and costs 21999 rupees.", "Good, I will start with Python.", "Great choice Arif. Call us when you are ready to join."]),
    ("Pooja Sharma", "NEET", "NEET Biology Crash Course", "medium", None, 3,
     "Repeat aspirant weak in genetics. Told the crash course covers genetics and practice tests, fees 6999 rupees for 12 weeks. Will discuss with parents.",
     ["I am repeating NEET and Biology genetics is weak.", "Our Biology crash course covers genetics with practice tests. Have you finished NCERT once?", "Yes, once.", "That is the right base for this course. It runs 12 weeks and costs 6999 rupees.", "I will ask my parents.", "Sure Pooja, take your time."]),
    ("Vikash Kumar", "Bank PO", "IBPS and SBI Bank PO", "high", ("guidance", "resolved"), 5,
     "Asked whether to choose Bank PO or SSC CGL. Counsellor follow up was requested to compare both based on his strengths.",
     ["Should I do Bank PO or SSC CGL?", "Both test reasoning and maths. Which do you enjoy more, English or general knowledge?", "I am not sure. I want someone to guide me.", "A counsellor can compare both with you. May I know your name?", "Vikash Kumar.", "Thank you Vikash. A counsellor will call back."]),
    ("Neha Gupta", "Freelance design work", "Graphic Design", "low", None, 6,
     "Homemaker exploring graphic design for freelance work. Told no job or income is promised and the course builds a portfolio. Just exploring for now.",
     ["Can I earn from home after graphic design?", "We cannot promise income. The course helps you build a portfolio for freelance work.", "How much time is needed?", "About four to five hours a week for 12 weeks.", "Okay, I am just checking for now.", "No problem Neha. Call us whenever you like."]),
]


class Command(BaseCommand):
    help = "Add showcase courses and sample student calls. Use --remove to delete the sample students."

    def add_arguments(self, parser):
        parser.add_argument("--remove", action="store_true")

    def handle(self, *args, **options):
        Lead.objects.filter(calls__call_sid__startswith="SHOW-").delete()
        if options["remove"]:
            self.stdout.write("Sample students removed.")
            return

        today = timezone.localdate()
        for line in COURSES.strip().splitlines():
            name, category, level, fees, weeks, start, headline, skills, audience, advice = line.split("|")
            kind = category if category in FORMAT else "other"
            Course.objects.update_or_create(name=name, defaults={
                "category": category, "level": level, "fees": int(fees), "duration_weeks": int(weeks),
                "next_batch_date": today + timedelta(days=int(start)), "end_date": None, "is_active": True,
                "description": f"{headline}. Syllabus: {skills}. {FORMAT[kind]}",
                "skills": skills, "audience": audience, "guidance": f"{advice} {GUIDE[kind]}",
            })

        for number, (name, goal, course, interest, case, days, summary, lines) in enumerate(STUDENTS, 1):
            lead = Lead.objects.create(
                phone=f"+9100000002{number:02}", name=name, goal=goal, interest=interest,
                course=Course.objects.get(name=course),
            )
            call = Call.objects.create(lead=lead, call_sid=f"SHOW-{number}", summary=summary)
            start = timezone.now() - timedelta(days=days, minutes=number * 37)
            Call.objects.filter(pk=call.pk).update(started_at=start, ended_at=start + timedelta(minutes=4))
            for i, text in enumerate(lines):
                message = Message.objects.create(call=call, speaker="agent" if i % 2 else "caller", text=text)
                Message.objects.filter(pk=message.pk).update(created_at=start + timedelta(seconds=20 * i))
            if case:
                reason, status = case
                escalation = Escalation.objects.create(call=call, reason=reason)
                if status == "assigned":
                    assign_counsellor(escalation)
                elif status == "resolved":
                    escalation.status = status
                    escalation.counsellor = User.objects.filter(
                        role=User.Role.COUNSELLOR, is_approved=True
                    ).exclude(username="demo").first()
                    escalation.save()

        self.stdout.write(self.style.SUCCESS(f"{Course.objects.count()} courses, {len(STUDENTS)} sample students ready."))
