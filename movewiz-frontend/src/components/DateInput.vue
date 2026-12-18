<script setup lang="ts">
import { ref, watch, onMounted, onBeforeUnmount } from 'vue'
import { useI18n } from 'vue-i18n'
import flatpickr from 'flatpickr'
import { French } from 'flatpickr/dist/l10n/fr'
import 'flatpickr/dist/flatpickr.min.css'

// Text input bound to an ISO yyyy-mm-dd date. The visible format follows
// the app locale (dd/mm/yyyy in French) via flatpickr's altInput.
const props = defineProps<{
  modelValue: string
  id?: string
  required?: boolean
  minDate?: string
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', value: string): void
}>()

const { locale } = useI18n()

const ALT_FORMATS: Record<string, string> = {
  fr: 'd/m/Y',
  en: 'm/d/Y',
}

const input = ref<HTMLInputElement | null>(null)
let fp: flatpickr.Instance | null = null

// yyyy-mm-dd parsed as a local date (avoids the UTC-shift of `new Date(iso)`).
function parseISODate(iso: string): Date {
  const [y, m, d] = iso.split('-').map(Number)
  return new Date(y ?? 1970, (m ?? 1) - 1, d ?? 1)
}

onMounted(() => {
  fp = flatpickr(input.value!, {
    dateFormat: 'Y-m-d',
    altInput: true,
    altFormat: ALT_FORMATS[locale.value] || 'm/d/Y',
    locale: locale.value === 'fr' ? French : undefined,
    minDate: props.minDate,
    defaultDate: props.modelValue ? parseISODate(props.modelValue) : undefined,
    onChange: (_dates, dateStr) => emit('update:modelValue', dateStr),
  })
})

watch(
  () => props.modelValue,
  (val) => {
    if (!fp || val === fp.input.value) return
    if (val) fp.setDate(parseISODate(val), false)
    else fp.clear()
  }
)

watch(locale, (loc) => {
  fp?.set('altFormat', ALT_FORMATS[loc] || 'm/d/Y')
  fp?.set('locale', loc === 'fr' ? French : undefined)
})

onBeforeUnmount(() => {
  fp?.destroy()
  fp = null
})
</script>

<template>
  <input ref="input" :id="id" :required="required" />
</template>