<script setup>
defineProps({
  record: {
    type: Object,
    required: true,
  },
  expanded: {
    type: Boolean,
    default: false,
  },
  deleting: {
    type: Boolean,
    default: false,
  },
})

defineEmits(['toggle', 'delete'])
</script>

<template>
  <article class="history-item" :class="{ expanded }">
    <button class="history-card-button" type="button" @click="$emit('toggle')">
      <div class="history-topline">
        <span>{{ record.scene }}</span>
        <span class="history-word-book">{{ record.word_book }}</span>
      </div>
      <p>{{ record.original_sentence }}</p>
      <div class="history-foot">
        <strong>{{ record.score }}</strong>
        <span>正确率 {{ record.accuracy ?? record.score }}%</span>
        <span>{{ record.created_at }}</span>
      </div>
    </button>

    <button
      class="history-delete-button"
      type="button"
      title="删除记录"
      :disabled="deleting"
      @click="$emit('delete')"
    >
      {{ deleting ? '删除中' : '删除' }}
    </button>

    <div v-if="expanded" class="history-detail">
      <div v-if="record.scene_text || record.scene" class="history-detail-row">
        <span>用户场景</span>
        <p>{{ record.scene_text || record.scene }}</p>
      </div>

      <div class="history-detail-row">
        <span>原始句子</span>
        <p>{{ record.original_sentence }}</p>
      </div>

      <div v-if="record.reconstructed_sentence" class="history-detail-row">
        <span>用户句子</span>
        <p>{{ record.reconstructed_sentence }}</p>
      </div>

      <div v-if="record.ai_feedback" class="history-detail-row">
        <span>AI 评分</span>
        <p>
          {{ record.ai_score ?? 0 }} 分 ·
          {{ record.sentence_is_correct ? '句子正确' : '需要修改' }}
        </p>
      </div>

      <div v-if="record.ai_feedback" class="history-detail-row">
        <span>AI 反馈</span>
        <p>{{ record.ai_feedback }}</p>
      </div>

      <div v-if="record.corrected_sentence" class="history-detail-row">
        <span>建议句子</span>
        <p>{{ record.corrected_sentence }}</p>
      </div>

      <div v-if="record.retrieved_words?.length" class="history-detail-row">
        <span>检索词</span>
        <div class="history-word-tags">
          <span v-for="item in record.retrieved_words" :key="`${item.word}-${item.word_id}`">
            {{ item.word }}
          </span>
        </div>
      </div>

      <div v-if="record.used_words?.length" class="history-detail-row">
        <span>使用词</span>
        <div class="history-word-tags strong">
          <span v-for="word in record.used_words" :key="word">{{ word }}</span>
        </div>
      </div>

      <div class="answer-grid">
        <div
          v-for="(answer, blankId) in record.user_answers || {}"
          :key="blankId"
          class="answer-pill"
          :class="{ right: record.detail?.[blankId]?.is_right, wrong: record.detail?.[blankId]?.is_right === false }"
        >
          <span>#{{ blankId }}</span>
          <strong>{{ answer || '未填写' }}</strong>
          <small v-if="record.detail?.[blankId]">
            {{ record.detail[blankId].is_right ? '正确' : `正确答案 ${record.detail[blankId].correct_answer}` }}
          </small>
        </div>
      </div>

      <p v-if="!record.user_answers || Object.keys(record.user_answers).length === 0" class="history-empty-detail">
        暂无用户答案详情
      </p>
    </div>
  </article>
</template>
