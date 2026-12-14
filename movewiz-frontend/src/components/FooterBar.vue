<script setup lang="ts">
import { ref } from 'vue'
import PopUp from './PopUp.vue'
// The legal notice is French-only (French law governs the site) and contains
// '@' characters that the vue-i18n message compiler would misparse, so it is
// imported as a plain HTML string instead of going through the locale files.
import { legalBodyFr } from '../i18n/locales/_legalBodyFr'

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
    v-if="popupType === 'contact'"
    :title="$t('footer.contact')"
    @close="popupType = null"
  >
    <p class="popup__message">{{ $t('footer.contactText') }}</p>
    <p class="contact-email">
      <a href="mailto:contact@movewiz.fr">contact@movewiz.fr</a>
    </p>
  </PopUp>

  <PopUp
    v-if="popupType === 'legal'"
    :title="$t('footer.legal')"
    wide
    @close="popupType = null"
  >
    <!-- Content comes from a trusted, in-repo string (mentionslegales.odt) -->
    <div class="legal-body" v-html="legalBodyFr" />
  </PopUp>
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

.contact-email {
  text-align: center;
  margin-bottom: 0.5rem;
}

.contact-email a {
  color: var(--color-primary-green);
  text-decoration: underline;
}

.contact-email a:hover {
  color: var(--color-text-dark);
}

/* Long-form legal notice inside the pop-up body */
.legal-body {
  font-family: var(--font-body);
  font-size: 0.9rem;
  line-height: 1.7;
  color: var(--color-text-dark);
  text-align: left;
}

/* Each section starts after a thin separator, so the dense legal text is
   easy to scan section by section */
.legal-body :deep(h4) {
  font-family: var(--font-heading);
  font-size: 1.1rem;
  color: var(--color-text-dark);
  margin: 1.75rem 0 0.6rem;
  padding-top: 1.4rem;
  border-top: 1px solid color-mix(in srgb, var(--color-text-medium) 20%, transparent);
}

.legal-body :deep(h4:first-child) {
  margin-top: 0;
  padding-top: 0;
  border-top: none;
}

.legal-body :deep(p) {
  margin: 0 0 0.9rem;
}

.legal-body :deep(p:last-child) {
  margin-bottom: 0;
}

.legal-body :deep(ul) {
  margin: 0 0 0.9rem;
  padding-left: 1.25rem;
}

.legal-body :deep(a) {
  color: var(--color-primary-green);
  text-decoration: underline;
}

.legal-body :deep(a:hover) {
  color: var(--color-text-dark);
}
</style>