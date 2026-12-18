<script setup lang="ts">
import { ref } from 'vue'
import { api } from '../api'
import PopUp from '../components/PopUp.vue'
import FormLayout from '../components/FormLayout.vue'
import EventForm, { type EventFormValues } from '../components/EventForm.vue'
import EventSummary from '../components/EventSummary.vue'
import { useI18n } from 'vue-i18n'
import { router } from '../router'

enum FormResponse {
  Error,
  Success,
  None,
}
const { t, locale } = useI18n()

const eventFormRef = ref<InstanceType<typeof EventForm> | null>(null)
const form_resp = ref(FormResponse.None)
const form_resp_msg = ref('')
const isSubmitting = ref(false)
const showConfirm = ref(false)
const successReadUrl = ref('')
const successWriteUrl = ref('')
const successEmailSent = ref(false)
const summary = ref<EventFormValues | null>(null)

// First step: validate the location, then show the confirmation popup.
// The API call itself only happens on "Valider" (createEvent).
function onFormSubmit() {
  // A typed address only has coordinates once the user picked it from the
  // suggestions or clicked the map — without that, the default map center
  // would be silently stored, so ask for a location selection instead.
  if (!eventFormRef.value?.hasLocation()) {
    form_resp.value = FormResponse.Error
    form_resp_msg.value = t('createEvent.popup.errorMissingLocation')
    return
  }
  summary.value = eventFormRef.value.getValues()
  showConfirm.value = true
}

async function createEvent() {
  isSubmitting.value = true
  try {
    const values = eventFormRef.value?.getValues()
    if (!values) return
    const response = await api('/api/createEvent', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        firstName: values.firstName,
        lastName: values.lastName,
        email: values.email,
        address: values.address,
        latitude: values.lat,
        longitude: values.lng,
        datePicker: values.date,
        comments: values.comments,
        organizerNotify: values.organizerNotify,
        turnstileToken: values.turnstileToken,
        eventName: values.eventName,
        language: locale.value,
      }),
    })
    if (!response.ok) {
      showConfirm.value = false
      form_resp.value = FormResponse.Error
      if (response.status === 429) {
        form_resp_msg.value = t('createEvent.popup.tooManyRequests')
      } else {
        try {
          const resp = await response.json()
          form_resp_msg.value = resp.error || t('createEvent.popup.errorDefault')
        } catch {
          form_resp_msg.value = t('createEvent.popup.errorDefault')
        }
      }
    } else {
      showConfirm.value = false
      eventFormRef.value?.reset()
      const resp = await response.json()
      successReadUrl.value = resp.readUrl
      successWriteUrl.value = resp.writeUrl
      successEmailSent.value = !!values.email?.trim()
      form_resp.value = FormResponse.Success
    }
  } finally {
    isSubmitting.value = false
    // Turnstile tokens are single-use: reset the widget for the next attempt
    eventFormRef.value?.resetTurnstile()
  }
}

function onPopupClose() {
    form_resp.value = FormResponse.None
}

function goHome() {
  router.push('/')
}
</script>

<template>
  <div v-if="form_resp == FormResponse.Error">
    <PopUp :title="t('createEvent.popup.errorTitle')" :message="form_resp_msg" type='error' @close='onPopupClose' />
  </div>
  <div v-if="form_resp == FormResponse.Success">
    <PopUp :title="t('createEvent.popup.successTitle')" type='success' @close='onPopupClose'>
      <div class="create-event__success-btns">
        <a class="btn-primary" :href="successReadUrl" target="_blank" rel="noopener noreferrer">{{ $t('createEvent.popup.viewBtn') }}</a>
        <a class="btn-secondary" :href="successWriteUrl" target="_blank" rel="noopener noreferrer">{{ $t('createEvent.popup.editBtn') }}</a>
      </div>
      <div class="create-event__success-links">
        <p class="create-event__links-title">{{ $t('createEvent.popup.linksTitle') }}</p>
        <p class="create-event__link-row">
          <span class="create-event__link-name">{{ $t('createEvent.popup.readLink') }}</span>
          <span class="create-event__link-url">{{ successReadUrl }}</span>
        </p>
        <p class="create-event__link-row">
          <span class="create-event__link-name">{{ $t('createEvent.popup.writeLink') }}</span>
          <span class="create-event__link-url">{{ successWriteUrl }}</span>
        </p>
      </div>
      <p class="create-event__disclaimer">{{ $t('createEvent.popup.linksDisclaimer') }}</p>
      <p v-if="successEmailSent" class="create-event__disclaimer">{{ $t('common.checkSpamWarning') }}</p>
      <template #actions>
        <button class="btn-primary" type="button" @click="goHome()">{{ $t('eventPage.goHome') }}</button>
      </template>
    </PopUp>
  </div>
  <PopUp v-if="showConfirm" :title="t('createEvent.confirm.title')" @close="showConfirm = false">
    <EventSummary v-if="summary" :values="summary" />
    <template #actions>
      <button class="btn-secondary" type="button" @click="showConfirm = false">{{ $t('createEvent.confirm.cancel') }}</button>
      <button class="btn-primary" type="button" :disabled="isSubmitting" @click="createEvent">{{ $t('createEvent.confirm.validate') }}</button>
    </template>
  </PopUp>
  <div class="page create-event">
    <h1>{{ $t('createEvent.title') }}</h1>
    <p class="form__required-legend">{{ $t('createEvent.required') }}</p>

    <FormLayout :submitting="isSubmitting" @submit="onFormSubmit" :submitLabel="t('createEvent.submit')" >
      <EventForm ref="eventFormRef" :showTurnstile="true" />
    </FormLayout>
  </div>
</template>

<style scoped>
/* row/field/label styles live in assets/main.css (.form__row, .form__field) */

.create-event h1 {
  color: var(--color-primary-green);
  margin-bottom: 0.25rem;
}

/* Success popup content: slot content is compiled in this component's
   scope, so PopUp's scoped styles can't reach it — mirror what's needed. */
.create-event__success-btns {
  display: flex;
  justify-content: center;
  flex-wrap: wrap;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.create-event__success-btns .btn-primary,
.create-event__success-btns .btn-secondary {
  padding: 0.625rem 1.5rem;
  font-size: 0.9rem;
}

.create-event__success-links {
  margin-bottom: 0.75rem;
  padding: 0.75rem 1rem;
  background: var(--color-bg-cream);
  border-radius: 8px;
}

.create-event__links-title {
  margin: 0 0 0.375rem;
  font-family: var(--font-heading);
  font-size: 0.7rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--color-text-medium);
}

.create-event__link-row {
  margin: 0.25rem 0;
  font-size: 0.85rem;
  line-height: 1.4;
}

.create-event__link-name {
  display: block;
  font-weight: 600;
  color: var(--color-text-dark);
}

.create-event__link-url {
  color: var(--color-text-medium);
  word-break: break-all;
  user-select: all;
  cursor: text;
}

.create-event__disclaimer {
  margin: 0;
  font-size: 0.8rem;
  font-style: italic;
  color: var(--color-text-medium);
  text-align: center;
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}
</style>