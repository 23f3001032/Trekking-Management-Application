<template>
  <AppLayout>
    <div class="browse-intro mb-4">
      <span class="section-kicker">THE WORLD IS YOUR PLAYGROUND</span>
      <h3>Find your next adventure.</h3>
      <p>From quiet forest paths to challenging high-altitude routes, there's a trail for every explorer.</p>
    </div>

    <div class="filter-panel mb-4">
      <div class="filter-search"><i class="bi bi-search"></i><input v-model="filters.q" @input="debouncedLoad" class="form-control" placeholder="Search by trek name or destination..."></div>
      <select v-model="filters.difficulty" @change="loadTreks" class="form-select">
        <option value="All">All difficulty levels</option><option>Easy</option><option>Moderate</option><option>Hard</option>
      </select>
      <select v-model="filters.location" @change="loadTreks" class="form-select">
        <option value="All">All destinations</option>
        <option v-for="loc in locations" :key="loc" :value="loc">{{ loc }}</option>
      </select>
      <select v-model="filters.duration" @change="loadTreks" class="form-select">
        <option value="All">Any duration</option>
        <option value="short">1–3 days</option>
        <option value="medium">4–7 days</option>
        <option value="long">8+ days</option>
      </select>
    </div>

    <div class="d-flex justify-content-between align-items-center mb-3">
      <span class="results-label"><strong>{{ treks.length }}</strong> trails to explore</span>
      <span class="results-note"><i class="bi bi-shield-check"></i> Curated for your safety</span>
    </div>

    <div class="row g-4">
      <div class="col-md-6 col-xl-4" v-for="(t, index) in treks" :key="t.id">
        <article class="trek-card h-100">
          <div class="trek-card-cover" :class="`cover-${(index % 3) + 1}`">
            <span class="trek-tag">{{ t.difficulty }}</span><span class="cover-icon"><i class="bi bi-mountains"></i></span>
          </div>
          <div class="trek-card-body">
            <div class="trek-location"><i class="bi bi-geo-alt"></i> {{ t.location }}</div>
            <h5>{{ t.name }}</h5>
            <div class="trek-meta"><span><i class="bi bi-clock"></i> {{ t.duration_days }} days</span><span><i class="bi bi-people"></i> {{ t.available_slots }} slots left</span></div>
            <button v-if="bookedIds.has(t.id)" class="btn btn-booked w-100 mt-3" disabled>
              <i class="bi bi-check2-circle me-1"></i> You're booked
            </button>
            <button v-else class="btn btn-primary w-100 mt-3" @click="book(t)" :disabled="t.available_slots === 0">
              {{ t.available_slots === 0 ? 'Fully booked' : 'Book this trek' }} <i class="bi bi-arrow-up-right ms-1"></i>
            </button>
          </div>
        </article>
      </div>
      <div class="col-12" v-if="!treks.length">
        <div class="empty-state"><i class="bi bi-map"></i><strong>No trails found</strong><span>Try changing your search or filters.</span></div>
      </div>
    </div>
  </AppLayout>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import AppLayout from '../../components/AppLayout.vue'
import api from '../../api'

const treks = ref([])
const bookedIds = ref(new Set())  // treks this user already has an active booking for
const locations = ref([])
const filters = reactive({ q: '', difficulty: 'All', location: 'All', duration: 'All' })

async function loadTreks() {
  const [res, mine] = await Promise.all([api.get('/user/treks', { params: filters }), api.get('/user/history')])
  treks.value = res.data
  bookedIds.value = new Set(mine.data.filter(b => b.status === 'Booked').map(b => b.trek_id))
}

async function loadLocations() {
  const res = await api.get('/user/treks') // unfiltered, for the dropdown
  locations.value = Array.from(new Set(res.data.map(t => t.location))).sort()
}

let searchTimer = null
function debouncedLoad() {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(loadTreks, 300)
}

async function book(t) {
  try {
    await api.post(`/user/treks/${t.id}/book`)
    await loadTreks()
  } catch (err) {
    alert(err.response?.data?.error || 'Could not book this trek.')
  }
}

onMounted(() => { loadTreks(); loadLocations() })
</script>
