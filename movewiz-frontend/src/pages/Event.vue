<script setup lang="ts">
import { ref, computed, watch, onUnmounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { router } from '../router.ts'
import { api } from '../api'
import { copyToClipboard } from '../clipboard'
import Card from '../components/Card.vue'
import Map from '../components/Map.vue'
import FormLayout from '../components/FormLayout.vue'
import ParticipantTable from '../components/ParticipantTable.vue'

const { locale, t } = useI18n()

interface EventData {
  id: number
  eventName: string
  firstName: string
  lastName: string
  email: string
  datePicker: string
  address: string
  latitude: number
  longitude: number
  comments?: string
}

interface ParticipantData {
  latitude?: number
  longitude?: number
  firstName: string
  lastName: string
  mode: string
  phoneNumber?: string
  email?: string
  showEmail?: boolean
  contactToken?: string
  address?: string
  comments?: string
  registrationDate?: string
}

const props = defineProps<{
  token?: string
}>()

const hasToken = ref(false)
const isErrored = ref(false)
const tokenValue = ref('')
const eventData = ref<EventData | null>(null)
const isLoading = ref(false)
const participants = ref<ParticipantData[]>([])
const filteredParticipants = ref<ParticipantData[]>([])
const searchText = ref('')
const mapScrollRef = ref<HTMLDivElement | null>(null)
const mapRef = ref<InstanceType<typeof Map> | null>(null)
// Current map viewport (bounds), used to hide off-screen participants
// from the table; null until the map reports its first viewport.
const mapViewport = ref<{ south: number; west: number; north: number; east: number } | null>(null)

function onViewportChanged(bounds: { south: number; west: number; north: number; east: number } | null) {
  mapViewport.value = bounds
}

// Clicking the organizer email or the address copies it; the green check
// marks the copied field briefly so the user gets feedback.
const copiedField = ref<'email' | 'address' | null>(null)
let copiedTimer: ReturnType<typeof setTimeout> | undefined

async function copyField(text: string, field: 'email' | 'address') {
  const ok = await copyToClipboard(text)
  if (!ok) return
  copiedField.value = field
  clearTimeout(copiedTimer)
  copiedTimer = setTimeout(() => { copiedField.value = null }, 1500)
}

onUnmounted(() => clearTimeout(copiedTimer))

const participantMarkers = computed(() => {
  return filteredParticipants.value
    .filter(p => p.latitude !== undefined && p.longitude !== undefined)
    .map(p => ({
      lat: p.latitude!,
      lng: p.longitude!,
      tooltip: `${p.firstName} ${p.lastName}`,
      mode: p.mode,
      // CSS variable name (no leading --): "both" is a gradient, see base.css
      color: p.mode === 'driver' ? '--color-secondary-green'
        : p.mode === 'both' ? '--color-mode-both'
        : '--color-primary-green',
      address: p.address,
      phone: p.phoneNumber,
      email: p.showEmail ? p.email : undefined,
      contactUrl: !p.showEmail && p.contactToken
        ? window.location.origin + '/sendMessage?token=' + p.contactToken +
          '&name=' + encodeURIComponent(`${p.firstName} ${p.lastName}`)
        : undefined,
      comments: p.comments,
    }))
})

const isMobile = computed(() =>
  /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent)
)

// Event pin popup: name, date, address, organizer contact and a "Y aller"
// link (native maps app on mobile via geo:, Google Maps in a new tab on
// desktop).
const mainMarkerPopup = computed(() => {
  const e = eventData.value
  if (!e) return undefined
  return {
    name: e.eventName,
    date: formatDate(e.datePicker),
    address: e.address,
    organizerName: [e.firstName, e.lastName].filter(Boolean).join(' ') || undefined,
    organizerEmail: e.email || undefined,
    directions: isMobile.value
      ? { url: `geo:${e.latitude},${e.longitude}`, label: t('eventPage.directions'), newTab: false }
      : { url: `https://www.google.com/maps?q=${e.latitude},${e.longitude}`, label: t('eventPage.directions'), newTab: true },
  }
})

const directionsUrl = computed(() => mainMarkerPopup.value?.directions?.url ?? '#')
const directionsNewTab = computed(() => mainMarkerPopup.value?.directions?.newTab ?? false)

// Reload guard: when the user switches between two event tokens, the fetch
// for the first token may resolve after the second one started — stale
// results must not overwrite the newer event.
let loadSeq = 0

