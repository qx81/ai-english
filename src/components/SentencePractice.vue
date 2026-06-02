<script setup>
defineProps({
  sentence: {
    type: Object,
    required: true,
  },
  answers: {
    type: Object,
    required: true,
  },
  activeBlankId: {
    type: Number,
    default: null,
  },
  isStarted: {
    type: Boolean,
    default: false,
  },
})

defineEmits(['select-blank', 'focus-input'])
</script>

<template>
  <div class="sentence-card" @click="$emit('focus-input')">
    <div class="sentence-meta">
      <span>{{ sentence.scene }}</span>
      <span>{{ sentence.word_book }}</span>
      <span>#{{ sentence.record_id }}</span>
    </div>

    <p class="sentence-line" aria-label="Sentence with blanks">
      <template v-for="(token, index) in sentence.tokens" :key="`${token.type}-${index}`">
        <span
          v-if="token.type === 'text'"
          class="sentence-token"
          :class="{ punctuation: /^[.,!?;]$/.test(token.value) }"
        >
          {{ token.value }}
        </span>
        <span
          v-else
          class="blank-token"
          role="button"
          tabindex="0"
          :class="{
            active: token.blank_id === activeBlankId,
            filled: Boolean(answers[token.blank_id]),
          }"
          :style="{ '--blank-size': `${Math.max(token.answer?.length || answers[token.blank_id]?.length || 7, 5)}ch` }"
          @click.stop="$emit('select-blank', token.blank_id)"
          @keydown.enter.prevent="$emit('select-blank', token.blank_id)"
        >
          <span class="blank-answer">{{ answers[token.blank_id] || '' }}</span>
          <span class="blank-id">{{ token.blank_id }}</span>
        </span>
      </template>
    </p>

    <p v-if="sentence.chinese_sentence" class="sentence-translation">
      {{ sentence.chinese_sentence }}
    </p>

    <div class="typing-strip">
      <span class="cursor-dot"></span>
      <span>{{ isStarted ? 'Typing blanks with Space and Enter' : 'Click Start to begin' }}</span>
    </div>
  </div>
</template>
