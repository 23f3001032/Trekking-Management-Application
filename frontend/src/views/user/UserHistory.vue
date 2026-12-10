<template>
  <AppLayout>
    <div class="d-flex justify-content-between align-items-start flex-wrap gap-3 mb-3">
      <div>
        <h3 class="fw-bold mb-0">My Bookings</h3>
        <p class="page-sub">Your upcoming treks and complete trekking history.</p>
      </div>
      <ExportHistoryButton />
    </div>

    <div class="booking-tabs mb-3">
      <button v-for="t in tabs" :key="t.key" class="booking-tab" :class="{ active: tab === t.key }" @click="tab = t.key">
        {{ t.label }} <span class="tab-count">{{ countFor(t.key) }}</span>
      </button>
    </div>

    <div v-if="errorMsg" class="alert alert-danger">{{ errorMsg }}</div>

    <div class="card border-0 shadow-sm">
      <div class="table-responsive">
        <table class="table align-middle mb-0">
          <thead class="table-light">
            <tr><th>Trek Name</th><th>Location</th><th>Trek Dates</th><th>Booked On</th><th>Status</th><th></th></tr>
          </thead>
          <tbody>
            <tr v-for="b in filtered" :key="b.id">
              <td>{{ b.trek_name }}</td>
              <td>{{ b.location || '—' }}</td>
              <td>
                <span v-if="b.start_date">{{ b.start_date }} → {{ b.end_date || '—' }}</span>
                <span v-else class="text-muted">Dates not set</span>
              </td>
              <td>{{ formatDate(b.booking_date) }}</td>
              <td><span class="badge" :class="`badge-status-${b.status}`">{{ b.status }}</span></td>
              <td class="text-end">
                <button v-if="b.status === 'Booked'" class="btn btn-sm btn-outline-danger" @click="cancel(b)">Cancel</button>
              </td>
            </tr>
            <tr v-if="!filtered.length">
              <td colspan="6" class="empty-row"><i class="bi bi-calendar2-x"></i><span>{{ emptyText }}</span></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </AppLayout>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import AppLayout from '../../components/AppLayout.vue'
import ExportHistoryButton from '../../components/ExportHistoryButton.vue'
import api from '../../api'

const bookings = ref([])
const tab = ref('All')
const errorMsg = ref('')
const tabs = [
  { key: 'All', label: 'All' },
  { key: 'Booked', label: 'Upcoming' },
  { key: 'Completed', label: 'Completed' },
  { key: 'Cancelled', label: 'Cancelled' },
]

const filtered = computed(() =>
  tab.value === 'All' ? bookings.value : bookings.value.filter(b => b.status === tab.value)
)
const emptyText = computed(() => ({
  All: "You haven't booked any treks yet.",
  Booked: 'No upcoming treks. Explore treks to book one.',
  Completed: 'No completed treks yet.',
  Cancelled: 'No cancelled bookings.',
}[tab.value]))

function countFor(key) {
  return key === 'All' ? bookings.value.length : bookings.value.filter(b => b.status === key).length
}
function formatDate(d) { return d ? new Date(d).toLocaleDateString() : '' }

async function loadBookings() {
  const res = await api.get('/user/history')
  bookings.value = res.data
}

async function cancel(b) {
  if (!confirm(`Cancel your booking for "${b.trek_name}"?`)) return
  errorMsg.value = ''
  try {
    await api.put(`/user/bookings/${b.id}/cancel`)
    await loadBookings()
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Could not cancel this booking.'
  }
}

onMounted(loadBookings)
</script>