async function loadEvent() {
  const seq = ++loadSeq
  isLoading.value = true
  isErrored.value = false
  eventData.value = null
  participants.value = []
  filteredParticipants.value = []
  const result = await fetchEvent()
  if (seq !== loadSeq) return
  isLoading.value = false
  if (result) {
    eventData.value = result
    await fetchParticipants(seq)
  }
}

watch(hasToken, (newVal) => {
  if (newVal) loadEvent()
})

// The router reuses this component when only the token query changes
// (/event?token=A → /event?token=B), so a changed token must reload the event.
watch(() => props.token, (newToken) => {
  if (!newToken || newToken === tokenValue.value) return
  tokenValue.value = newToken
  if (hasToken.value) loadEvent()
  else hasToken.value = true
})

if (props.token) {
  tokenValue.value = props.token as string
  hasToken.value = true
}

function redirectWithToken() {
  router.push({ path: '/event', query: { token: tokenValue.value } })
  hasToken.value = true
}

async function fetchEvent(): Promise<EventData | null> {
  try {
    const res = await api('/api/getEvent?token=' + tokenValue.value)
    const data = await res.json()
    if (!res.ok) {
      isErrored.value = true
      return null
    }
    return data.event
  } catch (err) {
    console.error(err)
    isErrored.value = true
    return null
  }
}

function goHome() {
  router.push('/')
}

async function fetchParticipants(seq: number) {
  try {
    const res = await api('/api/getParticipants?token=' + tokenValue.value)
    const data = await res.json()
    if (seq !== loadSeq) return
    if (res.ok && Array.isArray(data)) {
      // Newest registrations first; entries without a date keep their
      // relative order at the end.
      const sorted = [...data].sort((a: ParticipantData, b: ParticipantData) =>
        (b.registrationDate || '').localeCompare(a.registrationDate || ''))
      // p.address is stored by the frontend at registration time — no
      // geocoding on the read path, the list renders instantly.
      participants.value = sorted
      filteredParticipants.value = sorted
    }
  } catch (err) {
    console.error('Failed to fetch participants:', err)
  }
}

function onFiltered(p: ParticipantData[]) {
  filteredParticipants.value = p
}

// The registration form lives on its own page; the event token lets it
// come back here after a successful registration.
function goRegister() {
  router.push({ path: '/register-participant', query: { token: tokenValue.value } })
}

