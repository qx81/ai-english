<script setup>
defineProps({
  book: {
    type: [Number, String],
    required: true,
  },
  scene: {
    type: [Number, String],
    required: true,
  },
  wordBooks: {
    type: Array,
    default: () => [],
  },
  scenes: {
    type: Array,
    default: () => [],
  },
  loading: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['update:book', 'update:scene', 'open-history', 'start'])
</script>

<template>
  <header class="topbar">
    <div class="brand">
      <div class="brand-mark">AI</div>
      <div>
        <h1>AI Sentence Learner</h1>
        <p>immersive sentence typing</p>
      </div>
    </div>

    <div class="toolbar" aria-label="Practice controls" @click.stop>
      <label class="select-field">
        <span>词库</span>
        <select
          :value="book"
          :disabled="loading"
          @change="emit('update:book', Number($event.target.value))"
        >
          <option v-for="item in wordBooks" :key="item.id" :value="item.id">{{ item.name }}</option>
        </select>
      </label>

      <label class="select-field">
        <span>场景</span>
        <select
          :value="scene"
          :disabled="loading"
          @change="emit('update:scene', Number($event.target.value))"
        >
          <option v-for="item in scenes" :key="item.id" :value="item.id">{{ item.name }}</option>
        </select>
      </label>

      <div class="chapter-chip">第 14 章</div>

      <button class="icon-button" type="button" title="美音">US</button>
      <button class="icon-button wide" type="button" title="历史记录" @click="emit('open-history')">
        历史
      </button>
      <button class="icon-button" type="button" title="设置">⚙</button>
      <button class="start-button" type="button" :disabled="loading" @click="emit('start')">
        {{ loading ? 'Loading' : 'Start' }}
      </button>
    </div>
  </header>
</template>
