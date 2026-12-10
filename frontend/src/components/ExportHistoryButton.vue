<template>
  <div class="export-box">
    <button class="btn btn-outline-primary" @click="exportHistory" :disabled="exporting">
      <span v-if="exporting" class="spinner-border spinner-border-sm me-1"></span>
      <i v-else class="bi bi-filetype-csv me-1"></i>
      {{ exporting ? 'Preparing export...' : 'Export history as CSV' }}
    </button>
    <div v-if="exportMsg" class="alert mt-2 mb-0" :class="exportFailed ? 'alert-danger' : 'alert-success'">
      {{ exportMsg }} <a v-if="downloadUrl" :href="downloadUrl" class="alert-link">Download here</a>
    </div>
  </div>
</template>

<script setup>
// Starts the Celery CSV export job, polls its status, and shows an alert when it is done.
import { ref } from 'vue'
import api from '../api'

const exporting = ref(false)
const exportMsg = ref('')
const exportFailed = ref(false)
const downloadUrl = ref('')

async function exportHistory() {
  exporting.value = true
  exportMsg.value = ''
  exportFailed.value = false
  downloadUrl.value = ''
  try {
    const res = await api.post('/user/export-history')
    await pollExport(res.data.task_id)
  } catch (err) {
    fail(err.response?.data?.error || 'Could not start export. Is the Celery worker running?')
  }
}

function fail(message) {
  exportMsg.value = message
  exportFailed.value = true
  exporting.value = false
}

async function pollExport(taskId, attempts = 0) {
  if (attempts > 20) {
    return fail('Export is taking longer than expected. Please check back shortly.')
  }
  const res = await api.get(`/user/export-history/${taskId}`)
  if (res.data.state === 'SUCCESS') {
    downloadUrl.value = `/api/downloads/exports/${res.data.file}`
    exportMsg.value = 'Your export is ready.'
    exporting.value = false
  } else if (res.data.state === 'FAILURE') {
    fail('Export failed. Please try again.')
  } else {
    setTimeout(() => pollExport(taskId, attempts + 1), 1000)
  }
}
</script>
