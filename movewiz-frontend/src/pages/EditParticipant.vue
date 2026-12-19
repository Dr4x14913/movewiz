<script setup lang="ts">
import { ref, onMounted, nextTick, watch } from 'vue'
import { api } from '../api'
import Card from '../components/Card.vue'
import LocationPicker from '../components/LocationPicker.vue'
import PopUp from '../components/PopUp.vue'
import FormLayout from '../components/FormLayout.vue'
import { useI18n } from 'vue-i18n'
import { router } from '../router'
import { sanitizePhone } from '../phone'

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
const isSubmitting = ref(false)
const showConfirm = ref(false)
const showDeleteConfirm = ref(false)
const isDeleting = ref(false)
const deleted = ref(false)

const picker = ref<{
  getLocation: () => { address: string; lat: number; lng: number }
  setAddress: (address: string, lat: number, lng: number) => void
} | null>(null)
const firstName = ref('')
const lastName = ref('')
const email = ref('')
const mode = ref('passenger')
const phoneNumber = ref('')
const comments = ref('')
const lat = ref(0)
const long_ = ref(0)
const address = ref('')
const notifyMe = ref(false)
const hideEmail = ref(false)
const eventToken = ref('')

let loadSeq = 0

onMounted(async () => {
  if (!props.token) {
    isErrored.value = true
    isLoading.value = false
    return
  }
  await fetchParticipant()
})

// The router reuses this component when only the token query changes, so
// navigating between two edit links must reload the participant.
watch(() => props.token, (newToken, oldToken) => {
  if (!newToken || newToken === oldToken) return
  isErrored.value = false
  isLoading.value = true
  fetchParticipant()
})

async function fetchParticipant() {
  const seq = ++loadSeq
  try {
    const res = await api('/api/getParticipant?token=' + props.token)
    const data = await res.json()
    if (seq !== loadSeq) return
    if (!res.ok) {
      isErrored.value = true
      isLoading.value = false
      return
    }
    const participant = data.participant
    firstName.value = participant.firstName
    lastName.value = participant.lastName
    email.value = participant.email
    mode.value = participant.mode || 'passenger'
    phoneNumber.value = sanitizePhone(participant.phoneNumber || '')
    comments.value = participant.comments || ''
    lat.value = participant.latitude || 0
    long_.value = participant.longitude || 0
    notifyMe.value = participant.notifyMe || false
    hideEmail.value = !participant.showEmail
    eventToken.value = data.eventReadToken || ''
    isLoading.value = false
    await nextTick()
    if (participant.latitude && participant.longitude) {
      // Prefill from the address stored by the frontend at registration /
      // previous edit time — no geocoding on the read path.
      address.value = participant.address || ''
      picker.value?.setAddress(participant.address || '', participant.latitude, participant.longitude)
    }
  } catch (err) {
    console.error(err)
    isErrored.value = true
    isLoading.value = false
  }
}

function onLocationSelected(data: { address: string; lat: number; lng: number }) {
  lat.value = data.lat
  long_.value = data.lng
  address.value = data.address
}

// Keep only valid phone number characters (also covers pasted text)
function onPhoneInput(event: Event) {
  const input = event.target as HTMLInputElement
  const cleaned = sanitizePhone(input.value)
  if (cleaned !== input.value) {
    input.value = cleaned
  }
  phoneNumber.value = cleaned
}

// First step: show the confirmation popup. The API call itself only
// happens on "Valider" (saveParticipant).
function submitForm() {
  showConfirm.value = true
}

function currentAddress(): string {
  const pickerLocation = picker.value?.getLocation()
  return pickerLocation ? pickerLocation.address : address.value
}

function modeLabel(mode: string): string {
  if (mode === 'driver') return t('registerParticipant.details.driver')
  if (mode === 'both') return t('registerParticipant.details.both')
  return t('registerParticipant.details.passenger')
}

async function saveParticipant() {
  isSubmitting.value = true
  try {
    // The address sent to the backend is the text currently in the address
    // field (the user may have edited it after the reverse geocode).
    const effectiveAddress = currentAddress()
    const response = await api('/api/editParticipant', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        editToken: props.token,
        firstName: firstName.value,
        lastName: lastName.value,
        mode: mode.value,
        phoneNumber: phoneNumber.value,
        comments: comments.value,
        latitude: lat.value,
        longitude: long_.value,
        address: effectiveAddress,
        notifyMe: notifyMe.value,
        showEmail: !hideEmail.value,
        language: locale.value,
      }),
    })

    if (!response.ok) {
      showConfirm.value = false
      form_resp.value = FormResponse.Error
      try {
        const resp = await response.json()
        form_resp_msg.value = resp.error || t('editParticipant.popup.errorDefault')
      } catch {
        form_resp_msg.value = t('editParticipant.popup.errorDefault')
      }
    } else {
      showConfirm.value = false
      form_resp.value = FormResponse.Success
      form_resp_msg.value = t('editParticipant.popup.successDesc')
    }
  } finally {
    isSubmitting.value = false
  }
}

