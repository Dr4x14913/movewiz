<script lang="ts">
export interface EventFormValues {
  eventName: string
  date: string
  firstName: string
  lastName: string
  email: string
  comments: string
  address: string
  lat: number
  lng: number
  organizerNotify: boolean
  turnstileToken: string
}
</script>

<script setup lang="ts">
import { ref, watch, nextTick } from 'vue'
import Card from './Card.vue'
import CardRow from './CardRow.vue'
import LocationPicker from './LocationPicker.vue'
import DateInput from './DateInput.vue'
import Turnstile from './Turnstile.vue'

const props = withDefaults(
  defineProps<{
    initial?: Partial<EventFormValues>
    showTurnstile?: boolean
  }>(),
  { showTurnstile: false }
)

const turnstileSiteKey: string = import.meta.env.VITE_TURNSTILE_SITE_KEY || ''
const turnstileWidget = ref<InstanceType<typeof Turnstile> | null>(null)

function todayISO(): string {
  const today = new Date()
  return `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, '0')}-${String(today.getDate()).padStart(2, '0')}`
}

const DEFAULT_LAT = 46.603354
const DEFAULT_LNG = 1.888334

const eventName = ref('')
const date = ref(todayISO())
const firstName = ref('')
const lastName = ref('')
const email = ref('')
const comments = ref('')
const address = ref('')
const lat = ref(DEFAULT_LAT)
const lng = ref(DEFAULT_LNG)
const organizerNotify = ref(true)
const turnstileToken = ref('')

const locationPickerRef = ref<{
  getLocation: () => { address: string; lat: number; lng: number }
  setAddress: (address: string, lat: number, lng: number) => void
  resetLocation: () => void
  hasLocation: () => boolean
} | null>(null)

function applyInitial() {
  const init = props.initial || {}
  eventName.value = init.eventName ?? ''
  date.value = init.date ?? todayISO()
  firstName.value = init.firstName ?? ''
  lastName.value = init.lastName ?? ''
  email.value = init.email ?? ''
  comments.value = init.comments ?? ''
  address.value = init.address ?? ''
  lat.value = init.lat ?? DEFAULT_LAT
  lng.value = init.lng ?? DEFAULT_LNG
  organizerNotify.value = init.organizerNotify ?? true
  turnstileToken.value = ''
  turnstileWidget.value?.reset()
  nextTick(() => {
    if (init.address) {
      locationPickerRef.value?.setAddress(init.address, init.lat ?? DEFAULT_LAT, init.lng ?? DEFAULT_LNG)
    } else {
      locationPickerRef.value?.resetLocation()
    }
  })
}

watch(() => props.initial, applyInitial, { deep: true, immediate: true })

function onLocationSelected(data: { address: string; lat: number; lng: number }) {
  address.value = data.address
  lat.value = data.lat
  lng.value = data.lng
}

function hasLocation() {
  return locationPickerRef.value?.hasLocation() ?? false
}

function resetTurnstile() {
  turnstileToken.value = ''
  turnstileWidget.value?.reset()
}

// The address sent onward is the text currently in the address field
// (the user may have edited it after the reverse geocode).
function getValues(): EventFormValues {
  const pickerLocation = locationPickerRef.value?.getLocation()
  return {
    eventName: eventName.value,
    date: date.value,
    firstName: firstName.value,
    lastName: lastName.value,
    email: email.value,
    comments: comments.value,
    address: pickerLocation ? pickerLocation.address : address.value,
    lat: lat.value,
    lng: lng.value,
    // Without an organizer email there is nobody to notify.
    organizerNotify: email.value.trim() !== '' && organizerNotify.value,
    turnstileToken: turnstileToken.value || turnstileWidget.value?.getResponse() || '',
  }
}

defineExpose({ hasLocation, getValues, reset: applyInitial, resetTurnstile })
</script>

<template>
  <CardRow>
    <Card variant="borderless">
      <div class="form__row">
        <div class="form__field">
          <label for="event-name">{{ $t('createEvent.details.eventName') }} <span class="form__required">*</span></label>
          <input id="event-name" type="text" v-model="eventName" required />
        </div>

        <div class="form__field">
          <label for="date">{{ $t('createEvent.details.date') }} <span class="form__required">*</span></label>
          <DateInput id="date" v-model="date" required minDate="today" />
        </div>

        <div class="form__field form__field--full event-form__names">
          <span class="form__hint">{{ $t('createEvent.contact.nameHint') }}</span>
          <div class="event-form__names-grid">
            <div class="form__field">
              <label for="first-name">{{ $t('createEvent.contact.firstName') }}</label>
              <input id="first-name" type="text" v-model="firstName" />
            </div>
            <div class="form__field">
              <label for="last-name">{{ $t('createEvent.contact.lastName') }}</label>
              <input id="last-name" type="text" v-model="lastName" />
            </div>
          </div>
        </div>

        <div class="form__field">
          <label for="email">{{ $t('createEvent.contact.email') }}</label>
          <span class="form__hint">{{ $t('createEvent.contact.emailHint') }}</span>
          <input id="email" type="email" v-model="email" />
        </div>

        <div class="form__field">
          <label for="comments">{{ $t('createEvent.details.comments') }}</label>
          <textarea id="comments" v-model="comments" rows="4" :placeholder="$t('createEvent.details.commentsPlaceholder')"></textarea>
        </div>

        <div v-if="email.trim()" class="form__checkboxes">
          <label class="form__checkbox">
            <input id="organizer-notify" type="checkbox" v-model="organizerNotify" />
            {{ $t('createEvent.details.organizerNotify') }}
          </label>
        </div>

        <div v-if="showTurnstile && turnstileSiteKey" class="form__field form__field--full">
          <Turnstile
            ref="turnstileWidget"
            :sitekey="turnstileSiteKey"
            @token="turnstileToken = $event"
          />
        </div>
      </div>
    </Card>

    <Card variant="borderless">
      <LocationPicker
        ref="locationPickerRef"
        :label="$t('common.address.label')"
        :placeholder="$t('common.address.placeholder')"
        :required="true"
        :height="'350px'"
        @location-selected="onLocationSelected"
      />

      <input type="hidden" name="lat" :value="lat" />
      <input type="hidden" name="long" :value="lng" />
    </Card>
  </CardRow>
</template>

<style scoped>
/* First name and last name share a row with a single hint below both */
.event-form__names-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.75rem;
}

@media (max-width: 600px) {
  .event-form__names-grid {
    grid-template-columns: 1fr;
  }
}
</style>