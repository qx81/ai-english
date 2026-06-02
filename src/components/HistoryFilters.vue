<script setup>
defineProps({
  filters: {
    type: Object,
    required: true,
  },
  scenes: {
    type: Array,
    default: () => [],
  },
  wordBooks: {
    type: Array,
    default: () => [],
  },
  loading: {
    type: Boolean,
    default: false,
  },
})

defineEmits(['update:filters', 'search', 'reset'])

const scoreOptions = ['', 0, 60, 80, 100]

function updateField(filters, field, value, emit) {
  emit('update:filters', {
    ...filters,
    [field]: value,
  })
}
</script>

<template>
  <form class="history-filters" @submit.prevent="$emit('search')">
    <label class="history-filter full">
      <span>关键词</span>
      <input
        :value="filters.keyword"
        type="search"
        placeholder="搜索句子或答案"
        :disabled="loading"
        @input="updateField(filters, 'keyword', $event.target.value, $emit)"
      />
    </label>

    <label class="history-filter">
      <span>场景</span>
      <select
        :value="filters.scene_id"
        :disabled="loading"
        @change="updateField(filters, 'scene_id', $event.target.value, $emit)"
      >
        <option value="">全部</option>
        <option v-for="scene in scenes" :key="scene.id" :value="scene.id">{{ scene.name }}</option>
      </select>
    </label>

    <label class="history-filter">
      <span>词库</span>
      <select
        :value="filters.word_book_id"
        :disabled="loading"
        @change="updateField(filters, 'word_book_id', $event.target.value, $emit)"
      >
        <option value="">全部</option>
        <option v-for="book in wordBooks" :key="book.id" :value="book.id">{{ book.name }}</option>
      </select>
    </label>

    <label class="history-filter">
      <span>最低分</span>
      <select
        :value="filters.min_score"
        :disabled="loading"
        @change="updateField(filters, 'min_score', $event.target.value, $emit)"
      >
        <option v-for="score in scoreOptions" :key="String(score)" :value="score">
          {{ score === '' ? '不限' : score }}
        </option>
      </select>
    </label>

    <label class="history-filter">
      <span>开始</span>
      <input
        :value="filters.start_date"
        type="date"
        :disabled="loading"
        @input="updateField(filters, 'start_date', $event.target.value, $emit)"
      />
    </label>

    <label class="history-filter">
      <span>结束</span>
      <input
        :value="filters.end_date"
        type="date"
        :disabled="loading"
        @input="updateField(filters, 'end_date', $event.target.value, $emit)"
      />
    </label>

    <div class="history-filter-actions">
      <button class="history-query-button" type="submit" :disabled="loading">查询</button>
      <button class="history-reset-button" type="button" :disabled="loading" @click="$emit('reset')">
        重置
      </button>
    </div>
  </form>
</template>
