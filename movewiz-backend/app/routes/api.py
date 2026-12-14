import uuid
from datetime import datetime
from email_validator import validate_email, EmailNotValidError

from flask import render_template
from flask import Blueprint, request, jsonify
from markupsafe import escape
from ..config import Config
from ..extensions import db, limiter
from ..models import Event, Participant
from ..services import send_email_async, notify_all, verify_turnstile
from ..email_locales import strings, subject, normalize_lang, get_locale, format_date

api_bp = Blueprint('api', __name__)

# The only event fields a client may update through /api/editEvent.
EDITABLE_EVENT_FIELDS = {
    'firstName', 'lastName', 'email', 'eventName',
    'datePicker', 'address', 'latitude', 'longitude', 'comments',
}

# The only participant fields a client may update through /api/editParticipant.
EDITABLE_PARTICIPANT_FIELDS = {
    'firstName', 'lastName', 'mode', 'showEmail',
    'latitude', 'longitude', 'address', 'comments',
    'phoneNumber', 'notifyMe',
}

# Roles a participant can pick at registration / in the edit form.
VALID_MODES = ('driver', 'passenger', 'both')

# Label keys used in the edit-recap email, per event field.
EVENT_UPDATE_FIELD_LABELS = {
    'eventName': 'labelEventName',
    'email': 'labelEmail',
    'address': 'labelAddress',
    'comments': 'labelComments',
}


def _build_event_change_rows(event_before, updates, lang, t):
    """Build the before/after recap rows for the edit-recap email.

    ``event_before`` holds the values captured before the update was applied;
    ``updates`` holds the new (already validated) values. Fields whose value
    did not change are skipped. ``firstName``/``lastName`` are shown as a
    single "Contact" row and ``datePicker`` as a single "Date" row; raw
    coordinate changes alone do not produce a row (they move the pin on the
    map without changing any displayed value).
    """
    no_value = t['noValue']

    def display(value):
        if value is None or value == '':
            return no_value
        return str(value)

    rows = []

    contact_before = f'{event_before.firstName or ""} {event_before.lastName or ""}'.strip()
    contact_after = f'{updates.get("firstName", event_before.firstName) or ""} {updates.get("lastName", event_before.lastName) or ""}'.strip()
    if contact_before != contact_after:
        rows.append({'label': t['labelContact'],
                     'oldValue': contact_before or no_value,
                     'newValue': contact_after or no_value})

    before_date = format_date(lang, event_before.datePicker)
    after_date = format_date(lang, updates.get('datePicker', event_before.datePicker))
    if before_date != after_date:
        rows.append({'label': t['labelDate'], 'oldValue': before_date, 'newValue': after_date})

    for field, label_key in EVENT_UPDATE_FIELD_LABELS.items():
        if field not in updates:
            continue
        old_value = getattr(event_before, field) or ''
        new_value = updates[field] or ''
        if old_value == new_value:
            continue
        rows.append({'label': t[label_key],
                     'oldValue': display(old_value),
                     'newValue': display(new_value)})

    return rows


def _build_participant_change_rows(before, updates, lang, t):
    """Build the before/after recap rows for the registration-edit email.

    ``before`` maps the participant fields captured before the update to
    their old values; ``updates`` holds the new (already validated) values.
    Fields whose value did not change are skipped, and raw coordinate changes
    alone produce no row (they move the pin without changing displayed
    values).
    """
    no_value = t['noValue']
    mode_labels = get_locale(lang)['mode']

    rows = []

    if 'firstName' in updates or 'lastName' in updates:
        old_name = f'{before["firstName"] or ""} {before["lastName"] or ""}'.strip()
        new_name = f'{updates.get("firstName", before["firstName"]) or ""} {updates.get("lastName", before["lastName"]) or ""}'.strip()
        if old_name != new_name:
            rows.append({'label': f'{t["labelFirstName"]} {t["labelLastName"]}',
                         'oldValue': old_name or no_value,
                         'newValue': new_name or no_value})

    if 'mode' in updates and before['mode'] != updates['mode']:
        rows.append({'label': t['labelRole'],
                     'oldValue': mode_labels[before['mode']],
                     'newValue': mode_labels[updates['mode']]})

    for field, label_key in (('address', 'labelAddress'),
                             ('phoneNumber', 'labelPhone'),
                             ('comments', 'labelComments')):
        if field not in updates:
            continue
        old_value = before[field] or ''
        new_value = updates[field] or ''
        if old_value == new_value:
            continue
        rows.append({'label': t[label_key],
                     'oldValue': old_value or no_value,
                     'newValue': new_value or no_value})

    return rows


