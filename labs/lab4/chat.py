"""A made-up support chat about three problems, as your app would keep it."""

CHAT = [
    ("customer", "Hi, I'm Noor. My member number is LK-5531. I have three problems, sorry!"),
    ("agent", "No problem at all, Noor. Let's take them one at a time."),
    ("customer", "First, the desk lamp from order R-2087 arrived with a cracked shade."),
    ("agent", "I'm sorry about that. I can refund $62.40 for the lamp. Is that all right?"),
    ("customer", "Yes please. It was a gift, so I was quite upset when I opened it."),
    ("agent", "Understood. The refund of $62.40 on R-2087 is approved."),
    ("customer", "Second, the bookshelf from order R-2114 hasn't come at all."),
    ("agent", "The courier lost it. A new one goes out, and it will reach you by January 19."),
    ("customer", "January 19 works. Please make sure someone rings the bell, the last one didn't."),
    ("agent", "I've added a note to ring the bell."),
    ("customer", "Third, I was charged twice for my membership."),
    ("agent", "I can see two charges of $14.95 on December 3. One goes back to your card."),
    ("customer", "Great. How long does that take?"),
    ("agent", "Three to five working days."),
    ("customer", "Thanks. By the way, do you still sell the green cushions?"),
    ("agent", "We do, in two sizes. Both are in the living room section."),
    ("customer", "Lovely. And are you open on Sunday?"),
    ("agent", "Yes, from 10 to 4."),
    ("customer", "Perfect. I may come by with my sister."),
    ("agent", "We'd be glad to see you both."),
]

# The six details that must stay exact.
MUST_KEEP = {
    "member number": "LK-5531",
    "lamp order": "R-2087",
    "lamp refund": "62.40",
    "bookshelf order": "R-2114",
    "bookshelf date": "January 19",
    "membership charge": "14.95",
}

# Written for this lab, in the way that summaries usually come out.
SHORT_SUMMARY = ("Noor, a friendly member, had three problems: a damaged lamp that was a gift, a bookshelf that never "
                 "arrived, and a double membership charge. All three are being sorted out, with a refund for the lamp "
                 "and a new bookshelf coming in January. They also asked about cushions and Sunday hours.")
LONG_SUMMARY = SHORT_SUMMARY + (" The lamp came with a cracked shade, and a refund of about $60 was approved. The courier lost "
                                "the bookshelf from order R-2114, and a new one should arrive in the second half of January, with a note to "
                                "ring the bell. One of the two membership charges from early December goes back to the card "
                                "in three to five working days.")
