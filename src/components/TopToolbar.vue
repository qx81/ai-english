<script setup>
const quickScenes = ['酒店入住', '餐厅点餐', '机场登机', '面试现场']

defineProps({
  book: {
    type: [Number, String],
    required: true,
  },
  sceneText: {
    type: String,
    default: '',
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

const emit = defineEmits(['update:book', 'update:sceneText', 'open-history', 'start'])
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

      <div class="scene-input-group">
        <label class="scene-input-field">
          <span>场景</span>
          <input
            :value="sceneText"
            :disabled="loading"
            type="text"
            maxlength="255"
            placeholder="请输入你想练习的英语场景，例如：模拟一个面试的现场"
            @input="emit('update:sceneText', $event.target.value)"
          />
        </label>

        <div class="quick-scenes" aria-label="快捷场景">
          <button
            v-for="item in quickScenes"
            :key="item"
            type="button"
            :disabled="loading"
            @click="emit('update:sceneText', item)"
          >
            {{ item }}
          </button>
        </div>
      </div>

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
