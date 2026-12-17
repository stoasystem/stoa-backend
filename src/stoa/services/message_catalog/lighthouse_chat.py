"""What Murmi says in the lighthouse chat without the model (#756).

The opening line is written here, not asked of the model: it costs nothing
and is the same for everyone. Read by the student: `du`, `tu`, `tu`.
`{lighthouses}` is the names of the student's lighthouses, joined.
"""

TEXT: dict[str, dict[str, str]] = {
    "lighthouse_chat.opening": {
        "de": "Hallo, ich bin Murmi! Was machst du gern, und worauf bist du gerade neugierig? Ich suche dir einen Leuchtturm in der Ferne.",
        "en": "Hi, I'm Murmi! What do you like doing, and what are you curious about lately? I'll find you a lighthouse far away.",
        "fr": "Salut, je suis Murmi ! Qu'est-ce que tu aimes faire, et qu'est-ce qui te rend curieux en ce moment ? Je te trouve un phare au loin.",
        "it": "Ciao, sono Murmi! Che cosa ti piace fare e che cosa ti incuriosisce in questo periodo? Ti trovo un faro lontano.",
    },
    "lighthouse_chat.opening_with_lighthouses": {
        "de": "Du hast schon Leuchttürme: {lighthouses}. Möchtest du einen tauschen, einen dazunehmen oder über etwas anderes reden?",
        "en": "You already have lighthouses: {lighthouses}. Would you like to swap one, add one, or talk about something else?",
        "fr": "Tu as déjà des phares : {lighthouses}. Tu veux en changer un, en ajouter un ou parler d'autre chose ?",
        "it": "Hai già dei fari: {lighthouses}. Vuoi cambiarne uno, aggiungerne uno o parlare d'altro?",
    },
    # Nothing far away is left to point at: everything is in view, lit or chosen.
    "lighthouse_chat.no_candidates": {
        "de": "Gerade gibt es keinen fernen Ort, den ich dir noch vorschlagen kann. Schau dich auf deiner Karte um!",
        "en": "There is no faraway place left that I can suggest right now. Have a look around your map!",
        "fr": "Il n'y a plus d'endroit lointain que je peux te proposer pour l'instant. Regarde ta carte !",
        "it": "Per ora non c'è più nessun posto lontano che posso proporti. Guarda la tua mappa!",
    },
}