def _active_event_by_token(token, token_type='readToken'):
    """Look up an event by token, ignoring deleted (active=0) events."""
    return Event.query.filter_by(**{token_type: token, 'active': True}).first()


def _missing_fields(data, required):
    return [f for f in required if f not in data or data[f] is None or data[f] == '']


def _validate_email(value):
    try:
        validate_email(value, check_deliverability=False)
        return True
    except EmailNotValidError:
        return False


def _validate_date(value):
    try:
        datetime.strptime(value, '%Y-%m-%d')
        return True
    except (ValueError, TypeError):
        return False


def _validate_string(value, max_length):
    return isinstance(value, str) and len(value) <= max_length


def _validate_coord(value, min_value, max_value):
    """Return the value as a float within [min_value, max_value], else None.

    Accepts numbers and numeric strings (the frontend sends numbers);
    anything else would make MySQL raise an error (500) on insert/update.
    """
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        number = float(value)
    elif isinstance(value, str) and value.strip():
        try:
            number = float(value.strip())
        except ValueError:
            return None
    else:
        return None
    if not min_value <= number <= max_value:
        return None
    return number


def _validate_event_updates(data):
    """Validate the event fields a client may update.

    Returns (updates, errors): updates maps whitelisted fields to
    normalized values (coordinates as floats), errors lists the names of
    the invalid fields. Unknown keys are dropped, not applied.
    """
    updates = {}
    errors = []
    for field, value in data.items():
        if field not in EDITABLE_EVENT_FIELDS or value is None:
            continue
        if field in ('firstName', 'lastName'):
            ok = _validate_string(value, 255)
        elif field == 'email':
            ok = value == '' or _validate_email(value)
        elif field == 'eventName':
            ok = _validate_string(value, 255) and value != ''
        elif field == 'datePicker':
            ok = isinstance(value, str) and _validate_date(value)
        elif field == 'address':
            ok = _validate_string(value, 65535)
        elif field == 'latitude':
            value = _validate_coord(value, -90, 90)
            ok = value is not None
        elif field == 'longitude':
            value = _validate_coord(value, -180, 180)
            ok = value is not None
        elif field == 'comments':
            ok = isinstance(value, str)
        if ok:
            updates[field] = value
        else:
            errors.append(field)
    return updates, errors


def _validate_participant_updates(data):
    """Validate the participant fields a client may update.

    Returns (updates, errors): updates maps whitelisted fields to
    normalized values (coordinates as floats), errors lists the names of
    the invalid fields. Unknown keys are dropped, not applied.
    """
    updates = {}
    errors = []
    for field, value in data.items():
        if field not in EDITABLE_PARTICIPANT_FIELDS or value is None:
            continue
        if field in ('firstName', 'lastName'):
            ok = _validate_string(value, 255)
        elif field == 'mode':
            ok = value in VALID_MODES
        elif field in ('showEmail', 'notifyMe'):
            ok = isinstance(value, bool)
        elif field == 'latitude':
            value = _validate_coord(value, -90, 90)
            ok = value is not None
        elif field == 'longitude':
            value = _validate_coord(value, -180, 180)
            ok = value is not None
        elif field == 'address':
            ok = _validate_string(value, 65535)
        elif field == 'comments':
            ok = isinstance(value, str)
        elif field == 'phoneNumber':
            ok = _validate_string(value, 20)
        else:
            ok = False
        if ok:
            updates[field] = value
        else:
            errors.append(field)
    return updates, errors


