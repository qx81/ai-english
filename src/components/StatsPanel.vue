<script setup>
defineProps({
  stats: {
    type: Object,
    required: true,
  },
})

const statItems = [
  { label: '时间', key: 'time' },
  { label: '输入数', key: 'inputCount' },
  { label: 'WPM', key: 'wpm' },
  { label: '正确数', key: 'correctCount' },
  { label: '正确率', key: 'accuracy' },
]
</script>

<template>
  <footer class="stats-panel" aria-label="Practice statistics">
    <div v-for="item in statItems" :key="item.key" class="stat-item">
      <span>{{ item.label }}</span>
      <strong>{{ stats[item.key] }}</strong>
    </div>
  </footer>
</template>
