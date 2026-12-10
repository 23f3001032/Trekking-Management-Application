<template>
  <AppLayout>
    <div class="page-head"><h3 class="fw-bold mb-0">My Dashboard</h3><p class="page-sub">The treks assigned to you and who is joining them.</p></div>

    <div class="row g-3 mb-4">
      <div class="col-md-4">
        <div class="card card-stat p-3">
          <div class="d-flex justify-content-between align-items-center">
            <div><div class="text-muted small">Assigned Treks</div><div class="fs-3 fw-bold">{{ data.assigned_treks }}</div></div>
            <span class="stat-icon"><i class="bi bi-calendar2-week"></i></span>
          </div>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card card-stat p-3">
          <div class="d-flex justify-content-between align-items-center">
            <div><div class="text-muted small">Total Participants</div><div class="fs-3 fw-bold">{{ data.total_participants }}</div></div>
            <span class="stat-icon"><i class="bi bi-people"></i></span>
          </div>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card card-stat p-3">
          <div class="d-flex justify-content-between align-items-center">
            <div><div class="text-muted small">Ongoing Treks</div><div class="fs-3 fw-bold">{{ data.ongoing_treks }}</div></div>
            <span class="stat-icon"><i class="bi bi-flag"></i></span>
          </div>
        </div>
      </div>
    </div>

    <div class="card border-0 shadow-sm">
      <div class="card-header bg-white fw-semibold">My Assigned Treks</div>
      <div class="table-responsive">
        <table class="table align-middle mb-0">
          <thead class="table-light">
            <tr><th>Trek Name</th><th>Location</th><th>Dates</th><th>Participants</th><th>Slots</th><th>Status</th><th>Action</th></tr>
          </thead>
          <tbody>
            <tr v-for="t in data.treks" :key="t.id">
              <td>{{ t.name }}</td>
              <td>{{ t.location }}</td>
              <td>{{ t.start_date }} → {{ t.end_date }}</td>
              <td><span class="count-pill"><i class="bi bi-people"></i> {{ t.participant_count ?? 0 }}</span></td>
              <td>{{ t.available_slots }} / {{ t.total_slots }}</td>
              <td><span class="badge" :class="`badge-status-${t.status}`">{{ t.status }}</span></td>
              <td>
                <router-link :to="{ name: 'staff-trek-manage', params: { id: t.id } }" class="btn btn-sm btn-primary">
                  {{ t.status === 'Completed' ? 'View' : 'Manage' }}
                </router-link>
              </td>
            </tr>
            <tr v-if="!data.treks?.length"><td colspan="7" class="empty-row"><i class="bi bi-signpost"></i><span>No treks assigned yet.</span></td></tr>
          </tbody>
        </table>
      </div>
    </div>
  </AppLayout>
</template>

<script setup>
import { onMounted, reactive } from 'vue'
import AppLayout from '../../components/AppLayout.vue'
import api from '../../api'

const data = reactive({ assigned_treks: 0, total_participants: 0, ongoing_treks: 0, treks: [] })

onMounted(async () => {
  const res = await api.get('/staff/dashboard')
  Object.assign(data, res.data)
})
</script>