def _participant_from_request(data):
    """Resolve the participant a mutation targets from the request body.

    Two authorization paths are supported:
    - editToken only: the participant acts on their own registration.
    - editToken + participantId: the token is the event edit token and the
      organizer acts on the participant with that id in the same event.

    Returns (participant, error_response); exactly one is not None.
    """
    token = data.get('editToken')
    if not token:
        return None, (jsonify({'error': 'Edit token is required'}), 400)

    participant_id = data.get('participantId')
    if participant_id is not None:
        try:
            participant_id = int(participant_id)
        except (TypeError, ValueError):
            return None, (jsonify({'error': 'Invalid participantId'}), 400)
        event = _active_event_by_token(token, 'editToken')
        if not event:
            return None, (jsonify({'error': 'Event not found'}), 404)
        participant = Participant.query.filter_by(
            id=participant_id, eventId=event.id).first()
        if not participant:
            return None, (jsonify({'error': 'Participant not found'}), 404)
        return participant, None

    participant = Participant.query.filter_by(editToken=token).first()
    if not participant or participant.get_event() is None:
        return None, (jsonify({'error': 'Participant not found'}), 404)
    return participant, None


def _frontend_url(path, token):
    """Build a public frontend link from the trusted FRONTEND_BASE_URL config.

    These links are embedded in notification emails sent to every participant,
    so they must never be built from client input: a malicious browser could
    otherwise inject phishing URLs into those emails.
    """
    return f"{Config.FRONTEND_BASE_URL}{path}?token={token}"


@api_bp.route('/api/createEvent', methods=['POST'])
@limiter.limit("15 per 10 minutes")
def create_event():
    """Create a new event

    Requires Cloudflare Turnstile verification. Sends confirmation email on success.

    ---
    tags:
      - Events
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - eventName
            - datePicker
            - address
            - latitude
            - longitude
            - turnstileToken
          properties:
            firstName:
              type: string
            lastName:
              type: string
            email:
              type: string
              format: email
            eventName:
              type: string
            datePicker:
              type: string
              format: date
              pattern: '^\\d{4}-\\d{2}-\\d{2}$'
            address:
              type: string
            latitude:
              type: number
            longitude:
              type: number
            comments:
              type: string
            organizerNotify:
              type: boolean
              default: true
              description: Email the organizer when a new participant registers
            turnstileToken:
              type: string
              description: Cloudflare Turnstile response token
    responses:
      201:
        description: Event created
        schema:
          type: object
          properties:
            readUrl:
              type: string
            writeUrl:
              type: string
      400:
        description: Missing fields / invalid email / invalid date
      401:
        description: Invalid Turnstile token
    """
    data = request.get_json()
    required = ['eventName', 'datePicker', 'address', 'latitude', 'longitude']
    missing = _missing_fields(data, required)
    if missing:
        return jsonify({'error': f'Missing fields: {", ".join(missing)}'}), 400

    email = data.get('email')
    if email and not _validate_email(email):
        return jsonify({'error': 'Invalid email'}), 400

    date_picker = data.get('datePicker')
    if not _validate_date(date_picker):
        return jsonify({'error': 'Invalid date format (YYYY-MM-DD)'}), 400

    first_name = data.get('firstName')
    last_name = data.get('lastName')
    event_name = data.get('eventName')
    address = data.get('address')
    comments = data.get('comments')
    organizer_notify = bool(data.get('organizerNotify', True))
    latitude = _validate_coord(data.get('latitude'), -90, 90)
    longitude = _validate_coord(data.get('longitude'), -180, 180)
    if latitude is None or longitude is None:
        return jsonify({'error': 'Invalid latitude or longitude'}), 400
    turnstile_token = data.get('turnstileToken')

    if not verify_turnstile(turnstile_token):
        return jsonify({'error': 'Invalid or missing Turnstile token'}), 401

    read_token = str(uuid.uuid4())
    edit_token = str(uuid.uuid4())

    event = Event(
        firstName=first_name,
        lastName=last_name,
        email=email,
        eventName=event_name,
        datePicker=date_picker,
        address=address,
        latitude=latitude,
        longitude=longitude,
        readToken=read_token,
        editToken=edit_token,
        comments=comments,
        organizerNotify=organizer_notify,
    )
    db.session.add(event)
    db.session.commit()

    # Build the links server-side from FRONTEND_BASE_URL (never from the client).
    read_url = _frontend_url('/event', read_token)
    write_url = _frontend_url('/edit', edit_token)

    # Send confirmation email (only if an email was provided)
    lang = normalize_lang(data.get('language'))
    if email:
        creation_strings = strings(lang, 'event_creation')
        html = render_template('event_creation.html',
            t=creation_strings,
            lang=lang,
            # The intro is rendered with |safe (it embeds bold markup around
            # the event name), so the interpolated value is escaped here.
            intro=creation_strings['intro'].format(eventName=escape(event_name)),
            eventName=event_name,
            eventAddress=address,
            eventDate=format_date(lang, date_picker),
            eventComments=comments,
            publicUrl=read_url,
            privateUrl=write_url,
        )
        send_email_async(email, subject(lang, 'eventCreated').format(event_name=event_name), html)

    return jsonify({'readUrl': read_url, 'writeUrl': write_url}), 201


