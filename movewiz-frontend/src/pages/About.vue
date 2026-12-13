<script setup lang="ts">
</script>

<template>
  <section class="about">
    <div class="about__blob about__blob--green" aria-hidden="true"></div>
    <div class="about__blob about__blob--orange" aria-hidden="true"></div>
    <img src="../assets/logo.png" alt="MoveWiz logo" class="about__logo" />
    <h1 class="about__title">{{ $t('about.title') }}</h1>
    <div class="about__construction">
      <span class="about__construction-icon" aria-hidden="true">🚧</span>
      <h2 class="about__construction-title">{{ $t('about.construction') }}</h2>
      <p class="about__construction-text">{{ $t('about.constructionText') }}</p>
    </div>
  </section>
</template>

<style scoped>
.about {
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 5rem 2rem;
  background-color: var(--color-bg-cream);
}

.about > * {
  position: relative;
}

.about__blob {
  position: absolute;
  pointer-events: none;
}

.about__blob--green {
  width: 560px;
  height: 560px;
  top: 0;
  left: 0;
  background: radial-gradient(circle at 0% 0%, color-mix(in srgb, var(--color-primary-green) 22%, transparent) 0%, transparent 68%);
}

.about__blob--orange {
  width: 620px;
  height: 620px;
  top: 0;
  right: 0;
  background: radial-gradient(circle at 100% 0%, color-mix(in srgb, var(--color-primary-orange) 26%, transparent) 0%, transparent 68%);
}

.about__logo {
  display: block;
  width: clamp(90px, 12vw, 160px);
  height: auto;
  margin-bottom: 1rem;
  animation: aboutEnter 0.7s cubic-bezier(0.16, 1, 0.3, 1) both;
}

.about__title {
  font-family: var(--font-display);
  font-size: clamp(2.25rem, 6vw, 4rem);
  font-weight: 800;
  line-height: 1.05;
  background: linear-gradient(120deg, var(--color-primary-orange) 30%, var(--color-primary-green) 70%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  margin: 0 0 2rem;
  animation: aboutEnter 0.7s cubic-bezier(0.16, 1, 0.3, 1) 0.1s both;
}

.about__construction {
  background-color: var(--color-bg-surface);
  border: 2px dashed color-mix(in srgb, var(--color-primary-orange) 55%, transparent);
  border-radius: 16px;
  padding: 2rem 2.5rem;
  max-width: 480px;
  animation: aboutEnter 0.7s cubic-bezier(0.16, 1, 0.3, 1) 0.2s both;
}

.about__construction-icon {
  font-size: 2.5rem;
  display: block;
  margin-bottom: 0.5rem;
}

.about__construction-title {
  font-family: var(--font-heading);
  font-size: 1.35rem;
  font-weight: 700;
  color: var(--color-text-dark);
  margin: 0 0 0.5rem;
}

.about__construction-text {
  font-family: var(--font-body);
  font-size: 1rem;
  color: var(--color-text-medium);
  margin: 0;
  line-height: 1.6;
}

@keyframes aboutEnter {
  from {
    opacity: 0;
    transform: translateY(24px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@media (max-width: 600px) {
  .about {
    padding: 3rem 1.5rem;
  }

  .about__construction {
    padding: 1.5rem 1.25rem;
  }
}
</style>