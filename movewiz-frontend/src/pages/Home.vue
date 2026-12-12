<script setup lang="ts">
import { RouterLink } from 'vue-router'
</script>

<template>
  <section class="hero">
    <div class="hero__blob hero__blob--green" aria-hidden="true"></div>
    <div class="hero__blob hero__blob--orange" aria-hidden="true"></div>
    <div class="hero__brand">
      <h1 class="hero__title">{{ $t('hero.title') }}</h1>
      <span class="cta__badge hero__badge">{{ $t('features.create.free') }}</span>
    </div>
    <p class="hero__tagline">{{ $t('hero.tagline') }}</p>
    <p class="hero__description">{{ $t('hero.description') }}</p>
    <p class="hero__quote">{{ $t('hero.quote') }}</p>
    <div class="cta">
      <RouterLink to="/create" class="btn-primary cta__btn">{{ $t('features.create.btn') }}</RouterLink>
    </div>
  </section>
</template>

<style scoped>
.hero {
  position: relative;
  overflow: hidden;
  min-height: 82vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 5rem 2rem;
  background-color: var(--color-bg-cream);
}

.hero > * {
  position: relative;
}

.hero__blob {
  position: absolute;
  border-radius: 50%;
  filter: blur(70px);
  pointer-events: none;
}

.hero__blob--green {
  width: 420px;
  height: 420px;
  background-color: var(--color-primary-green);
  opacity: 0.25;
  top: -140px;
  left: -120px;
}

.hero__blob--orange {
  width: 380px;
  height: 380px;
  background-color: var(--color-primary-orange);
  opacity: 0.18;
  bottom: -160px;
  right: -110px;
}

.hero__brand {
  position: relative;
  display: inline-block;
}

.hero__badge {
  position: absolute;
  left: calc(100% + 0.75rem);
  top: 0.75rem;
}

.hero__title {
  font-family: var(--font-display);
  font-size: clamp(3.5rem, 9vw, 6rem);
  font-weight: 800;
  line-height: 1.05;
  background: linear-gradient(120deg, var(--color-primary-orange) 30%, var(--color-primary-green) 70%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  margin-bottom: 0.75rem;
  animation: heroEnter 0.7s cubic-bezier(0.16, 1, 0.3, 1) both;
}

.hero__tagline {
  font-family: var(--font-display);
  font-size: clamp(1.35rem, 3.2vw, 2rem);
  font-weight: 700;
  color: var(--color-primary-orange);
  margin-bottom: 1.25rem;
  animation: heroEnter 0.7s cubic-bezier(0.16, 1, 0.3, 1) 0.1s both;
}

.hero__description {
  font-family: var(--font-body);
  font-size: 1.05rem;
  line-height: 1.7;
  color: var(--color-text-medium);
  max-width: 620px;
  margin-bottom: 0;
  animation: heroEnter 0.7s cubic-bezier(0.16, 1, 0.3, 1) 0.2s both;
}

.hero__quote {
  font-family: var(--font-body);
  font-size: 1.05rem;
  font-weight: 700;
  font-style: italic;
  color: var(--color-text-dark);
  max-width: 620px;
  margin-bottom: 2.5rem;
  animation: heroEnter 0.7s cubic-bezier(0.16, 1, 0.3, 1) 0.25s both;
}

.hero__quote::before {
  content: '\201C';
  color: var(--color-primary-orange);
  font-weight: 800;
  margin-right: 0.15rem;
}

.hero__quote::after {
  content: '\201D';
  color: var(--color-primary-orange);
  font-weight: 800;
  margin-left: 0.15rem;
}

.cta {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 1.5rem;
  flex-wrap: wrap;
  animation: heroEnter 0.7s cubic-bezier(0.16, 1, 0.3, 1) 0.3s both;
}

.cta__btn {
  font-size: 1.15rem;
  padding: 1rem 2.25rem;
  white-space: pre-line;
  text-align: center;
  line-height: 1.3;
  box-shadow: 0 6px 18px rgba(139, 195, 74, 0.35);
}

.cta__btn:hover {
  transform: translateY(-2px);
}

.cta__badge {
  font-family: var(--font-heading);
  font-size: 1rem;
  font-weight: 700;
  color: var(--color-secondary-green);
  background-color: color-mix(in srgb, var(--color-primary-green) 30%, transparent);
  padding: 0.6rem 1.1rem;
  border-radius: 14px;
  transform: rotate(4deg);
  white-space: nowrap;
  animation: badgeFloat 3s ease-in-out 1.2s infinite;
}

[data-theme="dark"] .cta__badge {
  color: var(--color-primary-green);
  background-color: color-mix(in srgb, var(--color-primary-green) 18%, transparent);
}

[data-theme="dark"] .hero__blob--green {
  opacity: 0.16;
}

[data-theme="dark"] .hero__blob--orange {
  opacity: 0.12;
}

@keyframes heroEnter {
  from {
    opacity: 0;
    transform: translateY(24px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes badgeFloat {
  0%, 100% {
    transform: rotate(4deg) translateY(0);
  }
  50% {
    transform: rotate(4deg) translateY(-6px);
  }
}

@media (max-width: 600px) {
  .hero {
    min-height: 70vh;
    padding: 3rem 1.5rem;
  }

  .hero__badge {
    position: static;
    display: inline-block;
    margin-top: 0.5rem;
  }

  .hero__description {
    font-size: 1rem;
  }

  .cta {
    gap: 1rem;
  }
}
</style>