@api_bp.route('/api/getEvent', methods=['GET'])
def get_event():
    """Get event by token

    Returns event data. Use isEdit=true for edit access. Tokens are stripped from response.
    When isEdit=true, response includes an additional "editableFields" array listing modifiable fields
    and a "readUrl" field with the URL of the event's read page (origin + /event?token=<read_token>).

    ---
    tags:
      - Events
    parameters:
      - in: query
        name: token
        required: true
        type: string
        description: Read or edit token
      - in: query
        name: isEdit
        required: false
        type: boolean
        default: false
        description: Request edit access
    responses:
      200:
        description: Event found
        schema:
          type: object
          properties:
            event:
              type: object
              properties:
                id:
                  type: integer
                firstName:
                  type: string
                lastName:
                  type: string
                email:
                  type: string
                eventName:
                  type: string
                datePicker:
                  type: string
                address:
                  type: string
                latitude:
                  type: number
                longitude:
                  type: number
                comments:
                  type: string
                editableFields:
                  type: array
                  items:
                    type: string
                  description: Present only when isEdit=true
                readUrl:
                  type: string
                  description: Present only when isEdit=true
      400:
        description: Token missing
      404:
        description: Event not found
    """
    token = request.args.get('token')
    is_edit = request.args.get('isEdit', 'false').lower() == 'true'

    if not token:
        return jsonify({'error': 'Token is required'}), 400

    token_type = 'editToken' if is_edit else 'readToken'
    event = _active_event_by_token(token, token_type)

    if not event:
        return jsonify({'error': 'Event not found'}), 404

    # Don't expose tokens to the client
    data = event.to_dict()
    data.pop('readToken', None)
    data.pop('editToken', None)
    if is_edit:
        data['editableFields'] = ['firstName', 'lastName', 'email', 'eventName', 'datePicker', 'address', 'latitude', 'longitude', 'comments']
        data['readUrl'] = _frontend_url('/event', event.readToken)
    return jsonify({'event': data})


@api_bp.route('/api/editEvent', methods=['POST'])
def edit_event():
    """Update event fields

    Requires valid edit token. Blocked fields (id, readToken, editToken) cannot be modified.

    ---
    tags:
      - Events
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - editToken
          properties:
            editToken:
              type: string
            firstName:
              type: string
            lastName:
              type: string
            email:
              type: string
            eventName:
              type: string
            datePicker:
              type: string
            address:
              type: string
            latitude:
              type: number
            longitude:
              type: number
            comments:
              type: string
            language:
              type: string
              description: Locale of the organizer; sending it triggers the change-recap email to the organizer
    responses:
      200:
        description: Event updated
      400:
        description: Edit token missing / no fields to update / invalid field values
      404:
        description: Event not found
    """
    data = request.get_json()
    edit_token = data.get('editToken')

    if not edit_token:
        return jsonify({'error': 'Edit token is required'}), 400

    event = _active_event_by_token(edit_token, 'editToken')
    if not event:
        return jsonify({'error': 'Event not found'}), 404

    updates, errors = _validate_event_updates(data)
    if not updates:
        return jsonify({'error': 'No fields to update'}), 400
    if errors:
        return jsonify({'error': f'Invalid fields: {", ".join(sorted(errors))}'}), 400

    # The organizer asked to receive a recap of the changes (language is the
    # locale chosen in the edit form); capture the previous values and the
    # request language before the update is applied.
    send_recap = data.get('language') is not None
    event_before = event
    if send_recap:
        event_before = Event(**{
            column.name: getattr(event, column.name)
            for column in Event.__table__.columns
        })

    for key, value in updates.items():
        setattr(event, key, value)

    db.session.commit()

    if send_recap and event.email:
        lang = normalize_lang(data.get('language'))
        update_strings = strings(lang, 'event_update')
        change_rows = _build_event_change_rows(event_before, updates, lang, update_strings)
        if change_rows:
            public_url = _frontend_url('/event', event.readToken)
            private_url = _frontend_url('/edit', event.editToken)
            html = render_template('event_update.html',
                t=update_strings,
                lang=lang,
                # The intro is rendered with |safe (it embeds bold markup),
                # so the interpolated value is escaped here.
                intro=update_strings['intro'].format(eventName=escape(event.eventName)),
                changeRows=change_rows,
                publicUrl=public_url,
                privateUrl=private_url,
            )
            send_email_async(event.email, subject(lang, 'eventUpdated').format(event_name=event.eventName), html)

    data = event.to_dict()
    data.pop('readToken', None)
    data.pop('editToken', None)
    return jsonify({'event': data})