function onPopupClose() {
  form_resp.value = FormResponse.None
}

function cancelEdits() {
  // Reloading refetches the participant from the API, discarding unsaved changes.
  window.location.reload()
}

async function deleteRegistration() {
  isDeleting.value = true
  try {
    const response = await api('/api/deleteParticipant', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ editToken: props.token }),
    })
    if (!response.ok) {
      showDeleteConfirm.value = false
      form_resp.value = FormResponse.Error
      try {
        const resp = await response.json()
        form_resp_msg.value = resp.error || t('editParticipant.popup.deleteErrorDefault')
      } catch {
        form_resp_msg.value = t('editParticipant.popup.deleteErrorDefault')
      }
      return
    }
    showDeleteConfirm.value = false
    deleted.value = true
  } finally {
    isDeleting.value = false
  }
}

function goHome() {
  router.push('/')
}

function goToEvent() {
  router.push({ path: '/event', query: { token: eventToken.value } })
}
</script>

<template>
  <div v-if="showConfirm">
    <PopUp :title="t('editParticipant.confirm.title')" @close="showConfirm = false">
      <div class="edit-participant-summary">
        <div class="edit-participant-summary__item">
          <span class="edit-participant-summary__label">{{ $t('eventPage.fields.contact') }}</span>
          <span>{{ firstName }} {{ lastName }}</span>
        </div>
        <div class="edit-participant-summary__item">
          <span class="edit-participant-summary__label">{{ $t('eventPage.fields.email') }}</span>
          <span>{{ email }}</span>
        </div>
        <div class="edit-participant-summary__item">
          <span class="edit-participant-summary__label">{{ $t('registerParticipant.details.mode') }}</span>
          <span>{{ modeLabel(mode) }}</span>
        </div>
        <div class="edit-participant-summary__item">
          <span class="edit-participant-summary__label">{{ $t('common.address.label') }}</span>
          <span>{{ currentAddress() }}</span>
        </div>
        <div v-if="phoneNumber" class="edit-participant-summary__item">
          <span class="edit-participant-summary__label">{{ $t('registerParticipant.details.phoneNumber') }}</span>
          <span>{{ phoneNumber }}</span>
        </div>
        <div v-if="comments" class="edit-participant-summary__item">
          <span class="edit-participant-summary__label">{{ $t('registerParticipant.details.comments') }}</span>
          <span>{{ comments }}</span>
        </div>
        <div v-if="notifyMe" class="edit-participant-summary__item">
          <span>{{ $t('registerParticipant.details.notifyMe') }}</span>
        </div>
        <div v-if="hideEmail" class="edit-participant-summary__item">
          <span>{{ $t('registerParticipant.details.hideEmail') }}</span>
        </div>
      </div>
      <template #actions>
        <button class="btn-secondary" type="button" @click="showConfirm = false">{{ $t('editParticipant.confirm.cancel') }}</button>
        <button class="btn-primary" type="button" :disabled="isSubmitting" @click="saveParticipant">{{ $t('editParticipant.confirm.validate') }}</button>
      </template>
    </PopUp>
  </div>
  <div v-if="deleted">
    <PopUp :title="t('editParticipant.popup.deleteSuccessTitle')" :message="t('editParticipant.popup.deleteSuccessDesc')" type="success" @close="goHome">
      <template #actions>
        <button class="btn-primary" type="button" @click="goHome()">{{ $t('eventPage.goHome') }}</button>
      </template>
    </PopUp>
  </div>
  <div v-if="showDeleteConfirm && !deleted">
    <PopUp :title="t('editParticipant.confirmDelete.title')" type="error" @close="showDeleteConfirm = false">
      <p class="popup__message">{{ t('editParticipant.confirmDelete.message') }}</p>
      <template #actions>
        <button class="btn-secondary" type="button" @click="showDeleteConfirm = false">{{ $t('editParticipant.cancel') }}</button>
        <button class="btn-accent" type="button" :disabled="isDeleting" @click="deleteRegistration()">{{ $t('editParticipant.deleteButton') }}</button>
      </template>
    </PopUp>
  </div>
  <div v-if="form_resp == FormResponse.Error">
    <PopUp :title="t('editParticipant.popup.errorTitle')" :message="form_resp_msg" type="error" @close="onPopupClose" />
  </div>
  <div v-if="form_resp == FormResponse.Success">
    <PopUp :title="t('editParticipant.popup.successTitle')" :message="form_resp_msg" type="success" @close="onPopupClose">
      <template #actions>
        <button v-if="eventToken" class="btn-secondary" type="button" @click="goToEvent()">{{ $t('eventPage.goToEvent') }}</button>
        <button class="btn-primary" type="button" @click="goHome()">{{ $t('eventPage.goHome') }}</button>
      </template>
    </PopUp>
  </div>
  <div class="page edit-participant">
    <h1>{{ $t('editParticipant.title') }}</h1>

    <div v-if="isLoading" class="edit-participant__loading">
      <p>{{ $t('editParticipant.loading') }}</p>
    </div>

    <div v-else-if="isErrored" class="edit-participant__error">
      <Card :title="$t('editParticipant.notFound.title')">
        <p class="text-secondary">{{ $t('editParticipant.notFound.desc') }}</p>
        <button class="btn-primary edit-participant__btn" @click="goHome()">{{ $t('eventPage.goHome') }}</button>
      </Card>
    </div>

    <template v-else>
      <FormLayout :submitting="isSubmitting" @submit="submitForm">
        <Card variant="borderless">
          <div class="form__row">
            <div class="form__field">
              <label for="edit-first-name">{{ $t('registerParticipant.contact.firstName') }}</label>
              <input id="edit-first-name" type="text" v-model="firstName" required />
            </div>

            <div class="form__field">
              <label for="edit-last-name">{{ $t('registerParticipant.contact.lastName') }}</label>
              <input id="edit-last-name" type="text" v-model="lastName" required />
            </div>

            <div class="form__field">
              <label for="edit-email">{{ $t('registerParticipant.contact.email') }}</label>
              <input id="edit-email" type="email" v-model="email" disabled />
            </div>

            <div class="form__checkboxes">
              <label class="form__checkbox">
                <input type="checkbox" v-model="hideEmail" />
                {{ $t('registerParticipant.details.hideEmail') }}
              </label>

              <label class="form__checkbox">
                <input type="checkbox" v-model="notifyMe" />
                {{ $t('registerParticipant.details.notifyMe') }}
              </label>
            </div>

            <div class="form__field">
              <label for="edit-phone">{{ $t('registerParticipant.details.phoneNumber') }}</label>
              <input id="edit-phone" type="tel" v-model="phoneNumber" @input="onPhoneInput"/>
            </div>

            <div class="form__field form__field--tall">
              <label for="edit-comments">{{ $t('registerParticipant.details.comments') }}</label>
              <textarea id="edit-comments" v-model="comments" rows="4" :placeholder="$t('registerParticipant.details.commentsPlaceholder')"></textarea>
            </div>

            <div class="form__field">
              <label for="edit-mode">{{ $t('registerParticipant.details.mode') }}</label>
              <select id="edit-mode" v-model="mode" required>
                <option value="passenger">{{ $t('registerParticipant.details.passenger') }}</option>
                <option value="driver">{{ $t('registerParticipant.details.driver') }}</option>
                <option value="both">{{ $t('registerParticipant.details.both') }}</option>
              </select>
            </div>
          </div>
        </Card>

        <Card variant="borderless">
          <LocationPicker
            ref="picker"
            :label="t('registerParticipant.details.location')"
            :placeholder="t('common.address.placeholder')"
            :mainMarkerLabel="t('registerParticipant.markerLabel')"
            required
            :height="'350px'"
            @location-selected="onLocationSelected"
          />
        </Card>

        <template #actions>
          <button class="btn-primary" type="submit" :disabled="isSubmitting">{{ $t('editParticipant.submit') }}</button>
          <button class="btn-accent edit-participant__delete-btn" type="button" :disabled="isSubmitting" @click="showDeleteConfirm = true">
            <i class="fa-solid fa-trash-can" aria-hidden="true"></i>
            {{ $t('editParticipant.delete') }}
          </button>
          <button class="btn-secondary edit-participant__cancel-btn" type="button" :disabled="isSubmitting" @click="cancelEdits">
            {{ $t('editParticipant.cancelEdits') }}
          </button>
          <button v-if="eventToken" class="btn-secondary" type="button" :disabled="isSubmitting" @click="goToEvent()">
            {{ $t('editParticipant.goToEvent') }}
          </button>
        </template>
      </FormLayout>
    </template>
  </div>
