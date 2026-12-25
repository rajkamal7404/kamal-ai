"""Teaching Kamal AI - the "seekho" command.

Format (Hindi, as requested by Raj Kamal):
    seekho: [sawal] ka jawab [jawab] hai

Examples:
    seekho: varanasi kahan hai ka jawab Varanasi Uttar Pradesh mein hai
    seekho: python ka creator kaun hai ka jawab Guido van Rossum hai

The teacher never invents anything: it only stores exactly what
the user wrote, and brain.py later matches it.
"""
import re

# "seekho:" then question, then "ka jawab", then answer, then optional "hai"
TEACH_PATTERN = re.compile(
    r"^\s*seekho\s*:\s*(.+?)\s+ka\s+jawab\s+(.+?)\s*$",
    re.IGNORECASE | re.DOTALL,
)


def parse_teach(message):
    """Parse a teach command.

    Returns (question, answer) or None if the message is not a
    teach command in the expected format.
    """
    if not message:
        return None
    match = TEACH_PATTERN.match(message.strip())
    if not match:
        return None
    question = match.group(1).strip()
    # Keep the answer exactly as the user wrote it - do not strip
    # words like "hai" from the end; that is part of the answer.
    answer = match.group(2).strip()
    if not question or not answer:
        return None
    return question, answer


def teach_message(question, answer):
    """Confirmation message after a fact has been stored."""
    return (
        f"Dhanyavaad Sir! Maine seekh liya - '{question}' ka jawab "
        f"ab main yaad rakhunga. Aap mujhse phir se poochh kar dekh sakte hain."
    )


TEACH_HELP = (
    "Mujhe sikhane ke liye likhiye: "
    "seekho: [sawal] ka jawab [jawab] hai"
)
