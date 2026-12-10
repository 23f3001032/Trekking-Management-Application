<template>
  <AppLayout>
    <div class="page-head">
      <h3 class="fw-bold mb-0">My Profile</h3>
      <p class="page-sub">{{ subtitle }}</p>
    </div>

    <div class="row g-3">
      <div class="col-lg-7">
        <div class="card border-0 shadow-sm p-4">
          <div v-if="msg" class="alert" :class="msgType === 'error' ? 'alert-danger' : 'alert-success'">{{ msg }}</div>

          <form @submit.prevent="saveProfile">
            <h6 class="fw-bold mb-3">Account details</h6>
            <div class="mb-3">
              <label class="form-label">Full Name</label>
              <input v-model="form.name" class="form-control" required maxlength="120" />
            </div>
            <div class="mb-3">
              <label class="form-label">Email (cannot be changed)</label>
              <input :value="form.email" class="form-control" disabled />
            </div>
            <div class="mb-3">
              <label class="form-label">Contact Number</label>
              <input v-model="form.contact_number" class="form-control" inputmode="numeric" pattern="[0-9]{7,15}" title="7 to 15 digits" />
            </div>

            <hr class="my-4">
            <h6 class="fw-bold mb-1">Change password</h6>
            <p class="text-muted small mb-3">Leave these blank to keep your current password.</p>
            <div class="mb-3">
              <label class="form-label">Current Password</label>
              <input v-model="form.current_password" type="password" class="form-control" autocomplete="current-password" :required="!!form.new_password" />
            </div>
            <div class="row g-3 mb-3">
              <div class="col-md-6">
                <label class="form-label">New Password</label>
                <input v-model="form.new_password" type="password" class="form-control" minlength="6" autocomplete="new-password" />
              </div>
              <div class="col-md-6">
                <label class="form-label">Confirm New Password</label>
                <input v-model="form.confirm_password" type="password" class="form-control" minlength="6" autocomplete="new-password" :required="!!form.new_password" />
              </div>
            </div>
            <div v-if="mismatch" class="text-danger small mb-3">New passwords do not match.</div>

            <button type="submit" class="btn btn-primary" :disabled="saving || mismatch">
              <span v-if="saving" class="spinner-border spinner-border-sm me-1"></span>
              Save Changes
            </button>
          </form>
        </div>
      </div>

      <div class="col-lg-5">
        <div class="card border-0 shadow-sm p-4 profile-side">
          <div class="profile-avatar">{{ initials }}</div>
          <div class="fw-bold fs-5 mt-3">{{ form.name || '—' }}</div>
          <div class="text-muted small">{{ roleLabel }}</div>
          <div class="profile-code mt-3">{{ form.member_code }}</div>
          <p class="text-muted small mt-3 mb-0">
            <i class="bi bi-shield-lock me-1"></i>
            {{ auth.user?.role === 'staff'
              ? 'Your first password was set by the admin. Change it to one only you know.'
              : 'Use at least 6 characters and avoid reusing old passwords.' }}
          </p>
        </div>
      </div>
    </div>
  </AppLayout>
</template>

<script setup>
// One profile page for every role (admin, staff, trekker), backed by /api/auth/account.
import { computed, onMounted, reactive, ref } from 'vue'
import AppLayout from '../components/AppLayout.vue'
import api from '../api'
import { useAuthStore } from '../store/auth'

const auth = useAuthStore()
const saving = ref(false)
const msg = ref('')
const msgType = ref('success')

const form = reactive({
  name: '', email: '', contact_number: '', member_code: '',
  current_password: '', new_password: '', confirm_password: '',
})

const mismatch = computed(() => !!form.confirm_password && form.new_password !== form.confirm_password)
const roleLabel = computed(() => ({ admin: 'Administrator', staff: 'Trek staff', trekker: 'Trekker' }[auth.user?.role] || ''))
const subtitle = computed(() => auth.user?.role === 'trekker'
  ? 'Update your contact details and password.'
  : 'Update your details and change the password for your account.')
const initials = computed(() => (form.name || '?').split(' ').filter(Boolean).slice(0, 2).map(w => w[0].toUpperCase()).join(''))

async function loadProfile() {
  const res = await api.get('/auth/account')
  form.name = res.data.name
  form.email = res.data.email
  form.contact_number = res.data.contact_number || ''
  form.member_code = res.data.member_code || ''
}

async function saveProfile() {
  saving.value = true
  msg.value = ''
  try {
    const res = await api.put('/auth/account', {
      name: form.name,
      contact_number: form.contact_number,
      current_password: form.current_password,
      new_password: form.new_password,
      confirm_password: form.confirm_password,
    })
    const changedPassword = !!form.new_password
    auth.user = { ...auth.user, ...res.data }
    localStorage.setItem('tma_user', JSON.stringify(auth.user))
    form.current_password = form.new_password = form.confirm_password = ''
    msg.value = changedPassword ? 'Profile and password updated.' : 'Profile updated successfully.'
    msgType.value = 'success'
  } catch (err) {
    msg.value = err.response?.data?.error || 'Could not update profile.'
    msgType.value = 'error'
  } finally {
    saving.value = false
  }
}

onMounted(loadProfile)
</script>