</template>

<style scoped>
/* row/field/checkbox styles live in assets/main.css (.form__row, .form__field,
   .form__checkboxes, .form__checkbox) */

/* The comments cell spans two grid rows so the tall textarea fits beside the phone */
.form__field--tall {
  grid-row: span 2;
  /* Mode is the row's last child here (no Turnstile), so it has no bottom
     margin: drop ours too so both bottoms stay aligned */
  margin-bottom: 0;
}

.form__field--tall textarea {
  flex: 1;
}

.edit-participant h1 {
  color: var(--color-primary-green);
  margin-bottom: 0.25rem;
}

.edit-participant__loading {
  text-align: center;
  padding: 2rem;
  color: var(--color-text-medium);
}

.edit-participant__error {
  margin-top: 1.5rem;
}

.edit-participant__btn {
  margin-top: 1rem;
}

.edit-participant__delete-btn {
  border-width: 2px;
}

.edit-participant__delete-btn:disabled,
.edit-participant__cancel-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.edit-participant-summary {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  text-align: left;
}

.edit-participant-summary__item {
  display: flex;
  flex-direction: column;
  gap: 0.125rem;
}

.edit-participant-summary__label {
  font-family: var(--font-heading);
  font-size: 0.7rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--color-text-medium);
}

.edit-participant-summary__item > span:last-child {
  color: var(--color-text-dark);
  font-size: 0.95rem;
  word-break: break-word;
}
</style>
