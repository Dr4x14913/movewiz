"""Dedicated, backend-only localization for the transactional emails.

These strings are intentionally kept separate from the frontend i18n bundles
(``movewiz-frontend/src/i18n/locales/*``), which carry far more than an email
needs (navigation, forms, popups, maps...). Keeping a small, self-contained set
here means the wording and structure of the emails can evolve independently of
the UI copy.

The frontend sends the user's chosen locale as ``language`` on each relevant
request. :func:`normalize_lang` coerces that value to a supported locale and
falls back to English when it is missing or unsupported, so a missing/unknown
language can never break email rendering.
"""

from datetime import datetime

DEFAULT_LANG = 'en'

_MONTHS = {
    'en': ['January', 'February', 'March', 'April', 'May', 'June',
           'July', 'August', 'September', 'October', 'November', 'December'],
    'fr': ['janvier', 'février', 'mars', 'avril', 'mai', 'juin',
           'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'],
}

EMAIL_LOCALES = {
    'en': {
        'subjects': {
            'eventCreated': '[Movewiz] Your carpool "{event_name}" has been created',
            'newParticipant': '[Movewiz] {participant} from {city} joined the carpool "{event_name}"',
            'newParticipantNoCity': '[Movewiz] {participant} joined the carpool "{event_name}"',
            'registrationConfirmed': '[Movewiz] Registration confirmed for carpool "{event_name}"',
            'registrationUpdated': '[Movewiz] Your registration for carpool "{event_name}" has been updated',
            'eventUpdated': '[Movewiz] Carpool "{event_name}" has been updated',
            'newMessage': '[Movewiz] New message about "{event_name}"',
        },
        'event_creation': {
            'header': 'Your carpool is ready',
            'greeting': 'Hello,',
            'intro': 'Thanks for creating the carpool "<strong>{eventName}</strong>". Here are the details and your access links.',
            'details': 'Carpool details',
            'labelName': 'Name',
            'labelFirstName': 'First name',
            'labelEventName': 'Carpool name',
            'labelDate': 'Date',
            'labelAddress': 'Address',
            'openEvent': 'View the carpool',
            'editEvent': 'Edit or delete',
            'comments': 'Details',
            'publicLinkNote': 'Public link to share to invite participants',
            'adminLinkNote': 'Carpool administration link — keep it safe and to yourself',
            'footer': 'Best regards,\nThe MoveWiz team',
        },
        'new_participant': {
            'header': 'New participant',
            'greeting': 'Hello,',
            'intro': 'A new participant, <strong>{name}</strong>, has just signed up to join the carpool "{eventName}".',
            'details': 'Participant details',
            'labelRole': 'Role',
            'labelEmail': 'Email',
            'labelPhone': 'Phone',
            'labelAddress': 'Address',
            'viewEvent': 'View the map',
            'hiddenEmail': 'Hidden email',
            'comments': 'Comments',
            'footer': 'Best regards,\nThe MoveWiz team',
        },
        # Rendered through event_creation.html: same keys, update-oriented wording.
        'event_update': {
            'header': 'Your carpool has been updated',
            'greeting': 'Hello,',
            'intro': 'The carpool "<strong>{eventName}</strong>" you organize has been updated. Here are the details and your access links.',
            'details': 'Carpool details',
            'labelName': 'Name',
            'labelFirstName': 'First name',
            'labelEventName': 'Carpool name',
            'labelDate': 'Date',
            'labelAddress': 'Address',
            'openEvent': 'View the carpool',
            'editEvent': 'Edit or delete',
            'comments': 'Details',
            'publicLinkNote': 'Public link to share to invite participants',
            'adminLinkNote': 'Carpool administration link — keep it safe and to yourself',
            'footer': 'Best regards,\nThe MoveWiz team',
        },
        # Rendered through participant_registered.html: same keys, update-oriented wording.
        'participant_update': {
            'header': 'Your registration has been updated',
            'greeting': 'Hello',
            'intro': 'Your registration for the carpool "<strong>{eventName}</strong>" on <strong>{date}</strong> has been updated. Here are your registration details.',
            'details': 'Your registration details',
            'labelName': 'Name',
            'labelFirstName': 'First name',
            'labelAddress': 'Your departure address',
            'labelRole': 'Your role',
            'labelPhone': 'Your phone',
            'labelComments': 'Comments',
            'hideEmail': 'Hide my email',
            'showEmail': 'Do not hide my email',
            'notifyMe': 'Notify me of new registrations',
            'noNotifyMe': 'Do not notify me of new registrations',
            'viewEvent': 'View the carpool',
            'editButton': 'Edit my registration',
            'footer': 'See you soon!\n\nBest regards,\nThe MoveWiz team',
        },
        'participant_registered': {
            'header': 'Registration confirmed',
            # The greeting is a prefix: the template appends the participant's
            # name and a comma, bold, before the colon (e.g. "Hello Jane Doe:").
            'greeting': 'Hello',
            'intro': 'Your registration for the carpool "<strong>{eventName}</strong>" on <strong>{date}</strong> is confirmed.',
            'details': 'Your registration details',
            'labelName': 'Name',
            'labelFirstName': 'First name',
            'labelAddress': 'Your departure address',
            'labelRole': 'Your role',
            'labelPhone': 'Your phone',
            'labelComments': 'Comments',
            'hideEmail': 'Hide my email',
            'showEmail': 'Do not hide my email',
            'notifyMe': 'Notify me of new registrations',
            'noNotifyMe': 'Do not notify me of new registrations',
            'viewEvent': 'View the carpool',
            'editButton': 'Edit my registration',
            'footer': 'See you soon!\n\nBest regards,\nThe MoveWiz team',
        },
        'contact': {
            'header': 'New message',
            'greeting': 'Hello,',
            'intro': 'You received a new message about the carpool "<strong>{eventName}</strong>".',
            'from': 'From',
            'viewIntro': 'To open the carpool:',
            'viewEvent': 'View the carpool',
            'footer': 'Best regards,\nThe MoveWiz team',
        },
        'mode': {
            'driver': 'Driver',
            'passenger': 'Passenger',
            'both': 'Driver or passenger',
        },
    },
    'fr': {
        'subjects': {
            'eventCreated': '[Movewiz] Votre covoiturage « {event_name} » a été créé',
            'newParticipant': '[Movewiz] {participant} de {city} a rejoint le covoiturage « {event_name} »',
            'newParticipantNoCity': '[Movewiz] {participant} a rejoint le covoiturage « {event_name} »',
            'registrationConfirmed': '[Movewiz] Inscription confirmée pour covoiturage « {event_name} »',
            'registrationUpdated': '[Movewiz] Votre inscription au covoiturage « {event_name} » a été modifiée',
            'eventUpdated': '[Movewiz] Le covoiturage « {event_name} » a été modifié',
            'newMessage': '[Movewiz] Nouveau message au sujet de « {event_name} »',
        },
        'event_creation': {
            'header': 'Votre covoiturage est prêt',
            'greeting': 'Bonjour,',
            'intro': 'Merci d\'avoir créé le covoiturage « <strong>{eventName}</strong> ». Voici les détails et vos liens d\'accès.',
            'details': 'Détails du covoiturage',
            'labelName': 'Nom',
            'labelFirstName': 'Prénom',
            'labelEventName': 'Nom du covoiturage',
            'labelDate': 'Date',
            'labelAddress': 'Adresse',
            'openEvent': 'Voir le covoiturage',
            'editEvent': 'Modifier ou supprimer',
            'comments': 'Précisions',
            'publicLinkNote': 'Lien public à partager pour inviter des participants',
            'adminLinkNote': 'Lien d\'administration du covoiturage, à garder pour vous bien au chaud',
            'footer': 'Cordialement,\nL\'équipe MoveWiz',
        },
        'new_participant': {
            'header': 'Nouveau participant',
            'greeting': 'Bonjour,',
            'intro': 'Un nouveau participant, <strong>{name}</strong>, vient de s\'inscrire pour participer au covoiturage « {eventName} ».',
            'details': 'Détails du participant',
            'labelRole': 'Rôle',
            'labelEmail': 'E-mail',
            'labelPhone': 'Téléphone',
            'labelAddress': 'Adresse',
            'viewEvent': 'Voir la carte',
            'hiddenEmail': 'E-mail masqué',
            'comments': 'Commentaires',
            'footer': 'Cordialement,\nL\'équipe MoveWiz',
        },
        # Rendered through event_creation.html: same keys, update-oriented wording.
        'event_update': {
            'header': 'Votre covoiturage a été modifié',
            'greeting': 'Bonjour,',
            'intro': 'Le covoiturage « <strong>{eventName}</strong> » que vous organisez a été modifié. Voici les détails et vos liens d\'accès.',
            'details': 'Détails du covoiturage',
            'labelName': 'Nom',
            'labelFirstName': 'Prénom',
            'labelEventName': 'Nom du covoiturage',
            'labelDate': 'Date',
            'labelAddress': 'Adresse',
            'openEvent': 'Voir le covoiturage',
            'editEvent': 'Modifier ou supprimer',
            'comments': 'Précisions',
            'publicLinkNote': 'Lien public à partager pour inviter des participants',
            'adminLinkNote': 'Lien d\'administration du covoiturage, à garder pour vous bien au chaud',
            'footer': 'Cordialement,\nL\'équipe MoveWiz',
        },
        # Rendered through participant_registered.html: same keys, update-oriented wording.
        'participant_update': {
            'header': 'Votre inscription a été modifiée',
            'greeting': 'Bonjour',
            'intro': 'Votre inscription au covoiturage « <strong>{eventName}</strong> » du <strong>{date}</strong> a été modifiée. Voici les détails de votre inscription.',
            'details': 'Détails de votre inscription',
            'labelName': 'Nom',
            'labelFirstName': 'Prénom',
            'labelAddress': 'Votre adresse de départ',
            'labelRole': 'Votre rôle',
            'labelPhone': 'Votre Téléphone',
            'labelComments': 'Commentaire',
            'hideEmail': 'Masquer mon e-mail',
            'showEmail': 'Ne pas masquer mon e-mail',
            'notifyMe': 'M\'avertir des nouvelles inscriptions',
            'noNotifyMe': 'Ne pas m\'avertir des nouvelles inscriptions',
            'viewEvent': 'Voir le covoiturage',
            'editButton': 'Modifier mon inscription',
            'footer': 'À bientôt !\n\nCordialement,\nL\'équipe MoveWiz',
        },
        'participant_registered': {
            'header': 'Inscription confirmée',
            # The greeting is a prefix: the template appends the participant's
            # name and a comma, bold, before the colon (e.g. "Bonjour Jane Doe,").
            'greeting': 'Bonjour',
            'intro': 'Votre inscription au covoiturage « <strong>{eventName}</strong> » du <strong>{date}</strong> est confirmée.',
            'details': 'Détails de votre inscription',
            'labelName': 'Nom',
            'labelFirstName': 'Prénom',
            'labelAddress': 'Votre adresse de départ',
            'labelRole': 'Votre rôle',
            'labelPhone': 'Votre Téléphone',
            'labelComments': 'Commentaire',
            'hideEmail': 'Masquer mon e-mail',
            'showEmail': 'Ne pas masquer mon e-mail',
            'notifyMe': 'M\'avertir des nouvelles inscriptions',
            'noNotifyMe': 'Ne pas m\'avertir des nouvelles inscriptions',
            'viewEvent': 'Voir le covoiturage',
            'editButton': 'Modifier mon inscription',
            'footer': 'À bientôt !\n\nCordialement,\nL\'équipe MoveWiz',
        },
        'contact': {
            'header': 'Nouveau message',
            'greeting': 'Bonjour,',
            'intro': 'Vous avez reçu un nouveau message concernant le covoiturage « <strong>{eventName}</strong> ».',
            'from': 'De',
            'viewIntro': 'Pour ouvrir le covoiturage :',
            'viewEvent': 'Voir le covoiturage',
            'footer': 'Cordialement,\nL\'équipe MoveWiz',
        },
        'mode': {
            'driver': 'Conducteur',
            'passenger': 'Passager',
            'both': 'Conducteur ou passager',
        },
    },
}


