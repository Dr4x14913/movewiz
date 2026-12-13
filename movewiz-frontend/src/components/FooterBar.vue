<script setup lang="ts">
</script>

<template>
  <footer class="footer">
    <div class="footer__inner">
      <div class="footer__section">
        <h4 class="footer__heading">{{ $t('footer.contact') }}</h4>
        <p class="footer__text">{{ $t('footer.contactText') }}</p>
      </div>
      <div class="footer__section">
        <h4 class="footer__heading">{{ $t('footer.legal') }}</h4>
        <p class="footer__text">{{ $t('footer.legalText') }}</p>
      </div>
    </div>
  </footer>
</template>

<style scoped>
.footer {
  background-color: var(--color-bg-cream);
  border-top: 1px solid color-mix(in srgb, var(--color-text-medium) 20%, transparent);
  padding: 2rem;
}

.footer__inner {
  display: flex;
  justify-content: space-around;
  gap: 3rem;
  max-width: 900px;
  margin: 0 auto;
  flex-wrap: wrap;
}

.footer__section {
  flex: 1;
  min-width: 200px;
  text-align: center;
}

.footer__heading {
  font-family: var(--font-heading);
  font-size: 0.9rem;
  font-weight: 700;
  color: var(--color-text-medium);
  margin-bottom: 0.5rem;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.footer__text {
  font-size: 0.85rem;
  line-height: 1.5;
  color: var(--color-text-light);
}

@media (max-width: 600px) {
  .footer__inner {
    flex-direction: column;
    gap: 1.5rem;
  }
}
</style>