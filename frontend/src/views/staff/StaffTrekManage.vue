<template>
  <AppLayout>
    <router-link :to="{ name: 'staff-dashboard' }" class="small d-inline-block mb-2">&larr; Back to My Treks</router-link>
    <div class="row">
      <div class="col-md-5">
        <div class="card border-0 shadow-sm p-3 mb-3">
          <h5 class="fw-bold">Trek Details</h5>
          <p class="mb-1"><strong>{{ trek.name }}</strong></p>
          <p class="text-muted mb-1">{{ trek.location }} • {{ trek.difficulty }}</p>
          <p class="mb-1">Duration: {{ trek.duration_days }} days</p>
          <p class="mb-1">Start: {{ trek.start_date }} &nbsp; End: {{ trek.end_date }}</p>
          <p class="mb-3">Seats booked: <strong>{{ bookedSeats }}</strong> of {{ trek.total_slots }} &nbsp;·&nbsp; {{ trek.available_slots }} left</p>

          <div v-if="msg" class="alert" :class="msgType === 'error' ? 'alert-danger' : 'alert-success'">{{ msg }}</div>

          <div class="mb-2">
            <label class="form-label">Total Slots (capacity)</label>
            <input v-model.number="editable.total_slots" type="number" :min="Math.max(1, bookedSeats)" class="form-control" :disabled="trek.status === 'Completed'" />
            <div class="form-text">Can't go below the {{ bookedSeats }} seats already booked. Available slots update automatically.</div>
          </div>
          <div class="mb-3">
            <label class="form-label">Status</label>
            <select v-model="editable.status" class="form-select" :disabled="trek.status === 'Completed'">
              <option>Pending</option>
              <option>Approved</option>
              <option>Open</option>
              <option>Closed</option>
              <option>Started</option>
              <option>Completed</option>
            </select>
          </div>

          <button class="btn btn-primary mb-2" @click="updateTrek" :disabled="trek.status === 'Completed'">Update Trek</button>
          <div class="d-flex gap-2 flex-wrap">
            <button class="btn btn-outline-primary" @click="markStarted" v-if="!['Started','Completed'].includes(trek.status)"><i class="bi bi-flag me-1"></i>Mark as Started</button>
            <button class="btn btn-outline-success" @click="markCompleted" v-if="trek.status !== 'Completed'"><i class="bi bi-check2-circle me-1"></i>Mark as Completed</button>
          </div>
        </div>
      </div>

      <div class="col-md-7">
        <div class="card border-0 shadow-sm">
          <div class="card-header bg-white fw-semibold">Participants ({{ participants.length }})</div>
          <div class="table-responsive">
            <table class="table align-middle mb-0">
              <thead class="table-light">
                <tr><th>#</th><th>Name</th><th>Email</th><th>Booking Date</th><th>Status</th><th></th></tr>
              </thead>
              <tbody>
                <tr v-for="(p, idx) in participants" :key="p.id">
                  <td>{{ idx + 1 }}</td>
                  <td>{{ p.user_name }}</td>
                  <td>{{ p.user_email || '—' }}</td>
                  <td>{{ formatDate(p.booking_date) }}</td>
                  <td><span class="badge" :class="`badge-status-${p.status}`">{{ p.status }}</span></td>
                  <td class="text-end">
                    <button v-if="p.status === 'Booked' && trek.status !== 'Completed'" class="btn btn-sm btn-outline-danger" @click="removeParticipant(p)">Remove</button>
                  </td>
                </tr>
                <tr v-if="!participants.length"><td colspan="6" class="empty-row"><i class="bi bi-people"></i><span>No participants yet.</span></td></tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </AppLayout>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'
import AppLayout from '../../components/AppLayout.vue'
import api from '../../api'

const route = useRoute()
const trek = reactive({})
const editable = reactive({ total_slots: 1, status: 'Pending' })
const bookedSeats = computed(() => (trek.total_slots || 0) - (trek.available_slots || 0))
const participants = ref([])
const msg = ref('')
const msgType = ref('success')

function formatDate(d) { return d ? new Date(d).toLocaleDateString() : '' }

async function loadTrek() {
  const res = await api.get('/staff/treks')
  const found = res.data.find(t => String(t.id) === String(route.params.id))
  if (found) {
    Object.assign(trek, found)
    editable.total_slots = found.total_slots
    editable.status = found.status
  }
}

async function loadParticipants() {
  const res = await api.get(`/staff/treks/${route.params.id}/participants`)
  participants.value = res.data
}

async function updateTrek() {
  msg.value = ''
  try {
    const res = await api.put(`/staff/treks/${route.params.id}`, editable)
    Object.assign(trek, res.data)
    msg.value = 'Trek updated successfully.'
    msgType.value = 'success'
  } catch (err) {
    msg.value = err.response?.data?.error || 'Could not update trek.'
    msgType.value = 'error'
  }
}

async function removeParticipant(p) {
  if (!confirm(`Remove ${p.user_name} from this trek? Their booking will be cancelled and the seat freed.`)) return
  try {
    await api.put(`/staff/treks/${route.params.id}/participants/${p.id}/remove`)
    await Promise.all([loadTrek(), loadParticipants()])
    msg.value = `${p.user_name} was removed and the seat is free again.`
    msgType.value = 'success'
  } catch (err) {
    msg.value = err.response?.data?.error || 'Could not remove participant.'
    msgType.value = 'error'
  }
}

async function markStarted() {
  if (!confirm('Mark this trek as started? New bookings will stop.')) return
  try {
    const res = await api.put(`/staff/treks/${route.params.id}/start`)
    Object.assign(trek, res.data)
    editable.status = trek.status
    msg.value = 'Trek marked as started.'
    msgType.value = 'success'
  } catch (err) {
    msg.value = err.response?.data?.error || 'Could not start trek.'
    msgType.value = 'error'
  }
}

async function markCompleted() {
  if (!confirm('Mark this trek as completed? This will finalize all active bookings.')) return
  const res = await api.put(`/staff/treks/${route.params.id}/complete`)
  Object.assign(trek, res.data)
  editable.status = trek.status
  await loadParticipants()
}

onMounted(async () => {
  await loadTrek()
  await loadParticipants()
})
</script>
