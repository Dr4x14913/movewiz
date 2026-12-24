<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { copyToClipboard } from '../clipboard'

// The embeddable banners live in public/pmw/ and are served as-is.
// The snippets below must use absolute URLs: they are pasted on third-party
// sites, and the domain is the production one (movewiz.fr), not the dev host.
const SITE = 'https://movewiz.fr'

const snippet1 = `<a href="${SITE}" target="_blank"><img src="${SITE}/pmw/mw1.png" width="160" height="94" alt="MoveWiz - covoiturage événementiel"></a>`
const snippet2 = `<a href="${SITE}" target="_blank"><img src="${SITE}/pmw/mw2.png" width="160" height="94" alt="MoveWiz - covoiturage événementiel"></a>`

const copiedIndex = ref<number | null>(null)

async function copySnippet(index: number, snippet: string) {
  const ok = await copyToClipboard(snippet)
  if (ok) {
    copiedIndex.value = index
    setTimeout(() => {
      copiedIndex.value = null
    }, 2000)
  }
}

function buildFaqJsonLd() {
  const items = Array.from(document.querySelectorAll<HTMLElement>('.faq__item'))
  return {
    '@context': 'https://schema.org',
    '@type': 'FAQPage',
    inLanguage: 'fr',
    mainEntity: items.map((item) => {
      const question = item.querySelector('summary')?.textContent?.trim() ?? ''
      const answerNode = item.querySelector('.faq__answer')?.cloneNode(true) as HTMLElement | null
      answerNode?.querySelectorAll('pre, button').forEach((node) => node.remove())
      const answer = answerNode?.textContent?.replace(/\s+/g, ' ').trim() ?? ''
      return {
        '@type': 'Question',
        name: question,
        acceptedAnswer: {
          '@type': 'Answer',
          text: answer,
        },
      }
    }),
  }
}

onMounted(() => {
  const script = document.createElement('script')
  script.type = 'application/ld+json'
  script.textContent = JSON.stringify(buildFaqJsonLd())
  document.head.appendChild(script)
})
</script>

