"""Every sentence this backend writes for somebody to read, in four languages.

The client draws its own shell in the language the reader chose, so a sentence
shipped from here in one language lands inside a panel written in another: a
student reading German was told `No teacher was available` under the heading
`Mitteilungen`, and a teacher was shown `Teacher help requested.` glued onto
the front of the student's own German question (#124).

One table, so there is one place to look and one place to add a locale. The
message a rule violation is sent with is here too, under `error.<code>`, one
file per domain in `errors/` (#211); `stoa.rule_violation` renders it in the
language the request asked for. The frame of three emails that used to speak
one language each is in `emails.py` (#278). So are the codes of two reports a client
translates: the curriculum validation report (`curriculum_issue.<code>`,
#112) and the usage reconciliation (`reconciliation.<code>`, #114), and the
misconception a rule-inferred error cause records (`error_cause.<rule>`, #453), and
the practice automation's reasons (`assignment_automation.<kind>.<code>`, #495), and the
weekly report STOA writes when the model gives none (`weekly_report.*`, #450). What is
**not** here, on purpose:

* **Internal error details**: what a log line or an `internal_detail` says.
  Those are read by operators, not by students, and stay in English.
* **Content**, as opposed to copy: a student's question, the assistant's
  answer, a knowledge-point title. Those are already in whatever language they
  were written in, and `curriculum_translations` handles the titles.
* **Machine states** interpolated into a sentence (`{status}`), which are the
  value a row carries rather than something to translate.

Rows already written are never re-rendered. A stored notification or system
message is a record of what somebody was told, so only new writes come
through here (#124 decided this explicitly; there is no backfill).
"""

from __future__ import annotations

from typing import Any

from stoa.services import locale_service
from stoa.services.message_catalog.assignment_automation import TEXT as _AUTOMATION_TEXT
from stoa.services.message_catalog.curriculum_issues import TEXT as _ISSUE_TEXT
from stoa.services.message_catalog.emails import TEXT as _EMAIL_TEXT
from stoa.services.message_catalog.error_causes import TEXT as _ERROR_CAUSE_TEXT
from stoa.services.message_catalog.errors import TEXT as _ERROR_TEXT
from stoa.services.message_catalog.lighthouse_chat import TEXT as _LIGHTHOUSE_CHAT_TEXT
from stoa.services.message_catalog.usage_reconciliation import TEXT as _RECONCILIATION_TEXT
from stoa.services.message_catalog.weekly_report import TEXT as _WEEKLY_REPORT_TEXT

