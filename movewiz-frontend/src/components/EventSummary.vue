<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import type { EventFormValues } from './EventForm.vue'

const props = defineProps<{
  values: EventFormValues
}>()

const { locale } = useI18n()

function formatDate(dateStr: string): string {
  const dsLocale = locale.value === 'fr' ? 'fr-FR' : 'en-US'
  return new Date(dateStr).toLocaleDateString(dsLocale, {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  })
}

// Contact line: name and email merged (whichever is filled in),
// e.g. "Jean Dupont · jean@example.com".
const contactLine = computed(() => {
  const name = `${props.values.firstName} ${props.values.lastName}`.trim()
  return [name, props.values.email].filter(Boolean).join(' · ')
})
</script>

<template>
  <div class="event-summary">
    <div class="event-summary__item">
      <span class="event-summary__label">{{ $t('createEvent.details.eventName') }}</span>
      <span>{{ values.eventName }} · {{ formatDate(values.date) }}</span>
    </div>
    <div v-if="contactLine" class="event-summary__item">
      <span class="event-summary__label">{{ $t('eventPage.fields.contact') }}</span>
      <span>{{ contactLine }}</span>
    </div>
    <div class="event-summary__item">
      <span class="event-summary__label">{{ $t('common.address.label') }}</span>
      <span>{{ values.address }}</span>
    </div>
    <div v-if="values.comments" class="event-summary__item">
      <span class="event-summary__label">{{ $t('createEvent.details.comments') }}</span>
      <span>{{ values.comments }}</span>
    </div>
    <div v-if="values.email.trim()" class="event-summary__item">
      <span>{{ values.organizerNotify ? $t('createEvent.confirm.notifyYes') : $t('createEvent.confirm.notifyNo') }}</span>
    </div>
  </div>
</template>

<style scoped>
.event-summary {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  text-align: left;
}

.event-summary__item {
  display: flex;
  flex-direction: column;
  gap: 0.125rem;
}

.event-summary__label {
  font-family: var(--font-heading);
  font-size: 0.7rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--color-text-medium);
}

.event-summary__item > span:last-child {
  color: var(--color-text-dark);
  font-size: 0.95rem;
  word-break: break-word;
}
</style>