<template>
  <section class="faq">
    <div class="faq__blob faq__blob--green" aria-hidden="true"></div>
    <div class="faq__blob faq__blob--orange" aria-hidden="true"></div>

    <header class="faq__header">
      <img src="../assets/logo.png" alt="MoveWiz logo" class="faq__logo" />
      <h1 class="faq__title">Questions fréquentes</h1>
      <p class="faq__subtitle">Tout savoir sur MoveWiz, l'outil gratuit de covoiturage pour vos événements.</p>
    </header>

    <div class="faq__list">
      <details class="faq__item" open>
        <summary>Qui est MoveWiz ?</summary>
        <div class="faq__answer">
          <p>
            MoveWiz est une association Loi 1901 dont l'objet est de développer le covoiturage pour les
            événements du plus petit au plus grand.
          </p>
          <p>
            MoveWiz a été créé par Eric DAVIAUD, covoitureur averti depuis plus de 20 ans, et François
            DESCURE, informaticien, habitants tous deux à Saint-Pierre-de-Chartreuse (38).
          </p>
          <p>
            En 2026, MoveWiz a été entièrement réécrit en logiciel libre par Nathan DAVIAUD.
            Le code source est disponible et open source sur
            <a href="https://github.com/Dr4x14913/movewiz" target="_blank" rel="noopener">GitHub</a>.
          </p>
        </div>
      </details>

      <details class="faq__item">
        <summary>Pourquoi avoir créé MoveWiz ?</summary>
        <div class="faq__answer">
          <p>
            Parce qu'à force d'essayer de développer des manières de covoiturer pour un anniversaire
            par-là, une formation professionnelle par-ci ou une assemblée générale d'association, ayant
            tout essayé (mailing, Doodle/Framadate, site de covoiturage classique), aucun outil ne nous
            paraissait répondre au besoin de l'organisateur à savoir la simplicité.
          </p>
        </div>
      </details>

      <details class="faq__item">
        <summary>À qui s'adresse MoveWiz ?</summary>
        <div class="faq__answer">
          <p>
            MoveWiz s'adresse aux organisateurs d'événements souhaitant promouvoir le covoiturage pour
            venir à leurs événements. Vous êtes nécessairement un jour organisateur d'événement car vous
            vous trouvez à organiser un anniversaire, un mariage, une fête entre amis, peut-être dans le
            cadre de votre travail une réunion, une formation… MoveWiz s'adresse aussi aux professionnels
            de l'événementiel comme les organisateurs de manifestations sportives, les festivals de
            musique, les séminaires professionnels…
          </p>
          <p>
            L'organisateur va donc créer un événement MoveWiz et envoyer le lien privé généré par le site
            MoveWiz aux participants potentiels de son événement.
          </p>
        </div>
      </details>

      <details class="faq__item">
        <summary>MoveWiz, comment ça marche ?</summary>
        <div class="faq__answer">
          <p>🎥 La démonstration vidéo arrive bientôt ! En attendant, créez votre premier événement en 3 clics :</p>
          <p><RouterLink to="/create" class="faq__cta">Créer un covoiturage</RouterLink></p>
        </div>
      </details>

      <details class="faq__item">
        <summary>MoveWiz est-il entièrement gratuit ?</summary>
        <div class="faq__answer">
          <p>MoveWiz est un outil 100% gratuit.</p>
        </div>
      </details>

      <details class="faq__item">
        <summary>Je suis inscrit, comment se fait la mise en relation des participants ?</summary>
        <div class="faq__answer">
          <p>
            C'est à vous de contacter directement les participants proches de votre lieu de départ ou de votre
            trajet pour convenir d'un covoiturage (lieu du rendez-vous, heure…).
          </p>
          <p>
            MoveWiz met à disposition la liste des participants avec leur localisation et leurs
            coordonnées, et vous informe par courriel lorsqu'il y a un nouveau participant qui s'inscrit.
          </p>
          <p>Ensuite, c'est à vous de jouer ! MoveWiz ne vous proposera pas de solution de covoiturage.</p>
        </div>
      </details>

      <details class="faq__item">
        <summary>
          Je suis un événement public de type festival de musique, comment puis-je utiliser MoveWiz ?
        </summary>
        <div class="faq__answer">
          <p>
            Vous devez créer un ou plusieurs événements MoveWiz selon l'organisation de votre événement.
            Par exemple, un festival de musique sur 3 jours peut créer 3 événements MoveWiz, ou un
            événement par concert.
          </p>
          <p>
            Sur votre site Internet, vous devrez créer une page effectuant la promotion du covoiturage
            sur laquelle vous insérez le ou les liens MoveWiz générés.
          </p>
        </div>
      </details>

      <details class="faq__item">
        <summary>Est-ce que MoveWiz permet de développer le covoiturage pour les événements ?</summary>
        <div class="faq__answer">
          <p>
            Oui : par sa simplicité et sa gratuité, MoveWiz permet aux personnes allant à l'événement de s'inscrire
            avec peu d'effort et de voir en un clic si des covoitureurs se trouvent proches de chez eux.
            Par contre, MoveWiz ne fait pas tout ! L'organisateur, s'il veut développer le covoiturage,
            doit l'inciter : parking réservé, réduction sur le billet, communication régulière auprès de
            ses invités…
          </p>
        </div>
      </details>

      <details class="faq__item">
        <summary>Quelle est ma responsabilité si je propose du covoiturage pour mon événement ?</summary>
        <div class="faq__answer">
          <p>
            Nous vous proposons le message suivant, que vous pouvez mettre sur votre site Internet :
          </p>
          <blockquote>
            « Nous, organisateur de l'événement, mettons en place ce service de covoiturage pour
            faciliter la mise en relation de conducteurs et de covoitureurs afin de limiter l'impact
            environnemental de notre événement. Les utilisateurs du service acceptent d'agir sous leur
            seule et entière responsabilité. Nous ne saurions en aucun cas être tenus pour responsables
            de tout dommage que pourrait subir une personne du fait de l'utilisation du présent service,
            notamment en cas de dommages survenant durant les trajets. »
          </blockquote>
        </div>
      </details>

      <details class="faq__item">
        <summary>Je souhaite mettre en place une charte de covoiturage</summary>
        <div class="faq__answer">
          <p>MoveWiz vous propose une charte du covoiturage que vous pouvez reprendre, adapter…</p>

          <p><strong>Conducteurs</strong></p>
          <p>Vous allez prendre des passagers dans votre voiture dans le cadre de covoiturage. Dans ce cadre vous :</p>
          <ul>
            <li>
              attestez être en règle et vous vous engagez à présenter spontanément à vos covoitureurs
              votre permis de conduire, les papiers du véhicule, et l'attestation d'assurance si ceux-ci
              vous le demandent,
            </li>
            <li>
              adoptez une conduite souple dans le respect du code de la route. Vous êtes avant tout
              responsables de la sécurité de vos passagers,
            </li>
            <li>
              respectez la réglementation en matière d'alcoolémie au volant, notamment pour le retour si
              l'événement propose des boissons alcoolisées,
            </li>
            <li>respectez vos engagements pour le retour notamment pour la ponctualité au rendez-vous,</li>
            <li>
              échangez vos numéros de téléphones portables avec les passagers, ça peut servir pour se
              retrouver au retour.
            </li>
          </ul>

          <p><strong>Passagers</strong></p>
          <p>
            Vous allez monter dans le véhicule d'un conducteur dans le cadre de covoiturage. Dans ce
            cadre vous :
          </p>
          <ul>
            <li>respectez la propreté du véhicule,</li>
            <li>ne gênez pas le conducteur durant le trajet,</li>
            <li>
              respectez les choix du conducteur notamment en matière de préférence « radio ou discussion »,
            </li>
            <li>respectez vos engagements pour le retour notamment pour la ponctualité au rendez-vous,</li>
            <li>
              échangez vos numéros de téléphones portables avec le conducteur, ça peut servir pour se
              retrouver au retour.
            </li>
          </ul>
        </div>
      </details>

      <details class="faq__item">
        <summary>Le partage de frais, quel prix pratiquer ?</summary>
        <div class="faq__answer">
          <p>
            Dans le covoiturage entre particuliers, le partage de frais de trajet entre le conducteur et
            les covoitureurs est souvent pratiqué. Dans le covoiturage professionnel, c'est peu courant.
          </p>
          <p>
            Si vous pratiquez du partage de frais, vous ne pouvez partager que les coûts liés au trajet
            effectué, à savoir la consommation de carburant et les péages s'il y en a. Vous ne pouvez
            pas intégrer d'autres coûts comme l'assurance, l'entretien du véhicule, l'usure des pneus…
          </p>
          <p>
            Pour effectuer un partage de frais, vous pouvez donc calculer le prix du trajet en
            carburant/péage et diviser par le nombre de personnes dans la voiture (conducteur compris).
          </p>
          <p>
            Nous vous rappelons que vous ne pouvez pas partager les frais au-delà du barème fiscal en
            vigueur disponible
            <a
              href="https://www.economie.gouv.fr/particuliers/impots-et-fiscalite/gerer-mon-impot-sur-le-revenu/impot-sur-le-revenu-tout-savoir-sur-le-bareme-des-frais-kilometriques"
              target="_blank"
              rel="noopener"
              >ici</a
            >.
          </p>
        </div>
      </details>

      <details class="faq__item">
        <summary>Avez-vous un flyer que je peux déposer quelque part pour vous faire connaître ?</summary>
        <div class="faq__answer">
          <p>
            Le flyer est en cours de préparation, revenez bientôt ! En attendant, n'hésitez pas à nous
            contacter à <a href="mailto:contact@movewiz.fr">contact@movewiz.fr</a>, nous serons ravis de
            vous l'envoyer.
          </p>
        </div>
      </details>

      <details class="faq__item">
        <summary>Comment faire connaître MoveWiz sur mon site Internet ou mon blog ?</summary>
        <div class="faq__answer">
          <p>
            Téléchargez ou copiez l'un des bandeaux publicitaires ci-dessous et collez le code sur votre
            site : il pointera directement vers MoveWiz.
          </p>

          <div v-for="(snippet, index) in [snippet1, snippet2]" :key="index" class="faq__banner">
            <a :href="SITE" target="_blank" rel="noopener">
              <img :src="`/pmw/mw${index + 1}.png`" width="160" height="94" alt="Bandeau MoveWiz" class="faq__banner-preview" />
            </a>
            <div class="faq__banner-side">
              <pre class="faq__banner-code"><code>{{ snippet }}</code></pre>
              <button type="button" class="faq__banner-copy" @click="copySnippet(index, snippet)">
                {{ copiedIndex === index ? 'Copié !' : 'Copier le code' }}
              </button>
            </div>
          </div>
        </div>
      </details>
    </div>

    <p class="faq__outro">Bon covoiturage avec MoveWiz ! 🚗💚</p>
  </section>