@api_bp.route('/api/deleteEvent', methods=['POST'])
def delete_event():
    """Delete an event

    Requires valid edit token. Soft delete: the event is kept in the database
    with active=0, and every endpoint then treats it exactly like a
    nonexistent event (404).

    ---
    tags:
      - Events
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - editToken
          properties:
            editToken:
              type: string
    responses:
      200:
        description: Event deleted
      400:
        description: Edit token missing
      404:
        description: Event not found
    """
    data = request.get_json(silent=True) or {}
    edit_token = data.get('editToken')

    if not edit_token:
        return jsonify({'error': 'Edit token is required'}), 400

    event = _active_event_by_token(edit_token, 'editToken')
    if not event:
        return jsonify({'error': 'Event not found'}), 404

    event.active = False
    db.session.commit()
    return jsonify({'message': 'Event deleted'})


@api_bp.route('/api/registerParticipant', methods=['POST'])
@limiter.limit("10 per 10 minutes")
def register_participant():
    """Register a participant for an event

    Requires valid event read token. Notifies all existing participants on success.

    ---
    tags:
      - Participants
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - firstName
            - lastName
            - email
            - mode
            - showEmail
            - token
            - latitude
            - longitude
            - notifyMe
          properties:
            firstName:
              type: string
            lastName:
              type: string
            email:
              type: string
              format: email
            mode:
              type: string
              enum: [driver, passenger, both]
              description: Role of the participant (driver, passenger, or either)
            showEmail:
              type: boolean
            token:
              type: string
              description: Event read token
            latitude:
              type: number
            longitude:
              type: number
            address:
              type: string
              description: Display address resolved by the frontend (geocoding stays in the browser). Stored and returned as-is.
            comments:
              type: string
            phoneNumber:
              type: string
            notifyMe:
              type: boolean
            turnstileToken:
              type: string
              description: Cloudflare Turnstile response token
    responses:
      200:
        description: Participant registered
      400:
        description: Missing fields / invalid email / invalid coordinates / invalid phone number
      401:
        description: Invalid Turnstile token
      404:
        description: Event not found
      409:
        description: Already registered for this event / event is full
    """
    data = request.get_json()
    required = ['firstName', 'lastName', 'email', 'mode', 'showEmail', 'token', 'latitude', 'longitude', 'notifyMe']
    missing = _missing_fields(data, required)
    if missing:
        return jsonify({'error': f'Missing fields: {", ".join(missing)}'}), 400

    email = data.get('email')
    if not _validate_email(email):
        return jsonify({'error': 'Invalid email'}), 400

    registration_date = datetime.now().strftime('%Y-%m-%d')

    first_name = data.get('firstName')
    last_name = data.get('lastName')
    mode = data.get('mode')
    if mode not in VALID_MODES:
        return jsonify({'error': "Invalid mode. Must be 'driver', 'passenger' or 'both'"}), 400

    show_email = data.get('showEmail')
    token = data.get('token')
    latitude = _validate_coord(data.get('latitude'), -90, 90)
    longitude = _validate_coord(data.get('longitude'), -180, 180)
    if latitude is None or longitude is None:
        return jsonify({'error': 'Invalid latitude or longitude'}), 400
    address = data.get('address') or ''
    comments = data.get('comments')
    phone_number = data.get('phoneNumber', '')
    if not _validate_string(phone_number, 20):
        return jsonify({'error': 'Invalid phone number'}), 400
    notify_me = data.get('notifyMe')

    if not verify_turnstile(data.get('turnstileToken')):
        return jsonify({'error': 'Invalid or missing Turnstile token'}), 401

    event = _active_event_by_token(token, 'readToken')
    if not event:
        return jsonify({'error': 'Event not found'}), 404

    # The same person (same email) can only register once per event.
    if Participant.query.filter_by(eventId=event.id, email=email).first():
        return jsonify({'error': 'Already registered'}), 409

    if Config.MAX_PARTICIPANTS_PER_EVENT is not None:
        count = Participant.query.filter_by(eventId=event.id).count()
        if count >= Config.MAX_PARTICIPANTS_PER_EVENT:
            return jsonify({'error': 'Event is full'}), 409

    contact_token = str(uuid.uuid4())
    edit_token = str(uuid.uuid4())
    participant = Participant(
        firstName=first_name,
        lastName=last_name,
        email=email,
        registrationDate=registration_date,
        mode=mode,
        showEmail=show_email,
        eventId=event.id,
        latitude=latitude,
        longitude=longitude,
        address=address,
        comments=comments,
        phoneNumber=phone_number,
        notifyMe=notify_me,
        contactToken=contact_token,
        editToken=edit_token,
    )
    db.session.add(participant)
    db.session.commit()

    # Notify all (uses the language chosen by the person who just registered)
    lang = normalize_lang(data.get('language'))
    mode_label = get_locale(lang)['mode'][mode]
    # The stored address is short ("number street, city"); the subject line
    # only needs the city, taken as the segment after the last comma.
    city = address.rsplit(',', 1)[-1].strip() if ',' in address else ''
    participant_label = f'{first_name} {last_name}'.strip()
    # Build the link server-side from FRONTEND_BASE_URL (never from the client);
    # it is pasted into the notification email sent to every participant.
    url = _frontend_url('/event', token)
    notify_strings = strings(lang, 'new_participant')

    # The organizer is only included in registration notifications when they
    # opted in via the "organizerNotify" checkbox at event creation.
    notify_all(
        event.id,
        event.email if event.organizerNotify else None,
        (subject(lang, 'newParticipant') if city else subject(lang, 'newParticipantNoCity')).format(
            participant=participant_label, city=city, event_name=event.eventName),
        {
            't': notify_strings,
            'lang': lang,
            # The intro is rendered with |safe (it embeds a bold name), so every
            # interpolated value is escaped here.
            'intro': notify_strings['intro'].format(
                name=f'{escape(first_name)} {escape(last_name)}',
                eventName=escape(event.eventName)),
            'mode': mode_label,
            'email': email if show_email else notify_strings['hiddenEmail'],
            'address': address,
            'comments': comments,
            'phoneNumber': phone_number,
            'url': url,
        },
        'new_participant.html',
        exclude_id=participant.id
    )

    # Send confirmation email to the new participant
    registered_strings = strings(lang, 'participant_registered')
    edit_url = _frontend_url('/edit-participant', edit_token)
    event_date = format_date(lang, event.datePicker)
    html = render_template('participant_registered.html',
        t=registered_strings,
        lang=lang,
        greeting=registered_strings['greeting'],
        # Rendered escaped by the template; the greeting line is bold.
        fullName=f'{first_name} {last_name}'.strip(),
        firstName=first_name,
        lastName=last_name,
        # The intro is rendered with |safe (it embeds bold markup around the
        # date), so every interpolated value is escaped here.
        intro=registered_strings['intro'].format(
            eventName=escape(event.eventName), date=escape(event_date)),
        participantAddress=address,
        role=mode_label,
        phoneNumber=phone_number,
        comments=comments,
        url=url,
        editUrl=edit_url,
    )
    send_email_async(
        email,
        subject(lang, 'registrationConfirmed').format(event_name=event.eventName),
        html)

    return jsonify({'message': 'Participant registered successfully'}), 200


