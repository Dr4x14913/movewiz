<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { api } from '../api'
import Card from '../components/Card.vue'
import PopUp from '../components/PopUp.vue'
import FormLayout from '../components/FormLayout.vue'
import EventForm, { type EventFormValues } from '../components/EventForm.vue'
import EventSummary from '../components/EventSummary.vue'
import ParticipantTable from '../components/ParticipantTable.vue'
import { useI18n } from 'vue-i18n'
import { router } from '../router'

enum FormResponse {
  Error,
  Success,
  None,
}

const { t, locale } = useI18n()

const props = defineProps<{
  token?: string
}>()

const isLoading = ref(true)
const isErrored = ref(false)
const form_resp = ref(FormResponse.None)
const form_resp_msg = ref('')
const successEmailSent = ref(false)
const isSubmitting = ref(false)
const showConfirm = ref(false)
const summary = ref<EventFormValues | null>(null)
const showDeleteConfirm = ref(false)
const isDeleting = ref(false)
const deleted = ref(false)

const eventFormRef = ref<InstanceType<typeof EventForm> | null>(null)
const readUrl = ref('')

interface AdminParticipant {
  id?: number
  firstName: string
  lastName: string
  mode: string
  phoneNumber?: string
  email?: string
  showEmail?: boolean
  address?: string
  comments?: string
  notifyMe?: boolean
  latitude?: number
  longitude?: number
  registrationDate?: string
}

const adminParticipants = ref<AdminParticipant[]>([])
const adminDeleteTarget = ref<AdminParticipant | null>(null)
const adminSaving = ref(false)
const adminPopup = ref<{ type: 'success' | 'error'; msg: string } | null>(null)

const initialValues = ref<EventFormValues | undefined>(undefined)

let loadSeq = 0

onMounted(async () => {
  if (!props.token) {
    isErrored.value = true
    isLoading.value = false
    return
  }
  await fetchEvent()
})

// The router reuses this component when only the token query changes, so
// navigating between two edit links must reload the event.
watch(() => props.token, (newToken, oldToken) => {
  if (!newToken || newToken === oldToken) return
  form_resp.value = FormResponse.None
  form_resp_msg.value = ''
  isErrored.value = false
  isLoading.value = true
  adminParticipants.value = []
  fetchEvent()
})

async function fetchEvent() {
  const seq = ++loadSeq
  try {
    const res = await api('/api/getEvent?token=' + props.token + '&isEdit=true')
    const data = await res.json()
    if (seq !== loadSeq) return
    if (!res.ok) {
      isErrored.value = true
      isLoading.value = false
      return
    }
    const event = data.event
    readUrl.value = event.readUrl || ''
    isLoading.value = false
    fetchAdminParticipants()
    initialValues.value = {
      eventName: event.eventName,
      date: event.datePicker,
      firstName: event.firstName,
      lastName: event.lastName,
      email: event.email ?? '',
      comments: event.comments || '',
      address: event.address,
      lat: event.latitude,
      lng: event.longitude,
      organizerNotify: event.organizerNotify ?? true,
      turnstileToken: '',
    }
  } catch (err) {
    console.error(err)
    isErrored.value = true
    isLoading.value = false
  }
}

// First step: snapshot the form and show the confirmation popup.
// The API call itself only happens on "Valider" (saveEvent).
function submitForm() {
  const values = eventFormRef.value?.getValues()
  if (!values) return
  summary.value = values
  showConfirm.value = true
}

async function saveEvent() {
  isSubmitting.value = true
  try {
    const values = eventFormRef.value?.getValues()
    if (!values) return
    const response = await api('/api/editEvent', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        editToken: props.token,
        firstName: values.firstName,
        lastName: values.lastName,
        email: values.email,
        eventName: values.eventName,
        datePicker: values.date,
        address: values.address,
        latitude: values.lat,
        longitude: values.lng,
        comments: values.comments,
        organizerNotify: values.organizerNotify,
        language: locale.value,
      }),
    })

    if (!response.ok) {
      showConfirm.value = false
      form_resp.value = FormResponse.Error
      try {
        const resp = await response.json()
        form_resp_msg.value = resp.error || t('editEvent.popup.errorDefault')
      } catch {
        form_resp_msg.value = t('editEvent.popup.errorDefault')
      }
    } else {
      showConfirm.value = false
      form_resp.value = FormResponse.Success
      form_resp_msg.value = t('editEvent.popup.successDesc')
      successEmailSent.value = !!values.email?.trim()
    }
  } finally {
    isSubmitting.value = false
  }
}