</template>

<style scoped>
.faq {
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 4rem 2rem 5rem;
  background-color: var(--color-bg-cream);
}

.faq > * {
  position: relative;
  width: 100%;
  max-width: 780px;
}

.faq__blob {
  position: absolute;
  pointer-events: none;
}

.faq__blob--green {
  width: 560px;
  height: 560px;
  top: 0;
  left: 0;
  background: radial-gradient(circle at 0% 0%, color-mix(in srgb, var(--color-primary-green) 22%, transparent) 0%, transparent 68%);
}

.faq__blob--orange {
  width: 620px;
  height: 620px;
  top: 0;
  right: 0;
  background: radial-gradient(circle at 100% 0%, color-mix(in srgb, var(--color-primary-orange) 26%, transparent) 0%, transparent 68%);
}

.faq__header {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  margin-bottom: 2.5rem;
}

.faq__logo {
  display: block;
  width: clamp(80px, 10vw, 130px);
  height: auto;
  margin-bottom: 1rem;
}

.faq__title {
  font-family: var(--font-display);
  font-size: clamp(2rem, 5vw, 3.25rem);
  font-weight: 800;
  line-height: 1.1;
  background: linear-gradient(120deg, var(--color-primary-orange) 30%, var(--color-primary-green) 70%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  margin: 0 0 0.75rem;
}

.faq__subtitle {
  font-family: var(--font-body);
  font-size: 1.1rem;
  color: var(--color-text-medium);
  margin: 0;
}

.faq__list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.faq__item {
  background-color: var(--color-bg-surface);
  border: 2px solid color-mix(in srgb, var(--color-primary-green) 35%, transparent);
  border-radius: 16px;
  padding: 0;
  transition: border-color 0.2s ease;
}

.faq__item[open] {
  border-color: var(--color-primary-green);
}

.faq__item summary {
  cursor: pointer;
  list-style: none;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 1rem 1.5rem;
  font-family: var(--font-heading);
  font-size: 1.1rem;
  font-weight: 700;
  color: var(--color-text-dark);
}

.faq__item summary::-webkit-details-marker {
  display: none;
}

.faq__item summary::after {
  content: '+';
  flex-shrink: 0;
  font-size: 1.5rem;
  font-weight: 800;
  color: var(--color-primary-green);
  transition: transform 0.2s ease;
}

.faq__item[open] summary::after {
  transform: rotate(45deg);
}

.faq__item summary:hover {
  color: var(--color-primary-green);
}

.faq__answer {
  padding: 0 1.5rem 1.25rem;
  font-family: var(--font-body);
  font-size: 1rem;
  line-height: 1.65;
  color: var(--color-text-dark);
}

.faq__answer p {
  margin: 0 0 0.75rem;
}

.faq__answer p:last-child {
  margin-bottom: 0;
}

.faq__answer ul {
  margin: 0 0 0.75rem;
  padding-left: 1.25rem;
}

.faq__answer li {
  margin-bottom: 0.35rem;
}

.faq__answer a {
  color: var(--color-primary-green);
  font-weight: 600;
}

.faq__answer a:hover {
  color: var(--color-secondary-green);
}

.faq__answer blockquote {
  margin: 0.5rem 0;
  padding: 0.75rem 1.25rem;
  border-left: 4px solid var(--color-primary-orange);
  background-color: color-mix(in srgb, var(--color-primary-orange) 7%, transparent);
  border-radius: 0 12px 12px 0;
  font-style: italic;
  color: var(--color-text-medium);
}

.faq__cta {
  display: inline-block;
  font-family: var(--font-heading);
  font-weight: 700;
  text-decoration: none;
  color: #ffffff !important;
  background-color: var(--color-primary-green);
  border-radius: 50px;
  padding: 0.6rem 1.75rem;
  transition: background-color 0.2s ease, box-shadow 0.2s ease;
}

.faq__cta:hover {
  background-color: #7cb342;
  box-shadow: 0 4px 14px color-mix(in srgb, var(--color-primary-green) 45%, transparent);
}

.faq__banner {
  display: flex;
  align-items: center;
  gap: 1.25rem;
  margin-top: 1rem;
  padding: 1rem;
  border: 2px dashed color-mix(in srgb, var(--color-primary-green) 45%, transparent);
  border-radius: 12px;
}

.faq__banner-preview {
  flex-shrink: 0;
  width: 160px;
  height: 94px;
  border-radius: 8px;
}

.faq__banner-side {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  min-width: 0;
  flex: 1;
}

.faq__banner-code {
  margin: 0;
  padding: 0.6rem 0.9rem;
  background-color: var(--color-bg-cream);
  border: 1px solid color-mix(in srgb, var(--color-text-medium) 25%, transparent);
  border-radius: 8px;
  font-size: 0.75rem;
  line-height: 1.5;
  white-space: pre-wrap;
  word-break: break-all;
  color: var(--color-text-dark);
}

.faq__banner-copy {
  align-self: flex-start;
  font-family: var(--font-heading);
  font-weight: 700;
  font-size: 0.9rem;
  color: #ffffff;
  background-color: var(--color-primary-green);
  border: none;
  border-radius: 50px;
  padding: 0.45rem 1.4rem;
  cursor: pointer;
  transition: background-color 0.2s ease, box-shadow 0.2s ease;
}

.faq__banner-copy:hover {
  background-color: #7cb342;
  box-shadow: 0 4px 14px color-mix(in srgb, var(--color-primary-green) 45%, transparent);
}

.faq__outro {
  margin: 2.5rem 0 0;
  text-align: center;
  font-family: var(--font-heading);
  font-size: 1.2rem;
  font-weight: 700;
  color: var(--color-text-medium);
}

@media (max-width: 600px) {
  .faq {
    padding: 3rem 1.25rem 4rem;
  }

  .faq__item summary {
    padding: 0.9rem 1.1rem;
    font-size: 1rem;
  }

  .faq__answer {
    padding: 0 1.1rem 1rem;
  }

  .faq__banner {
    flex-direction: column;
    align-items: stretch;
  }

  .faq__banner-preview {
    align-self: center;
  }
}
</style>