def normalize_lang(value):
    """Return a supported locale, falling back to the default.

    Accepts the raw ``language`` value coming from the request (case-insensitive)
    and returns :data:`DEFAULT_LANG` for anything missing or unsupported.
    """
    if isinstance(value, str) and value.lower() in EMAIL_LOCALES:
        return value.lower()
    return DEFAULT_LANG


def get_locale(lang):
    """Return the full locale bundle for ``lang`` (default-safe)."""
    return EMAIL_LOCALES[normalize_lang(lang)]


def strings(lang, email_type):
    """Return the dict of localized strings for one email type.

    Templates receive this dict as ``t`` and read values like ``{{ t.header }}``.
    """
    return get_locale(lang)[email_type]


def subject(lang, key):
    """Return a localized email subject line for ``key``.

    Some subjects contain ``{...}`` placeholders (e.g. ``newMessage`` includes
    ``{event_name}``); the caller is responsible for ``.format(...)``-ing those.
    """
    return get_locale(lang)['subjects'][key]


def format_date(lang, value):
    """Render an ISO ``YYYY-MM-DD`` date in the locale's natural format.

    English reads like ``July 15, 2026``; French like ``15 juillet 2026``.
    Values that cannot be parsed are returned unchanged so email rendering is
    never broken by bad stored data.
    """
    try:
        parsed = datetime.strptime(value, '%Y-%m-%d')
    except (ValueError, TypeError):
        return value
    lang = normalize_lang(lang)
    months = _MONTHS[lang]
    if lang == 'fr':
        return f'{parsed.day} {months[parsed.month - 1]} {parsed.year}'
    return f'{months[parsed.month - 1]} {parsed.day}, {parsed.year}'
