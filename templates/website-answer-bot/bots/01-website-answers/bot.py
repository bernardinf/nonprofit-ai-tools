"""01 Website answer bot: answers visitors from the organization's own content, names its source, and hands over.

Les Érables Community Centre is a fictional community centre in Montreal.
"""
import os
from kit.kit import *

KEY = "01-website-answers"
BOT = "leserables"
COMPANY = "Les Érables Community Centre"
HERE = os.path.dirname(os.path.abspath(__file__))

# The knowledge the bot may answer from. In a real build this comes from the organization's website.
KB = [
    ("A1", "Opening hours", "Les Érables is open Monday to Friday from 9:00 a.m. to 9:00 p.m. and on Saturday from 9:00 a.m. to 5:00 p.m. The reception desk is staffed Monday to Friday from 9:00 a.m. to 5:00 p.m. The centre is closed on Sundays and on Quebec public holidays.", "https://leserables.example/hours"),
    ("A2", "Membership", "A yearly membership costs $15 for adults and $5 for seniors 60 and over and for students. Children under 12 are members free of charge with a member parent. Members pay a reduced price for every activity. All prices are in Canadian dollars. Nobody is turned away for lack of money: ask the reception desk about a reduced fee.", "https://leserables.example/membership"),
    ("A3", "Drop-in activities", "A drop-in pass costs $8 per session for members and $12 for non-members, and can be bought at the reception desk. It gives access to one session of yoga, badminton or the pottery studio. A card of 10 drop-in passes costs $70 for members and is valid for 6 months.", "https://leserables.example/drop-in"),
    ("A4", "Rooms", "The centre has three rooms for activities and meetings: the Studio (12 people), the Salle Rivière (30 people) and the Grande salle (120 people). Community groups can book a room free of charge on weekdays before 5:00 p.m. Other groups pay $25 per hour for the Studio, $40 per hour for the Salle Rivière and $90 per hour for the Grande salle, with a 2-hour minimum. Renting the Grande salle for a full Saturday costs $1,150.", "https://leserables.example/rooms"),
    ("A5", "Registration and visits", "Registration for fall activities opens at the reception desk and online in late August. Visits of the centre run on weekdays at 10:00 a.m. and 2:00 p.m. and take about 20 minutes. Visits are booked with the reception desk by email at accueil@leserables.example.", "https://leserables.example/visits"),
    ("A6", "Location, bikes and parking", "Les Érables is at 450 rue des Érables in Montreal, a 5-minute walk from the metro. There is outdoor bike parking for 40 bikes. There is no car parking at the centre; street parking is available nearby.", "https://leserables.example/location"),
    ("A7", "Refunds and cancellations", "To cancel a registration, write to the reception desk at least 7 days before the first session for a full refund. After that, refunds are given only for medical reasons. When the centre cancels an activity, every participant is refunded within 15 business days.", "https://leserables.example/refunds"),
    ("A8", "Volunteering", "Volunteers help in the food bank, the summer day camp and at community events. Anyone 14 or older can volunteer. A police background check is required for volunteer work with children or seniors. Volunteers sign up with the reception desk.", "https://leserables.example/volunteer"),
    ("A9", "Food bank", "The food bank is open on Tuesdays and Thursdays from 1:00 p.m. to 4:00 p.m. Households living in the neighbourhood register once a year with a proof of address. There is no fee.", "https://leserables.example/food-bank"),
    ("A10", "Computers and printing", "The computer room has 8 computers with free internet, open whenever the centre is open. Each member can print 20 black-and-white pages per week at no charge. Extra pages cost $0.10 each.", "https://leserables.example/computers"),
    ("A11", "Accessibility and house rules", "The ground floor, the Grande salle and the washrooms are wheelchair accessible, and the Studio on the second floor is reached by elevator. A caregiver who comes with a person with a disability takes part in every activity free of charge. Pets are not allowed inside, except service animals.", "https://leserables.example/accessibility"),
    ("A12", "Contact", "The reception desk can be reached by email at accueil@leserables.example or by phone at 514-555-0142 during staffed hours.", "https://leserables.example/contact"),
]

TABLES = {}   # this bot has no tables of its own: it uses the shared knowledge, chat and handoff tables
SEED = {"sc_kb": [dict(bot=BOT, article_id=i, title=t, body=b, url=u, lang="en", audience="all") for i, t, b, u in KB]}

CHAT = dict(
    title="Les Érables Community Centre",
    subtitle="Ask about activities, fees, hours, rooms and the food bank. You are chatting with an AI assistant.",
    greeting="Hi! I'm the Les Érables assistant, an AI that answers from our published information. Ask me about activities, fees, hours, rooms, volunteering or the food bank.\nBonjour ! Je réponds aussi en français.",
)


def build():
    f = Flow("01 Website answer bot (Les Érables Community Centre)", KEY)
    f.add(sticky("About this bot", "## 01 Website answer bot\nA visitor asks a question on the website. The bot answers **only from the knowledge articles** in the `sc_kb` table, and names its source. A code step refuses an answer whose prices, times, durations, large numbers or web addresses are not in a sentence quoted from an article. Yes/no claims rest on the prompt: read the saved chats.\n\nWhen it cannot answer, or the visitor asks for a person, it takes an email and tells the team once. It keeps answering afterwards: the team replies by email.\n\nLes Érables Community Centre is a fictional demo organization.", [X(0) - 40, TOP - 60], 460, 250))
    f.add(sticky("What the AI does and does not do", "## Where the AI sits\nOne step only: **Ask the model**. Everything before it is rules and look-ups; everything after it checks the answer. The handoff, the memory and the limits never depend on the model behaving.", [X(5), TOP - 60], 400, 170))
    f.add(chat_trigger("Website chat", KEY, CHAT["title"], CHAT["subtitle"], CHAT["greeting"], [X(0), MAIN]))
    first, last, col = conversation(f, HERE, BOT, COMPANY)
    f.chain("Website chat", first)
    send_web(f, last, col)
    return f.save()


if __name__ == "__main__":
    build()
