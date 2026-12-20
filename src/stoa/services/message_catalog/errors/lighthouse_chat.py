"""Why Murmi gave no lighthouse chat reply (`stoa.services.lighthouse_chat.LighthouseChatErrorCode`).

Read by the student: `du`, `tu`, `tu`.
"""

TEXT: dict[str, dict[str, str]] = {
    "error.lighthouse_chat_daily_limit": {
        "de": "Murmi hat heute schon {limit} Mal mit dir über Leuchttürme geredet. Morgen geht es weiter.",
        "en": "Murmi has already talked with you about lighthouses {limit} times today. You can go on tomorrow.",
        "fr": "Murmi a déjà parlé de phares avec toi {limit} fois aujourd'hui. Tu pourras continuer demain.",
        "it": "Oggi Murmi ha già parlato di fari con te {limit} volte. Potrai continuare domani.",
    },
    "error.lighthouse_chat_unavailable": {
        "de": "Murmi kann gerade nicht antworten. Versuche es gleich noch einmal.",
        "en": "Murmi cannot answer right now. Please try again in a moment.",
        "fr": "Murmi ne peut pas répondre pour le moment. Réessaie dans un instant.",
        "it": "Al momento Murmi non può rispondere. Riprova tra poco.",
    },
}