function formatDate(dateStr: string): string {
  const dsLocale = locale.value === 'fr' ? 'fr-FR' : 'en-US'
  return new Date(dateStr).toLocaleDateString(dsLocale, {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}
</script>

<template>
  <div class="page event-page">
    <h1>{{ eventData?.eventName }}</h1>

    <Card v-if="!hasToken" variant="classic" :title="$t('eventPage.access.title')">
      <p class="event-page__token-desc">{{ $t('eventPage.access.desc') }}</p>
      <form @submit.prevent="redirectWithToken()" class="event-page__token-form">
        <input id="token-in" v-model="tokenValue" type="text" :placeholder="$t('eventPage.access.placeholder')" autocomplete="off" />
        <button type="submit" class="btn-primary">{{ $t('eventPage.access.btn') }}</button>
      </form>
    </Card>

    <div v-else>
      <FormLayout :noSubmitBtn="true">
        <div v-if="isLoading" class="event-page__loading">
          <p>{{ $t('eventPage.loading') }}</p>
        </div>

        <Card v-else-if="isErrored" :title="$t('eventPage.notFound.title')">
          <p class="text-secondary">{{ $t('eventPage.notFound.desc') }}</p>
          <button class="btn-primary event-page__btn" @click="goHome()">{{ $t('eventPage.goHome') }}</button>
        </Card>

        <Card v-else-if="eventData" variant="borderless">

          <div class="event-page__info">
            <p>{{ formatDate(eventData.datePicker) }}</p>
            <p>{{ eventData.firstName }} {{ eventData.lastName }}<span v-if="eventData.email" class="event-page__contact-email event-page__copy" :data-hint="$t('common.clickToCopy')" @click="copyField(eventData.email, 'email')">{{ eventData.email }}<i v-if="copiedField === 'email'" class="fa-solid fa-check event-page__copied" aria-hidden="true"></i></span></p>
            <div class="event-page__address-row">
              <p class="event-page__copy" :data-hint="$t('common.clickToCopy')" @click="copyField(eventData.address, 'address')">{{ eventData.address }}<i v-if="copiedField === 'address'" class="fa-solid fa-check event-page__copied" aria-hidden="true"></i></p>
              <a class="event-page__directions" :href="directionsUrl" :target="directionsNewTab ? '_blank' : undefined" rel="noopener noreferrer">
                <i class="fa-solid fa-route" aria-hidden="true"></i>
                {{ $t('eventPage.directions') }}
              </a>
            </div>
            <p v-if="eventData.comments" class="event-page__comments">{{ eventData.comments }}</p>
          </div>

          <div ref="mapScrollRef">
            <Map
              ref="mapRef"
              :lat="eventData.latitude"
              :lng="eventData.longitude"
              :zoom="10"
              :additional-markers="participantMarkers"
              :fit-markers="true"
              :displayMainMarker="true"
              :is_editable="false"
              :main-marker-popup="mainMarkerPopup"
              height="350px"
              @viewport-changed="onViewportChanged"
            />
          </div>
          <button v-if="searchText" @click="searchText = ''" class="event-page__clear">{{ $t('common.clear') }}</button>
        </Card>

        <Card v-if="!isErrored && eventData" collapsible default-expanded :title="$t('eventPage.participants.title') + ' (' + participants.length + ')'" variant="borderless">
          <ParticipantTable :name-filter="searchText" :participants="participants" :viewport="mapViewport" @filtered="onFiltered" @reset-view="mapRef?.fitAll()" />
        </Card>
      </FormLayout>

      <div v-if="!isErrored" class="event-page__register">
        <button class="btn-accent event-page__register-btn" type="button" @click="goRegister()">
          {{ $t('registerParticipant.toggle') }}
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
/* .page class handles layout */

.event-page__token-desc {
  color: var(--color-text-medium);
  margin-bottom: 1.5rem;
  font-size: 0.95rem;
}

.event-page__token-form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.event-page__content {
  margin-top: 1.5rem;
}

.event-page__loading {
  text-align: center;
  padding: 2rem;
  color: var(--color-text-medium);
}

.event-page__btn {
  margin-top: 1rem;
}

.event-page__info {
  display: flex;
  flex-direction: column;
  gap: 0.375rem;
  margin-bottom: 1.25rem;
}

.event-page__info p {
  margin: 0;
  color: var(--color-text-dark);
}

.event-page__info .event-page__comments {
  color: var(--color-text-medium);
}

.event-page__info .event-page__contact-email {
  font-style: italic;
  color: var(--color-text-medium);
  font-size: 0.95em;
  margin-left: 0.5em;
}

/* Click-to-copy fields with a CSS-only hover hint (the info block never
   sits inside a scrolling container, so a pseudo-element tooltip is safe).
   The hint must out-z-index the map below it: .map-container does not create
   a stacking context, so Leaflet's panes (z up to 700) and controls (z 1000)
   compete here directly — 1050 beats them while staying under the navbar. */
.event-page__copy {
  cursor: copy;
  position: relative;
}

.event-page__copy::after {
  content: attr(data-hint);
  position: absolute;
  left: 0;
  top: 100%;
  margin-top: 4px;
  padding: 0.4rem 0.6rem;
  background-color: var(--color-bg-cream);
  border: 1px solid var(--color-secondary-green);
  border-radius: 8px;
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25);
  font-family: var(--font-body);
  font-style: normal;
  font-size: 0.8rem;
  color: var(--color-text-dark);
  white-space: nowrap;
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.15s ease;
  z-index: 1050;
}

.event-page__copy:hover::after {
  opacity: 1;
}

.event-page__copied {
  margin-left: 0.4em;
  color: var(--color-secondary-green);
  font-size: 0.85em;
}

.event-page__address-row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 0.75rem;
}

.event-page__directions {
  display: inline-flex;
  align-items: center;
  gap: 0.375rem;
  padding: 0.375rem 0.875rem;
  background-color: var(--color-primary-green);
  color: #ffffff;
  border-radius: 50px;
  font-family: var(--font-heading);
  font-weight: 600;
  font-size: 0.8rem;
  text-decoration: none;
  white-space: nowrap;
  transition: background-color 0.2s, box-shadow 0.2s;
}

.event-page__directions:hover {
  background-color: #7CB342;
  box-shadow: 0 2px 8px rgba(139, 195, 74, 0.4);
}

@media (max-width: 600px) {
  .event-page__address-row {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.5rem;
  }
}

.event-page__clear {
  margin-top: 0.75rem;
  padding: 0.5rem 1rem;
  background: var(--color-text-medium);
  color: white;
  border: none;
  border-radius: 50px;
  font-family: var(--font-heading);
  font-size: 0.85rem;
  cursor: pointer;
}

.event-page__clear:hover {
  background: var(--color-text-dark);
}

.event-page__register {
  display: flex;
  justify-content: center;
  margin-top: 0.5rem;
}

</style>