@api_bp.route('/api/editParticipant', methods=['POST'])
def edit_participant():
    """Update participant fields

    Two authorization paths:
    - editToken: the participant edit token generated during registration
      (the participant edits their own registration).
    - editToken + participantId: the event edit token (the event organizer
      edits any participant of that event).

    ---
    tags:
      - Participants
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - editToken
          properties:
            editToken:
              type: string
              description: Participant edit token, or event edit token when participantId is given
            participantId:
              type: integer
              description: Id of the participant to update; requires the event edit token
            firstName:
              type: string
            lastName:
              type: string
            email:
              type: string
              format: email
            mode:
              type: string
              enum: [driver, passenger, both]
            showEmail:
              type: boolean
            latitude:
              type: number
            longitude:
              type: number
            address:
              type: string
              description: Display address resolved by the frontend (geocoding stays in the browser). Stored and returned as-is.
            comments:
              type: string
            phoneNumber:
              type: string
            notifyMe:
              type: boolean
            language:
              type: string
              description: Locale of the participant; sending it triggers the change-recap email to the participant
    responses:
      200:
        description: Participant updated
      400:
        description: Edit token missing / invalid participantId / no fields to update / invalid field values
      404:
        description: Participant or event not found
    """
    data = request.get_json(silent=True) or {}
    participant, error = _participant_from_request(data)
    if error:
        return error

    updates, errors = _validate_participant_updates(data)
    if not updates:
        return jsonify({'error': 'No fields to update'}), 400
    if errors:
        return jsonify({'error': f'Invalid fields: {", ".join(sorted(errors))}'}), 400

    # The participant asked to receive a recap of the changes (language is
    # the locale chosen in the edit form); capture the old values before the
    # update is applied.
    send_recap = data.get('language') is not None
    before = {field: getattr(participant, field) for field in (
        'firstName', 'lastName', 'mode', 'address', 'phoneNumber', 'comments')}

    for key, value in updates.items():
        setattr(participant, key, value)

    db.session.commit()

    if send_recap:
        event = participant.event
        lang = normalize_lang(data.get('language'))
        update_strings = strings(lang, 'participant_update')
        change_rows = _build_participant_change_rows(before, updates, lang, update_strings)
        if event and change_rows:
            public_url = _frontend_url('/event', event.readToken)
            edit_url = _frontend_url('/edit-participant', participant.editToken)
            html = render_template('participant_update.html',
                t=update_strings,
                lang=lang,
                # The intro is rendered with |safe (it embeds bold markup),
                # so the interpolated value is escaped here.
                intro=update_strings['intro'].format(eventName=escape(event.eventName)),
                changeRows=change_rows,
                url=public_url,
                editUrl=edit_url,
            )
            send_email_async(participant.email, subject(lang, 'registrationUpdated').format(event_name=event.eventName), html)

    data_out = participant.to_dict()
    data_out.pop('editToken', None)
    data_out.pop('contactToken', None)
    return jsonify({'participant': data_out})


