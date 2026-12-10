<template>
  <div class="app-shell">
    <aside class="app-sidebar">
      <router-link class="brand-lockup" :to="homeRoute">
        <span class="brand-mark"><i class="bi bi-signpost-split-fill"></i></span>
        <span class="brand-copy"><strong>TRAILMATE</strong><small> Trek management</small></span>
      </router-link>

      <div class="sidebar-caption">WORKSPACE</div>
      <nav class="sidebar-nav">
        <router-link v-for="item in navItems" :key="item.name" :to="{ name: item.name }"
          class="sidebar-link" active-class="active">
          <i :class="item.icon"></i><span>{{ item.label }}</span>
          <i v-if="item.name === 'user-treks'" class="bi bi-arrow-up-right ms-auto link-arrow"></i>
        </router-link>
      </nav>

      <div class="sidebar-bottom">
        <div class="sidebar-tip">
          <div class="tip-icon"><i class="bi bi-compass"></i></div>
          <strong>Adventure is calling</strong>
          <p>Find your next trail and make every step count.</p>
          <router-link v-if="auth.role === 'trekker'" :to="{name:'user-treks'}">Explore treks <i class="bi bi-arrow-right"></i></router-link>
        </div>
        <button class="sidebar-logout" @click="handleLogout">
          <i class="bi bi-box-arrow-left"></i><span>Sign out</span>
        </button>
      </div>
    </aside>

    <section class="app-main">
      <header class="topbar">
        <div class="topbar-context">
          <span class="eyebrow">YOUR OUTDOOR COMMAND CENTER</span>
          <span class="topbar-title">{{ currentPage }}</span>
        </div>
        <div class="topbar-user">
          <div class="topbar-status"><span class="status-dot"></span> Workspace active</div>
          <div class="user-avatar">{{ initials }}</div>
          <div class="user-meta"><strong>{{ auth.user?.name || 'Explorer' }}</strong><small>{{ roleLabel }}</small></div>
        </div>
      </header>
      <main class="page-content">
        <slot />
        <footer class="app-footer"><span>© {{ new Date().getFullYear() }} TrailMate</span><span>Made for the journey <i class="bi bi-heart-fill"></i></span></footer>
      </main>
    </section>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../store/auth'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()

const roleLabel = computed(() => auth.role === 'trekker' ? 'Trekker' : auth.role === 'staff' ? 'Trek staff' : 'Administrator')
const initials = computed(() => (auth.user?.name || 'Explorer').split(' ').map(part => part[0]).slice(0, 2).join('').toUpperCase())
const homeRoute = computed(() => ({ name: auth.role === 'trekker' ? 'user-dashboard' : `${auth.role}-dashboard` }))
const currentPage = computed(() => ({
  'admin-dashboard':'Overview', 'admin-treks':'Trek catalogue', 'admin-staff':'Trekking staff',
  'admin-users':'Trekkers', 'admin-bookings':'Bookings', 'admin-reports':'Reports',
  'staff-dashboard':'My dashboard', 'staff-trek-manage':'Trek operations', 'staff-profile':'My profile', 'admin-profile':'My profile',
  'user-dashboard':'My adventures', 'user-treks':'Discover treks',
  'user-history':'My bookings', 'user-profile':'My profile'
}[route.name] || 'Workspace'))

const navMap = {
  admin: [
    { name: 'admin-dashboard', label: 'Overview', icon: 'bi bi-grid-1x2' },
    { name: 'admin-treks', label: 'Trek catalogue', icon: 'bi bi-signpost' },
    { name: 'admin-staff', label: 'Trekking staff', icon: 'bi bi-people' },
    { name: 'admin-users', label: 'Trekkers', icon: 'bi bi-person-walking' },
    { name: 'admin-bookings', label: 'Bookings', icon: 'bi bi-calendar2-check' },
    { name: 'admin-reports', label: 'Reports & insights', icon: 'bi bi-bar-chart-line' },
    { name: 'admin-profile', label: 'My profile', icon: 'bi bi-person-circle' },
  ],
  staff: [
    { name: 'staff-dashboard', label: 'My dashboard', icon: 'bi bi-grid-1x2' },
    { name: 'staff-profile', label: 'My profile', icon: 'bi bi-person-circle' },
  ],
  trekker: [
    { name: 'user-dashboard', label: 'Overview', icon: 'bi bi-grid-1x2' },
    { name: 'user-treks', label: 'Explore treks', icon: 'bi bi-compass' },
    { name: 'user-history', label: 'My bookings', icon: 'bi bi-calendar2-check' },
    { name: 'user-profile', label: 'My profile', icon: 'bi bi-person-circle' },
  ],
}
const navItems = computed(() => navMap[auth.role] || [])
function handleLogout() {
  auth.logout()
  router.push({ name: 'login' })
}
</script>
