<template>
  <AppLayout>
    <section class="welcome-hero mb-4">
      <div class="welcome-copy">
        <span class="hero-kicker"><i class="bi bi-sunrise me-1"></i> READY FOR THE NEXT TRAIL?</span>
        <h1>Good to see you, {{ auth.user?.name?.split(' ')[0] || 'Explorer' }}.</h1>
        <p>Your next great story begins where the road ends. Find a trail that moves you.</p>
        <router-link :to="{ name: 'user-treks' }" class="btn btn-light hero-cta">Explore all treks <i class="bi bi-arrow-up-right ms-1"></i></router-link>
      </div>
      <div class="hero-art"><span class="hero-sun"></span><i class="bi bi-mountains"></i><span class="hero-coordinate">28° 35' N · 77° 12' E</span></div>
    </section>

    <div class="section-heading mb-3">
      <div><span class="section-kicker">YOUR JOURNEY</span><h3 class="mb-0">Explore what's waiting</h3></div>
      <router-link :to="{ name: 'user-treks' }" class="section-link">View all treks <i class="bi bi-arrow-right"></i></router-link>
    </div>

    <div class="row g-3 mb-4">
      <div class="col-md-4" v-for="(t, index) in data.available_treks.slice(0,3)" :key="t.id">
        <article class="trek-card h-100">
          <div class="trek-card-cover" :class="`cover-${index + 1}`">
            <span class="trek-tag">{{ t.difficulty }}</span>
            <span class="cover-icon"><i class="bi bi-mountains"></i></span>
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
      <div class="col-12" v-if="!data.available_treks.length">
        <div class="empty-state"><i class="bi bi-compass"></i><strong>No open treks just yet</strong><span>Check back soon for your next adventure.</span></div>
      </div>
    </div>

    <div class="section-heading mb-3">
      <div><span class="section-kicker">TRIP ACTIVITY</span><h3 class="mb-0">Your recent bookings</h3></div>
      <div class="d-flex align-items-center gap-3 flex-wrap justify-content-end">
        <router-link :to="{ name: 'user-history' }" class="section-link">Booking history <i class="bi bi-arrow-right"></i></router-link>
        <ExportHistoryButton />
      </div>
    </div>
    <div class="card border-0">
      <div class="table-responsive">
        <table class="table align-middle mb-0">
          <thead><tr><th>Trek name</th><th>Booking date</th><th>Trek dates</th><th>Status</th><th></th></tr></thead>
          <tbody>
            <tr v-for="b in data.my_bookings" :key="b.id">
              <td class="fw-semibold">{{ b.trek_name }}</td>
              <td>{{ formatDate(b.booking_date) }}</td>
              <td>{{ b.start_date }} → {{ b.end_date }}</td>
              <td><span class="badge" :class="`badge-status-${b.status}`">{{ b.status }}</span></td>
              <td><button v-if="b.status === 'Booked'" class="btn btn-sm btn-outline-danger" @click="cancel(b)">Cancel</button></td>
            </tr>
            <tr v-if="!data.my_bookings.length"><td colspan="5"><div class="empty-inline"><i class="bi bi-calendar2-week"></i> No bookings yet. Your first adventure is one click away.</div></td></tr>
          </tbody>
        </table>
      </div>
    </div>
  </AppLayout>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import AppLayout from '../../components/AppLayout.vue'
import ExportHistoryButton from '../../components/ExportHistoryButton.vue'
import api from '../../api'
import { useAuthStore } from '../../store/auth'

const auth = useAuthStore()
const data = reactive({ available_treks: [], my_bookings: [] })
const bookedIds = ref(new Set())  // treks this user already has an active booking for

function formatDate(d) { return d ? new Date(d).toLocaleDateString() : '' }

async function loadDashboard() {
  const [dash, mine] = await Promise.all([api.get('/user/dashboard'), api.get('/user/history')])
  Object.assign(data, dash.data)
  bookedIds.value = new Set(mine.data.filter(b => b.status === 'Booked').map(b => b.trek_id))
}

async function book(t) {
  try {
    await api.post(`/user/treks/${t.id}/book`)
    await loadDashboard()
  } catch (err) {
    alert(err.response?.data?.error || 'Could not book this trek.')
  }
}

async function cancel(b) {
  if (!confirm(`Cancel your booking for "${b.trek_name}"?`)) return
  await api.put(`/user/bookings/${b.id}/cancel`)
  await loadDashboard()
}

onMounted(loadDashboard)
</script>
