<script setup lang="ts">
import { nextTick, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import Card from '../components/Card.vue'
import RegisterParticipant from '../components/RegisterParticipant.vue'
import { api } from '../api'
import { router } from '../router'

const { t } = useI18n()

const props = defineProps<{
  token?: string
}>()

const eventName = ref('')

// The registration form is long: when navigating here the browser may keep
// the previous scroll position, showing the bottom of the form. Bring the
// beginning of the form into view.
onMounted(() => {
  nextTick(() => {
    window.scrollTo({ top: 0, behavior: 'instant' as ScrollBehavior })
  })
})

onMounted(async () => {
  if (!props.token) return
  try {
    const res = await api('/api/getEvent?token=' + props.token)
    if (!res.ok) return
    const data = await res.json()
    eventName.value = data.event?.eventName || ''
  } catch (err) {
    console.error(err)
  }
})

function goHome() {
  router.push('/')
}

// OK on the registration success popup: go back to the event page, which
// refetches participants so the map and table include the new registration.
function onRegisterConfirmed() {
  router.push({ path: '/event', query: { token: props.token } })
}
</script>

<template>
  <div class="page register-page">
    <div v-if="!token">
      <Card :title="$t('eventPage.notFound.title')">
        <p class="text-secondary">{{ $t('eventPage.notFound.desc') }}</p>
        <button class="btn-primary register-page__btn" type="button" @click="goHome()">{{ $t('eventPage.goHome') }}</button>
      </Card>
    </div>

    <template v-else>
      <h1>{{ eventName ? $t('registerParticipant.toggleWithName', { name: eventName }) : $t('registerParticipant.toggle') }}</h1>
      <RegisterParticipant :token="token" @confirmed="onRegisterConfirmed" />
    </template>
  </div>
</template>

<style scoped>
.register-page h1 {
  color: var(--color-primary-green);
  margin-bottom: 0.25rem;
}

/* The form is a wrapping flex row: force the actions onto their own line so
   the submit button sits below all the cards, not beside them */
.register-page :deep(.form-layout__actions) {
  flex-basis: 100%;
  padding-top: 1.5rem;
  padding-bottom: 2rem;
}

.register-page__btn {
  margin-top: 1rem;
}
</style>