_COPY: dict[str, dict[str, str]] = {
    # ── notifications ────────────────────────────────────────────────────
    "teacher_takeover.question.title": {
        "de": "Eine Lehrperson ist deiner Frage beigetreten",
        "en": "A teacher joined your question",
        "fr": "Un enseignant a rejoint ta question",
        "it": "Un insegnante si è unito alla tua domanda",
    },
    "teacher_takeover.question.summary": {
        "de": "Eine Lehrperson bearbeitet jetzt deine Frage.",
        "en": "A teacher has started working on your question.",
        "fr": "Un enseignant a commencé à traiter ta question.",
        "it": "Un insegnante ha iniziato a lavorare sulla tua domanda.",
    },
    "teacher_reply.question.title": {
        "de": "Deine Lehrperson hat geantwortet",
        "en": "Your teacher replied",
        "fr": "Ton enseignant a répondu",
        "it": "Il tuo insegnante ha risposto",
    },
    "teacher_reply.question.summary": {
        "de": "Deine Lehrperson hat deiner Frage eine Antwort hinzugefügt.",
        "en": "Your teacher added a reply to your question.",
        "fr": "Ton enseignant a ajouté une réponse à ta question.",
        "it": "Il tuo insegnante ha aggiunto una risposta alla tua domanda.",
    },
    "teacher_help.takeover.title": {
        "de": "Eine Lehrperson ist deiner Unterhaltung beigetreten",
        "en": "A teacher joined your conversation",
        "fr": "Un enseignant a rejoint ta conversation",
        "it": "Un insegnante si è unito alla tua conversazione",
    },
    "teacher_help.takeover.summary": {
        "de": "Eine Lehrperson bearbeitet jetzt deine Anfrage.",
        "en": "A teacher has started working on your request.",
        "fr": "Un enseignant a commencé à traiter ta demande.",
        "it": "Un insegnante ha iniziato a lavorare sulla tua richiesta.",
    },
    # A classroom request (#480): the teacher waits for the student there.
    "teacher_help.takeover.summary_classroom": {
        "de": "Eine Lehrperson hat deine Anfrage angenommen. Komm jetzt ins Klassenzimmer.",
        "en": "A teacher accepted your request. Enter the classroom now.",
        "fr": "Un enseignant a accepté ta demande. Entre maintenant dans la classe.",
        "it": "Un insegnante ha accettato la tua richiesta. Entra ora in classe.",
    },
    "teacher_help.reply.title": {
        "de": "Deine Lehrperson hat geantwortet",
        "en": "Your teacher replied",
        "fr": "Ton enseignant a répondu",
        "it": "Il tuo insegnante ha risposto",
    },
    "teacher_help.reply.summary": {
        "de": "Deine Lehrperson hat in deiner Unterhaltung geantwortet.",
        "en": "Your teacher answered in your conversation.",
        "fr": "Ton enseignant a répondu dans ta conversation.",
        "it": "Il tuo insegnante ha risposto nella tua conversazione.",
    },
    "teacher_help.expired.title": {
        "de": "Es war keine Lehrperson verfügbar",
        "en": "No teacher was available",
        "fr": "Aucun enseignant n'était disponible",
        "it": "Nessun insegnante era disponibile",
    },
    "teacher_help.expired.summary": {
        "de": "Deine Anfrage an eine Lehrperson ist abgelaufen.",
        "en": "Your request for a teacher expired.",
        "fr": "Ta demande d'aide à un enseignant a expiré.",
        "it": "La tua richiesta di aiuto a un insegnante è scaduta.",
    },
    "teacher_help.expired.summary_returned": {
        "de": (
            "Deine Anfrage an eine Lehrperson ist abgelaufen. "
            "Die Lehrpersonen-Hilfe dieser Woche wurde dir zurückgegeben."
        ),
        "en": (
            "Your request for a teacher expired. "
            "This week's teacher help was given back."
        ),
        "fr": (
            "Ta demande d'aide à un enseignant a expiré. "
            "L'aide d'un enseignant de cette semaine t'a été rendue."
        ),
        "it": (
            "La tua richiesta di aiuto a un insegnante è scaduta. "
            "L'aiuto dell'insegnante di questa settimana ti è stato restituito."
        ),
    },
    # Read by the teacher an offer went to (#141). Teachers are addressed
    # formally, like every other message this backend writes to them.
    "teacher_help.dispatched.title": {
        "de": "Neue Hilfeanfrage für Sie",
        "en": "A new help request for you",
        "fr": "Une nouvelle demande d'aide pour vous",
        "it": "Una nuova richiesta di aiuto per Lei",
    },
    "teacher_help.dispatched.summary": {
        "de": "Fach: {subject}. Bitte nehmen Sie die Anfrage innerhalb von {minutes} Minuten an.",
        "en": "Subject: {subject}. Please accept the request within {minutes} minutes.",
        "fr": "Matière : {subject}. Merci d'accepter la demande dans les {minutes} minutes.",
        "it": "Materia: {subject}. Accetti la richiesta entro {minutes} minuti.",
    },
    # A standing offer (#391): made again to a teacher who let it lapse, open
    # until the request expires, so it names no minutes.
    "teacher_help.dispatched.summary_standing": {
        "de": "Fach: {subject}. Die Anfrage wartet weiterhin auf Sie. Bitte nehmen Sie sie an, sobald Sie können.",
        "en": "Subject: {subject}. The request is still waiting for you. Please accept it as soon as you can.",
        "fr": "Matière : {subject}. La demande vous attend toujours. Merci de l'accepter dès que possible.",
        "it": "Materia: {subject}. La richiesta La attende ancora. La accetti appena possibile.",
    },
    # An offer that closed (#455): it no longer asks the teacher to accept.
    # The summary is the subject line, when the notification names its
    # subject, followed by what became of the offer.
    "teacher_help.dispatched.title_closed": {
        "de": "Hilfeanfrage nicht mehr offen",
        "en": "Help request no longer open",
        "fr": "Demande d'aide plus disponible",
        "it": "Richiesta di aiuto non più aperta",
    },
    "teacher_help.dispatched.subject_line": {
        "de": "Fach: {subject}.",
        "en": "Subject: {subject}.",
        "fr": "Matière : {subject}.",
        "it": "Materia: {subject}.",
    },
    "teacher_help.dispatched.closed.expired": {
        "de": "Diese Anfrage ist abgelaufen.",
        "en": "This request has expired.",
        "fr": "Cette demande a expiré.",
        "it": "Questa richiesta è scaduta.",
    },
    "teacher_help.dispatched.closed.reassigned": {
        "de": "Diese Anfrage wurde an eine andere Lehrperson weitergegeben.",
        "en": "This request was passed on to another teacher.",
        "fr": "Cette demande a été transmise à un autre enseignant.",
        "it": "Questa richiesta è stata affidata a un altro insegnante.",
    },
    "teacher_help.dispatched.closed.withdrawn": {
        "de": "Diese Anfrage wurde von der lernenden Person zurückgezogen.",
        "en": "This request was withdrawn by the student.",
        "fr": "Cette demande a été retirée par l'élève.",
        "it": "Questa richiesta è stata ritirata dallo studente.",
    },
    # A teacher paused because an offer to them lapsed (#472). It names no
    # request: only why no new ones come, and how to get them again.
    "teacher_dispatch.paused.title": {
        "de": "Sie erhalten keine neuen Anfragen mehr",
        "en": "You are no longer receiving new requests",
        "fr": "Vous ne recevez plus de nouvelles demandes",
        "it": "Non riceve più nuove richieste",
    },
    "teacher_dispatch.paused.summary": {
        "de": (
            "Eine Hilfeanfrage für Sie wurde nicht innerhalb von {minutes} Minuten angenommen, "
            "daher sind Sie jetzt pausiert. Stellen Sie sich wieder auf verfügbar, "
            "sobald Sie Anfragen annehmen können."
        ),
        "en": (
            "A help request offered to you was not accepted within {minutes} minutes, "
            "so you are now paused. Set yourself to available again "
            "when you can take requests."
        ),
        "fr": (
            "Une demande d'aide qui vous était proposée n'a pas été acceptée dans les {minutes} minutes : "
            "vous êtes donc en pause. Repassez en disponible "
            "dès que vous pouvez accepter des demandes."
        ),
        "it": (
            "Una richiesta di aiuto proposta a Lei non è stata accettata entro {minutes} minuti, "
            "quindi ora è in pausa. Si imposti di nuovo come disponibile "
            "quando può accettare richieste."
        ),
    },
    # ── the dispatch reminder email (#141) ───────────────────────────────
    #
    # It leaves STOA, so it says that there is a request, its subject and where
    # to open it - never what the student wrote, sent or is called.
    "teacher_help.dispatched.email.subject": {
        "de": "STOA – Neue Hilfeanfrage: bitte innerhalb von {minutes} Minuten annehmen",
        "en": "STOA – New help request: please accept within {minutes} minutes",
        "fr": "STOA – Nouvelle demande d'aide : à accepter dans les {minutes} minutes",
        "it": "STOA – Nuova richiesta di aiuto: da accettare entro {minutes} minuti",
    },
    "teacher_help.dispatched.email.intro": {
        "de": "Ihnen wurde eine neue Hilfeanfrage zugewiesen.",
        "en": "A new help request has been offered to you.",
        "fr": "Une nouvelle demande d'aide vous a été attribuée.",
        "it": "Le è stata assegnata una nuova richiesta di aiuto.",
    },
    "teacher_help.dispatched.email.deadline": {
        "de": (
            "Bitte nehmen Sie sie innerhalb von {minutes} Minuten an, "
            "sonst wird sie einer anderen Lehrperson angeboten."
        ),
        "en": (
            "Please accept it within {minutes} minutes; "
            "after that it is offered to another teacher."
        ),
        "fr": (
            "Merci de l'accepter dans les {minutes} minutes ; "
            "passé ce délai, elle sera proposée à un autre enseignant."
        ),
        "it": (
            "La accetti entro {minutes} minuti, "
            "altrimenti verrà proposta a un altro insegnante."
        ),
    },
    "teacher_help.dispatched.email.action": {
        "de": "Anfrage in STOA öffnen",
        "en": "Open the request in STOA",
        "fr": "Ouvrir la demande dans STOA",
        "it": "Apri la richiesta in STOA",
    },
    "teacher_help.dispatched.email.footer": {
        "de": "Diese Erinnerung können Sie in STOA in den Benachrichtigungseinstellungen abschalten.",
        "en": "You can turn this reminder off in STOA's notification settings.",
        "fr": "Vous pouvez désactiver ce rappel dans les paramètres de notification de STOA.",
        "it": "Può disattivare questo promemoria nelle impostazioni delle notifiche di STOA.",
    },
    # ── a request waits while the teacher is away (#866) ─────────────────
    #
    # Not an offer: whoever opens STOA first gets it, so nothing here promises
    # the request. The email's footer is the dispatch reminder's.
    "teacher_help.waiting.title": {
        "de": "Eine Hilfeanfrage wartet",
        "en": "A help request is waiting",
        "fr": "Une demande d'aide est en attente",
        "it": "Una richiesta di aiuto è in attesa",
    },
    "teacher_help.waiting.summary": {
        "de": (
            "Fach: {subject}. Gerade ist keine Lehrperson frei. "
            "Öffnen Sie STOA, um die Anfrage anzunehmen, solange sie noch offen ist."
        ),
        "en": (
            "Subject: {subject}. No teacher is free right now. "
            "Open STOA to accept the request while it is still open."
        ),
        "fr": (
            "Matière : {subject}. Aucun enseignant n'est libre pour le moment. "
            "Ouvrez STOA pour accepter la demande tant qu'elle est encore ouverte."
        ),
        "it": (
            "Materia: {subject}. Al momento nessun insegnante è libero. "
            "Apra STOA per accettare la richiesta finché è ancora aperta."
        ),
    },
    "teacher_help.waiting.email.subject": {
        "de": "STOA – Eine Hilfeanfrage wartet auf eine Lehrperson",
        "en": "STOA – A help request is waiting for a teacher",
        "fr": "STOA – Une demande d'aide attend un enseignant",
        "it": "STOA – Una richiesta di aiuto attende un insegnante",
    },
    "teacher_help.waiting.email.intro": {
        "de": "Eine Hilfeanfrage wartet, und gerade ist keine Lehrperson frei.",
        "en": "A help request is waiting, and no teacher is free right now.",
        "fr": "Une demande d'aide est en attente et aucun enseignant n'est libre pour le moment.",
        "it": "Una richiesta di aiuto è in attesa e al momento nessun insegnante è libero.",
    },
    "teacher_help.waiting.email.how": {
        "de": (
            "Öffnen Sie STOA und lassen Sie es geöffnet: Ist die Anfrage noch offen, "
            "wird sie Ihnen innerhalb weniger Minuten angeboten."
        ),
        "en": (
            "Open STOA and keep it open: if the request is still waiting, "
            "it will be offered to you within a few minutes."
        ),
        "fr": (
            "Ouvrez STOA et laissez-le ouvert : si la demande est toujours en attente, "
            "elle vous sera proposée en quelques minutes."
        ),
        "it": (
            "Apra STOA e lo lasci aperto: se la richiesta è ancora in attesa, "
            "Le verrà proposta entro pochi minuti."
        ),
    },
    "teacher_help.waiting.email.action": {
        "de": "STOA öffnen",
        "en": "Open STOA",
        "fr": "Ouvrir STOA",
        "it": "Apri STOA",
    },
    # ── subjects, by `curriculum_service.SUPPORTED_SUBJECTS` id ────
    "subject.math": {
        "de": "Mathematik",
        "en": "Mathematics",
        "fr": "Mathématiques",
        "it": "Matematica",
    },
    "subject.physics": {
        "de": "Physik",
        "en": "Physics",
        "fr": "Physique",
        "it": "Fisica",
    },
    "subject.german": {
        "de": "Deutsch",
        "en": "German",
        "fr": "Allemand",
        "it": "Tedesco",
    },
    "subject.english": {
        "de": "Englisch",
        "en": "English",
        "fr": "Anglais",
        "it": "Inglese",
    },
    "moderation.update.title": {
        "de": "Meldung aktualisiert",
        "en": "Moderation case updated",
        "fr": "Signalement mis à jour",
        "it": "Segnalazione aggiornata",
    },
    "moderation.update.summary": {
        "de": "Der Status deiner Meldung ist {status}.",
        "en": "Moderation case status is {status}.",
        "fr": "Le statut de ton signalement est {status}.",
        "it": "Lo stato della tua segnalazione è {status}.",
    },
    # ── written once for a whole role, rendered for each reader (#108) ───
    "moderation.created.title": {
        "de": "Neuer Moderationsfall",
        "en": "New moderation case",
        "fr": "Nouveau cas de modération",
        "it": "Nuovo caso di moderazione",
    },
    # One sentence per severity: the adjective agrees with its noun differently
    # in each language, so a severity word dropped into one sentence would not.
    "moderation.created.summary.low": {
        "de": "Ein Moderationsfall mit niedrigem Schweregrad wurde gemeldet.",
        "en": "A low-severity moderation case was reported.",
        "fr": "Un cas de modération de gravité faible a été signalé.",
        "it": "È stato segnalato un caso di moderazione di gravità bassa.",
    },
    "moderation.created.summary.medium": {
        "de": "Ein Moderationsfall mit mittlerem Schweregrad wurde gemeldet.",
        "en": "A medium-severity moderation case was reported.",
        "fr": "Un cas de modération de gravité moyenne a été signalé.",
        "it": "È stato segnalato un caso di moderazione di gravità media.",
    },
    "moderation.created.summary.high": {
        "de": "Ein Moderationsfall mit hohem Schweregrad wurde gemeldet.",
        "en": "A high-severity moderation case was reported.",
        "fr": "Un cas de modération de gravité élevée a été signalé.",
        "it": "È stato segnalato un caso di moderazione di gravità alta.",
    },
    # A severity this table does not know is left out rather than shown raw.
    "moderation.created.summary": {
        "de": "Ein Moderationsfall wurde gemeldet.",
        "en": "A moderation case was reported.",
        "fr": "Un cas de modération a été signalé.",
        "it": "È stato segnalato un caso di moderazione.",
    },
    "subscription.update.title": {
        "de": "Abo-Anfrage aktualisiert",
        "en": "Subscription request updated",
        "fr": "Demande d'abonnement mise à jour",
        "it": "Richiesta di abbonamento aggiornata",
    },
    "subscription.update.summary": {
        "de": "Der Status der Abo-Anfrage ist {status}.",
        "en": "Subscription request status is {status}.",
        "fr": "Le statut de la demande d'abonnement est {status}.",
        "it": "Lo stato della richiesta di abbonamento è {status}.",
    },
    # ── the system message that opens a teacher help request ─────────────
    "teacher_help.system_message.prefix": {
        "de": "Anfrage an eine Lehrperson gestellt.",
        "en": "Teacher help requested.",
        "fr": "Demande d'aide à un enseignant envoyée.",
        "it": "Richiesta di aiuto a un insegnante inviata.",
    },
    # ── timeline entries on the student's and the parent's pages ─────────
    "activity.teacher_help_requested": {
        "de": "Anfrage an eine Lehrperson",
        "en": "Teacher help requested",
        "fr": "Aide d'un enseignant demandée",
        "it": "Aiuto di un insegnante richiesto",
    },
    "activity.question_asked": {
        "de": "Frage gestellt",
        "en": "Question asked",
        "fr": "Question posée",
        "it": "Domanda posta",
    },
    "activity.question_answered": {
        "de": "Frage beantwortet",
        "en": "Question answered",
        "fr": "Question répondue",
        "it": "Domanda risolta",
    },
    "activity.ai_conversation": {
        "de": "Unterhaltung mit dem Assistenten",
        "en": "AI conversation",
        "fr": "Conversation avec l'assistant",
        "it": "Conversazione con l'assistente",
    },
    "activity.practice_lesson_completed": {
        "de": "Übungslektion abgeschlossen",
        "en": "Practice lesson completed",
        "fr": "Leçon d'exercices terminée",
        "it": "Lezione di esercizi completata",
    },
    "activity.practice_mistake_logged": {
        "de": "Fehler notiert",
        "en": "Practice mistake logged",
        "fr": "Erreur notée",
        "it": "Errore annotato",
    },
    "activity.weekly_report_available": {
        "de": "Wochenbericht verfügbar",
        "en": "Weekly report available",
        "fr": "Rapport hebdomadaire disponible",
        "it": "Rapporto settimanale disponibile",
    },
    "activity.subject.unknown": {
        "de": "Allgemein",
        "en": "General",
        "fr": "Général",
        "it": "Generale",
    },
    # ── what a student is told after a practice answer (#128) ───────────
    #
    # Only for an exercise that brings no feedback of its own; an exercise's
    # own feedback is content, in `translations` where it has been translated.
    # A wrong answer is told, in this order: the line of the rule that explains
    # it (`practice.feedback.<rule>`, one per `error_causes.RULES`), else the
    # calculation line when the key holds a digit, else the line that fits any
    # subject - vocabulary, reading and concept questions have no working to
    # check (#565). `practice_projection_service.answer_feedback` chooses.
    "practice.feedback.correct": {
        "de": "Richtig!",
        "en": "Correct!",
        "fr": "Exact !",
        "it": "Giusto!",
    },
    "practice.feedback.incorrect": {
        "de": "Nicht ganz. Schau dir die Aufgabe nochmals an und versuch es nochmal.",
        "en": "Not quite. Take another look at the question and try again.",
        "fr": "Pas tout à fait. Relis la consigne et réessaie.",
        "it": "Non proprio. Rileggi la consegna e riprova.",
    },
    "practice.feedback.incorrect_calculation": {
        "de": "Nicht ganz. Prüfe deinen Rechenweg und versuche es nochmal.",
        "en": "Not quite. Check your working and try again.",
        "fr": "Pas tout à fait. Vérifie ton raisonnement et réessaie.",
        "it": "Non proprio. Controlla il tuo procedimento e riprova.",
    },
    "practice.feedback.sign": {
        "de": "Fast – prüfe das Vorzeichen.",
        "en": "Almost – check the sign.",
        "fr": "Presque – vérifie le signe.",
        "it": "Quasi – controlla il segno.",
    },
    "practice.feedback.close": {
        "de": "Knapp daneben – prüfe deine Rechnung und das Runden.",
        "en": "Very close – check your calculation and your rounding.",
        "fr": "Tout près – vérifie ton calcul et l’arrondi.",
        "it": "Ci sei quasi – controlla il calcolo e l’arrotondamento.",
    },
    "practice.feedback.unreduced": {
        "de": "Der Wert stimmt – kürze den Bruch noch vollständig.",
        "en": "The value is right – now simplify the fraction fully.",
        "fr": "La valeur est juste – simplifie encore complètement la fraction.",
        "it": "Il valore è giusto – semplifica ancora del tutto la frazione.",
    },
    # ── year groups, named for the assistant in the answer's language ────
    #
    # `learning_profile_service.GRADE_LEVEL_CODES` is the set; these are the
    # only place each code is written out as something a person says, and the
    # system prompt reads them. A code with no line here would reach the model
    # as nothing at all, so the suite checks the two tables against each other
    # rather than trusting this list to stay complete.
    # Each line is the SAME year of compulsory school said four ways, not the
    # German one translated word for word. The anchor is the HarmoS year in
    # `learning_profile_service.GRADE_LEVEL_HARMOS_YEARS`, and the three
    # language areas number that year differently: the German labels count
    # Zurich's way (HarmoS year minus the two kindergarten years), the French
    # ones count HarmoS itself, as Romandie now does, and the Italian ones
    # follow Ticino's 5 years of elementare and 4 of media. Translating
    # literally produces a year that is not the student's (6e année primaire is
    # two years younger than 6. Primarklasse) or one that does not exist at all
    # (Ticino has no 6ª elementare, and its media stops at 4ª).
    "grade.grade_1_primary": {
        "de": "1. Primarklasse",
        "en": "year 1 of primary school",
        "fr": "3e année primaire (3P)",
        "it": "1ª elementare",
    },
    "grade.grade_2_primary": {
        "de": "2. Primarklasse",
        "en": "year 2 of primary school",
        "fr": "4e année primaire (4P)",
        "it": "2ª elementare",
    },
    "grade.grade_3_primary": {
        "de": "3. Primarklasse",
        "en": "year 3 of primary school",
        "fr": "5e année primaire (5P)",
        "it": "3ª elementare",
    },
    "grade.grade_4_primary": {
        "de": "4. Primarklasse",
        "en": "year 4 of primary school",
        "fr": "6e année primaire (6P)",
        "it": "4ª elementare",
    },
    "grade.grade_5_primary": {
        "de": "5. Primarklasse",
        "en": "year 5 of primary school",
        "fr": "7e année primaire (7P)",
        "it": "5ª elementare",
    },
    "grade.grade_6_primary": {
        "de": "6. Primarklasse",
        "en": "year 6 of primary school",
        "fr": "8e année primaire (8P)",
        "it": "1ª media",
    },
    "grade.grade_7_secondary": {
        "de": "7. Klasse (Sekundarstufe I)",
        "en": "year 7, lower secondary school",
        "fr": "9e année (secondaire I)",
        "it": "2ª media",
    },
    "grade.grade_8_secondary": {
        "de": "8. Klasse (Sekundarstufe I)",
        "en": "year 8, lower secondary school",
        "fr": "10e année (secondaire I)",
        "it": "3ª media",
    },
    "grade.grade_9_secondary": {
        "de": "9. Klasse (Sekundarstufe I)",
        "en": "year 9, lower secondary school",
        "fr": "11e année (secondaire I)",
        "it": "4ª media",
    },
    "grade.grade_secondary_i": {
        "de": "Sekundarstufe I (Schuljahr nicht angegeben)",
        "en": "lower secondary school (no year given)",
        "fr": "degré secondaire I (année non précisée)",
        "it": "scuola media (anno non indicato)",
    },
    # Upper secondary (#419) is a stage past compulsory school, named as the
    # stage each language area calls it, with the school type a student knows
    # it by. No year: the profile was never told one.
    "grade.grade_secondary_ii": {
        "de": "Sekundarstufe II (Gymnasium, Mittelschule)",
        "en": "upper secondary school (Gymnasium)",
        "fr": "degré secondaire II (gymnase, collège, lycée)",
        "it": "scuola media superiore (liceo)",
    },
    # ── profile choices, named for the student picking one (#310) ────────
    #
    # `learning_profile_service.PROFILE_CHOICES` is the set and the order;
    # these are the names in the list the client renders. The year is the same
    # HarmoS year as the `grade.*` lines above, counted each language area's
    # way; those are phrased to sit inside the assistant's sentence, these
    # stand alone in a dropdown.
    "choice.grade.grade_1_primary": {
        "de": "1. Primarklasse",
        "en": "Year 1 (primary school)",
        "fr": "3e année primaire (3P)",
        "it": "1ª elementare",
    },
    "choice.grade.grade_2_primary": {
        "de": "2. Primarklasse",
        "en": "Year 2 (primary school)",
        "fr": "4e année primaire (4P)",
        "it": "2ª elementare",
    },
    "choice.grade.grade_3_primary": {
        "de": "3. Primarklasse",
        "en": "Year 3 (primary school)",
        "fr": "5e année primaire (5P)",
        "it": "3ª elementare",
    },
    "choice.grade.grade_4_primary": {
        "de": "4. Primarklasse",
        "en": "Year 4 (primary school)",
        "fr": "6e année primaire (6P)",
        "it": "4ª elementare",
    },
    "choice.grade.grade_5_primary": {
        "de": "5. Primarklasse",
        "en": "Year 5 (primary school)",
        "fr": "7e année primaire (7P)",
        "it": "5ª elementare",
    },
    "choice.grade.grade_6_primary": {
        "de": "6. Primarklasse",
        "en": "Year 6 (primary school)",
        "fr": "8e année primaire (8P)",
        "it": "1ª media",
    },
    "choice.grade.grade_7_secondary": {
        "de": "7. Klasse (Sekundarstufe I)",
        "en": "Year 7 (lower secondary)",
        "fr": "9e année (secondaire I)",
        "it": "2ª media",
    },
    "choice.grade.grade_8_secondary": {
        "de": "8. Klasse (Sekundarstufe I)",
        "en": "Year 8 (lower secondary)",
        "fr": "10e année (secondaire I)",
        "it": "3ª media",
    },
    "choice.grade.grade_9_secondary": {
        "de": "9. Klasse (Sekundarstufe I)",
        "en": "Year 9 (lower secondary)",
        "fr": "11e année (secondaire I)",
        "it": "4ª media",
    },
    "choice.grade.grade_secondary_i": {
        "de": "Sekundarstufe I, Schuljahr weiss ich nicht",
        "en": "Lower secondary, not sure which year",
        "fr": "Secondaire I, je ne sais pas quelle année",
        "it": "Scuola media, non so quale anno",
    },
    "choice.grade.grade_secondary_ii": {
        "de": "Sekundarstufe II (Gymnasium, Mittelschule)",
        "en": "Upper secondary (Gymnasium)",
        "fr": "Secondaire II (gymnase, collège, lycée)",
        "it": "Scuola media superiore (liceo)",
    },
    # How the assistant answers (#314), in the order the student is offered
    # them. Named for what the student gets; never "cold" for the short one.
    "choice.answer_style.standard": {
        "de": "Ausgewogen",
        "en": "Balanced",
        "fr": "Équilibré",
        "it": "Equilibrato",
    },
    "choice.answer_style.concise": {
        "de": "Kurz und genau",
        "en": "Short and precise",
        "fr": "Court et précis",
        "it": "Breve e preciso",
    },
    "choice.answer_style.encouraging": {
        "de": "Geduldig und ermutigend",
        "en": "Patient and encouraging",
        "fr": "Patient et encourageant",
        "it": "Paziente e incoraggiante",
    },
    "choice.answer_style.vivid": {
        "de": "Mit Vergleichen und Beispielen",
        "en": "With comparisons and examples",
        "fr": "Avec des comparaisons et des exemples",
        "it": "Con paragoni ed esempi",
    },
    # The interface (#803) is named by how much it shows, never by an age.
    "choice.interface_mode.auto": {
        "de": "Automatisch nach Klasse",
        "en": "Automatic, by year group",
        "fr": "Automatique, selon le degré scolaire",
        "it": "Automatico, in base alla classe",
    },
    "choice.interface_mode.simple": {
        "de": "Einfach",
        "en": "Simple",
        "fr": "Simple",
        "it": "Semplice",
    },
    "choice.interface_mode.full": {
        "de": "Vollständig",
        "en": "Full",
        "fr": "Complet",
        "it": "Completo",
    },
    # ── review: how well a due question is likely still remembered (#447) ─
    # One per `review_scheduler.RECALL_BANDS` band. Words, never a percentage:
    # a child cannot act on "62 %".
    "review.band.fresh": {
        "de": "Noch frisch",
        "en": "Still fresh",
        "fr": "Encore frais",
        "it": "Ancora fresco",
    },
    "review.band.fading": {
        "de": "Etwas verschwommen",
        "en": "Getting fuzzy",
        "fr": "Un peu flou",
        "it": "Un po’ sfocato",
    },
    "review.band.forgetting": {
        "de": "Fast vergessen",
        "en": "Almost forgotten",
        "fr": "Presque oublié",
        "it": "Quasi dimenticato",
    },
    "review.band.forgotten": {
        "de": "Wahrscheinlich vergessen",
        "en": "Probably forgotten",
        "fr": "Sans doute oublié",
        "it": "Probabilmente dimenticato",
    },
}


def _merged(*tables: dict[str, dict[str, str]]) -> dict[str, dict[str, str]]:
    merged: dict[str, dict[str, str]] = {}
    for table in tables:
        shared = set(merged) & set(table)
        if shared:
            raise RuntimeError(f"catalog keys defined twice: {sorted(shared)}")
        merged.update(table)
    return merged


TEXT: dict[str, dict[str, str]] = _merged(
    _COPY,
    _AUTOMATION_TEXT,
    _EMAIL_TEXT,
    _ERROR_CAUSE_TEXT,
    _ERROR_TEXT,
    _ISSUE_TEXT,
    _LIGHTHOUSE_CHAT_TEXT,
    _RECONCILIATION_TEXT,
    _WEEKLY_REPORT_TEXT,
)


def text(key: str, locale: str, **values: Any) -> str:
    """One line of copy in the reader's language.

    A locale the table has no entry for falls back to the default rather than
    failing: a missing translation costs the language, never the message.
    """
    variants = TEXT[key]
    rendered = variants.get(locale) or variants[locale_service.DEFAULT_LOCALE]
    return rendered.format(**values) if values else rendered
