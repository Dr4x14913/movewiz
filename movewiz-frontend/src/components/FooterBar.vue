<script setup lang="ts">
import { ref } from 'vue'
import PopUp from './PopUp.vue'

const popupType = ref<'contact' | 'legal' | null>(null)
</script>

<template>
  <footer class="footer">
    <div class="footer__inner">
      <button type="button" class="footer__link" @click="popupType = 'contact'">
        {{ $t('footer.contact') }}
      </button>
      <button type="button" class="footer__link" @click="popupType = 'legal'">
        {{ $t('footer.legal') }}
      </button>
    </div>
  </footer>

  <PopUp
    v-if="popupType"
    :title="$t(`footer.${popupType}`)"
    :message="$t(`footer.${popupType}Text`)"
    @close="popupType = null"
  />
</template>

<style scoped>
.footer {
  background-color: var(--color-bg-cream);
  border-top: 1px solid color-mix(in srgb, var(--color-text-medium) 20%, transparent);
  padding: 1rem 2rem;
}

.footer__inner {
  display: flex;
  justify-content: center;
  gap: 2rem;
  max-width: 900px;
  margin: 0 auto;
  flex-wrap: wrap;
}

/* Plain text link, deliberately smaller than the app's functional buttons */
.footer__link {
  background: none;
  border: none;
  padding: 0;
  font-family: var(--font-body);
  font-size: 0.8rem;
  color: var(--color-text-light);
  text-decoration: underline;
  cursor: pointer;
  transition: color 0.2s ease;
}

.footer__link:hover {
  color: var(--color-text-dark);
}
</style>