function cancelEdits() {
  // Reloading refetches the event from the API, discarding unsaved changes.
  window.location.reload()
}

function onPopupClose() {
  form_resp.value = FormResponse.None
}

// Soft delete: the backend keeps the row with active=0 and every endpoint
// then behaves as if the event never existed.
async function deleteEvent() {
  isDeleting.value = true
  try {
    const response = await api('/api/deleteEvent', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ editToken: props.token }),
    })
    if (!response.ok) {
      form_resp.value = FormResponse.Error
      try {
        const resp = await response.json()
        form_resp_msg.value = resp.error || t('editEvent.popup.deleteErrorDefault')
      } catch {
        form_resp_msg.value = t('editEvent.popup.deleteErrorDefault')
      }
      return
    }
    showDeleteConfirm.value = false
    deleted.value = true
  } finally {
    isDeleting.value = false
  }
}

function onDeletedConfirm() {
  deleted.value = false
  goHome()
}

// Organizer participant management: the event edit token authorizes edits and
// deletes on any participant of this event, keyed by participantId.
async function fetchAdminParticipants() {
  if (!props.token) return
  try {
    const res = await api('/api/getParticipants?token=' + props.token)
    const data = await res.json()
    if (res.ok && Array.isArray(data)) {
      // Newest registrations first, same convention as the event page.
      adminParticipants.value = [...data].sort((a: AdminParticipant, b: AdminParticipant) =>
        (b.registrationDate || '').localeCompare(a.registrationDate || ''))
    }
  } catch (err) {
    console.error('Failed to fetch participants:', err)
  }
}

async function confirmAdminDelete() {
  const target = adminDeleteTarget.value
  if (!target) return
  adminSaving.value = true
  try {
    const response = await api('/api/deleteParticipant', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ editToken: props.token, participantId: target.id }),
    })
    if (!response.ok) {
      adminDeleteTarget.value = null
      adminPopup.value = { type: 'error', msg: t('editEvent.popup.deleteErrorDefault') }
      return
    }
    adminDeleteTarget.value = null
    fetchAdminParticipants()
  } finally {
    adminSaving.value = false
  }
}

function goHome() {
  router.push('/')
}

function goToEvent() {
  // The edit token can't be used on the event page, so the read URL comes
  // from the API (same convention as createEvent's readUrl). If it carries a
  // token for this app, navigate in-app instead of reloading the page.
  const readToken = new URL(readUrl.value, window.location.origin).searchParams.get('token')
  if (readToken) {
    router.push({ path: '/event', query: { token: readToken } })
  } else {
    window.location.href = readUrl.value
  }
}
</script>