@api_bp.route('/api/deleteParticipant', methods=['POST'])
def delete_participant():
    """Delete a participant registration

    Two authorization paths:
    - editToken: the participant edit token generated during registration
      (the participant deletes their own registration).
    - editToken + participantId: the event edit token (the event organizer
      deletes any participant of that event).

    ---
    tags:
      - Participants
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - editToken
          properties:
            editToken:
              type: string
              description: Participant edit token, or event edit token when participantId is given
            participantId:
              type: integer
              description: Id of the participant to delete; requires the event edit token
    responses:
      200:
        description: Participant deleted
      400:
        description: Edit token missing / invalid participantId
      404:
        description: Participant or event not found
    """
    data = request.get_json(silent=True) or {}
    participant, error = _participant_from_request(data)
    if error:
        return error

    db.session.delete(participant)
    db.session.commit()
    return jsonify({'message': 'Participant deleted'})


@api_bp.route('/api/getParticipant', methods=['GET'])
def get_participant():
    """Get participant by edit token

    Returns participant data with tokens stripped.

    ---
    tags:
      - Participants
    parameters:
      - in: query
        name: token
        required: true
        type: string
        description: Participant edit token
    responses:
      200:
        description: Participant found
        schema:
          type: object
          properties:
            participant:
              type: object
            eventReadToken:
              type: string
              description: Public read token of the event the participant belongs to
      400:
        description: Token missing
      404:
        description: Participant not found
    """
    token = request.args.get('token')

    if not token:
        return jsonify({'error': 'Token is required'}), 400

    participant = Participant.query.filter_by(editToken=token).first()
    if not participant or participant.get_event() is None:
        return jsonify({'error': 'Participant not found'}), 404

    data = participant.to_dict(force_show_email=True)
    data.pop('editToken', None)
    data.pop('contactToken', None)
    return jsonify({'participant': data, 'eventReadToken': participant.get_event().readToken})