<template>
  <div v-if="form_resp == FormResponse.Error">
    <PopUp :title="t('editEvent.popup.errorTitle')" :message="form_resp_msg" type="error" @close="onPopupClose" />
  </div>
  <div v-if="form_resp == FormResponse.Success">
    <PopUp :title="t('editEvent.popup.successTitle')" type="success" @close="onPopupClose">
      <p class="popup__message">{{ form_resp_msg }}</p>
      <p v-if="successEmailSent" class="popup__message">{{ $t('common.checkSpamWarning') }}</p>
      <template #actions>
        <button v-if="readUrl" class="btn-primary" type="button" @click="goToEvent()">{{ $t('eventPage.access.btn') }}</button>
        <button v-else class="btn-primary" type="button" @click="goHome()">{{ $t('eventPage.goHome') }}</button>
      </template>
    </PopUp>
  </div>
  <div v-if="showConfirm">
    <PopUp :title="t('editEvent.confirm.title')" @close="showConfirm = false">
      <EventSummary v-if="summary" :values="summary" />
      <template #actions>
        <button class="btn-secondary" type="button" @click="showConfirm = false">{{ $t('editEvent.cancel') }}</button>
        <button class="btn-primary" type="button" :disabled="isSubmitting" @click="saveEvent">{{ $t('editEvent.confirm.validate') }}</button>
      </template>
    </PopUp>
  </div>
  <div v-if="showDeleteConfirm && !deleted">
    <PopUp :title="t('editEvent.confirmDelete.title')" type="error" @close="showDeleteConfirm = false">
      <p class="popup__message">{{ t('editEvent.confirmDelete.message') }}</p>
      <template #actions>
        <button class="btn-secondary" type="button" @click="showDeleteConfirm = false">{{ $t('editEvent.cancel') }}</button>
        <button class="btn-accent" type="button" :disabled="isDeleting" @click="deleteEvent()">{{ $t('editEvent.deleteButton') }}</button>
      </template>
    </PopUp>
  </div>
  <div v-if="deleted">
    <PopUp :title="t('editEvent.popup.deleteSuccessTitle')" :message="t('editEvent.popup.deleteSuccessDesc')" type="success" @close="onDeletedConfirm">
      <template #actions>
        <button class="btn-primary" type="button" @click="onDeletedConfirm()">{{ $t('eventPage.goHome') }}</button>
      </template>
    </PopUp>
  </div>
  <div v-if="adminPopup">
    <PopUp :title="adminPopup.type === 'success' ? '' : t('editEvent.popup.errorTitle')" :message="adminPopup.msg" :type="adminPopup.type" @close="adminPopup = null" />
  </div>
  <div v-if="adminDeleteTarget">
    <PopUp :title="t('editEvent.participants.confirmDeleteTitle')" type="error" @close="adminDeleteTarget = null">
      <p class="popup__message">{{ t('editEvent.participants.confirmDeleteMessage', { name: `${adminDeleteTarget.firstName} ${adminDeleteTarget.lastName}` }) }}</p>
      <template #actions>
        <button class="btn-secondary" type="button" @click="adminDeleteTarget = null">{{ $t('editEvent.cancel') }}</button>
        <button class="btn-accent" type="button" :disabled="adminSaving" @click="confirmAdminDelete()">{{ $t('editEvent.deleteButton') }}</button>
      </template>
    </PopUp>
  </div>
  <div class="page edit-event">
    <h1>{{ $t('editEvent.title') }}</h1>

    <div v-if="isLoading" class="edit-event__loading">
      <p>{{ $t('editEvent.loading') }}</p>
    </div>

    <div v-else-if="isErrored" class="edit-event__error">
      <Card :title="$t('editEvent.notFound.title')">
        <p class="text-secondary">{{ $t('editEvent.notFound.desc') }}</p>
        <button class="btn-primary edit-event__btn" @click="goHome()">{{ $t('eventPage.goHome') }}</button>
      </Card>
    </div>

    <template v-else-if="!deleted">
    <FormLayout :submitting="isSubmitting" :submit-label="t('editEvent.submit')" @submit="submitForm">
      <EventForm ref="eventFormRef" :initial="initialValues" />

      <template #actions>
        <button class="btn-primary" type="submit" :disabled="isSubmitting">{{ $t('editEvent.submit') }}</button>
        <button class="btn-accent edit-event__delete-btn" type="button" :disabled="isSubmitting" @click="showDeleteConfirm = true">
          <i class="fa-solid fa-trash-can" aria-hidden="true"></i>
          {{ $t('editEvent.delete') }}
        </button>
        <button class="btn-secondary edit-event__cancel-btn" type="button" :disabled="isSubmitting" @click="cancelEdits">
          {{ $t('editEvent.cancelEdits') }}
        </button>
        <button v-if="readUrl" class="btn-secondary" type="button" :disabled="isSubmitting" @click="goToEvent()">
          {{ $t('editEvent.goToEvent') }}
        </button>
      </template>
    </FormLayout>

    <Card v-if="!isErrored" class="edit-event__participants-card" variant="borderless" collapsible :default-expanded="false">
      <template #title>
        <span>{{ $t('editEvent.participants.titleWithCount', { count: adminParticipants.length }) }}</span>
      </template>
      <ParticipantTable
        :participants="adminParticipants"
        admin
        @remove="adminDeleteTarget = $event"
      />
    </Card>
    </template>
  </div>
</template>

<style scoped>
.edit-event h1 {
  color: var(--color-primary-green);
  margin-bottom: 0.25rem;
}

/* row/field styles live in assets/main.css (.form__row, .form__field) */

.edit-event__loading {
  text-align: center;
  padding: 2rem;
  color: var(--color-text-medium);
}

.edit-event__error {
  margin-top: 1.5rem;
}

.edit-event__btn {
  margin-top: 1rem;
}

.edit-event__participants-card {
  margin-top: 1.5rem;
}

.edit-event__delete-btn {
  border-width: 2px;
}

.edit-event__delete-btn:disabled,
.edit-event__cancel-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
</style>