@api_bp.route('/api/getParticipants', methods=['GET'])
def get_participants():
    """List participants for an event

    Returns all participants registered for the event identified by the read token.

    ---
    tags:
      - Participants
    parameters:
      - in: query
        name: token
        required: true
        type: string
        description: Event read or edit token
    responses:
      200:
        description: List of participants
        schema:
          type: array
          items:
            type: object
            properties:
              id:
                type: integer
              firstName:
                type: string
              lastName:
                type: string
              email:
                type: string
              showEmail:
                type: boolean
              registrationDate:
                type: string
              mode:
                type: string
              latitude:
                type: number
              longitude:
                type: number
              address:
                type: string
              eventId:
                type: integer
              comments:
                type: string
              phoneNumber:
                type: string
              notifyMe:
                type: boolean
              contactToken:
                type: string
      404:
        description: Event not found
    """
    token = request.args.get('token')

    event = Event.query.filter(
        ((Event.readToken == token) | (Event.editToken == token))
        & (Event.active == True)
    ).first()
    if not event:
        return jsonify({'error': 'Event not found or invalid token'}), 404

    participants = Participant.query.filter_by(eventId=event.id).all()
    return jsonify([{'id': p.id, **p.to_dict()} for p in participants])


@api_bp.route('/api/contactParticipant', methods=['POST'])
@limiter.limit("15 per 10 minutes")
def contact_participant():
    """Contact a participant

    Sends a message to the participant via email. Requires Cloudflare Turnstile verification.

    ---
    tags:
      - Contact
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - contactToken
            - turnstileToken
            - senderEmail
            - message
          properties:
            contactToken:
              type: string
            turnstileToken:
              type: string
              description: Cloudflare Turnstile response token
            senderEmail:
              type: string
              format: email
            message:
              type: string
    responses:
      200:
        description: Message sent
        schema:
          type: object
          properties:
            success:
              type: boolean
      400:
        description: Missing fields / invalid email
      401:
        description: Invalid Turnstile token
      404:
        description: Participant or event not found
    """
    data = request.get_json()
    required = ['contactToken', 'senderEmail', 'message']
    missing = _missing_fields(data, required)
    if missing:
        return jsonify({'error': f'Missing fields: {", ".join(missing)}'}), 400

    sender_email = data.get('senderEmail')
    if not _validate_email(sender_email):
        return jsonify({'error': 'Invalid email'}), 400

    contact_token = data.get('contactToken')
    turnstile_token = data.get('turnstileToken')

    if not verify_turnstile(turnstile_token):
        return jsonify({'error': 'Invalid or missing Turnstile token'}), 401

    participant = Participant.query.filter_by(contactToken=contact_token).first()
    if not participant:
        return jsonify({'error': 'Participant not found'}), 404

    message = data.get('message')
    if (event := participant.get_event()) is None:
        return jsonify({'error': f"Event for Participant {participant.firstName} {participant.lastName} Not found"}), 404
    event_name = event.eventName
    lang = normalize_lang(data.get('language'))
    contact_strings = strings(lang, 'contact')
    event_url = _frontend_url('/event', event.readToken)
    html = render_template('contact.html',
        t=contact_strings,
        lang=lang,
        # The intro is rendered with |safe (it embeds bold markup around the
        # event name), so the interpolated value is escaped here.
        intro=contact_strings['intro'].format(eventName=escape(event_name)),
        senderEmail=sender_email,
        message=message,
        url=event_url,
    )
    send_email_async(participant.email, subject(lang, 'newMessage').format(event_name=event_name), html)

    return jsonify({'success': True})


